"""Support module for run_loop.py: grid, prompts, noisy inputs, checkpoints, claude CLI wrapper, outputs."""
import csv
import ctypes
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

import noise

ROOT = Path(__file__).resolve().parent
SEED = 42
TEXT_IDS = ["t1", "t2", "t3", "t4"]
NOISES = [("none", 0.0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)]
HOPS = [("fr", "haiku", "English", "French"), ("he", "haiku", "French", "Hebrew"), ("en", "haiku", "Hebrew", "English")]
MODELS = {"fr": "haiku", "he": "haiku", "en": "haiku", "judge": "sonnet"}
CSV_COLS = ["id", "text", "noise", "level", "cosine_sim", "levenshtein_sim", "judge_score", "meaning_preserved",
            "input_tokens", "output_tokens", "cost_usd", "seconds"]
USAGE_KEYS = ["input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"]
FATAL = re.compile(r"usage limit|limit reached|credit balance|out of (extra )?usage|quota|not logged in|invalid api key", re.I)
TRANSIENT = re.compile(r"overload|timeout|timed out|temporar|rate.?limit|\b(502|503|529)\b|econn|socket|connection", re.I)
JUDGE_TYPES = {"score": int, "meaning_preserved": bool, "names_ok": bool, "numbers_ok": bool, "negation_ok": bool,
               "invented": bool, "cosine_sim": float, "levenshtein_sim": float, "reason": str}


class FatalError(Exception):
    """Usage limit / authentication problem: stop the whole run (progress is saved; re-run to resume)."""


class IncompatibleCheckpoint(Exception):
    """A saved checkpoint or cached noisy input does not match the current inputs, prompts or settings."""


def conditions():
    return [dict(id=f"{t}-{k}{round(lv * 100):02d}", text=t, noise=k, level=lv) for t in TEXT_IDS for k, lv in NOISES]


def write_atomic(path, data):
    """Write bytes via a temp file + os.replace (retries: OneDrive may briefly lock files)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{time.time_ns()}.tmp")
    tmp.write_bytes(data)
    for i in range(8):
        try:
            return os.replace(tmp, path)
        except PermissionError:
            time.sleep(0.25 * (i + 1))
    raise PermissionError(f"could not replace {path}")


def load_prompts(version):
    files = {h[0]: ROOT / "versions" / version / f"translator-{h[0]}.md" for h in HOPS}
    files["judge"] = ROOT / "versions" / "judge.md"
    missing = [str(p.relative_to(ROOT)) for p in files.values() if not p.exists()]
    if missing:
        raise SystemExit(f"error: prompt files missing for Version {version}: {', '.join(missing)}")
    return {k: p.read_text(encoding="utf-8").rstrip("\n") for k, p in files.items()}


def noisy_input(c, root):
    """Deterministic noisy input (seed 42), cached in runs/noisy/ so Versions A and B reuse identical text."""
    orig = (ROOT / "texts" / f"{c['text']}.txt").read_text(encoding="utf-8").strip()
    fn = {"none": lambda s, lv, sd: s, "char": noise.char_noise, "word": noise.word_noise}[c["noise"]]
    text = fn(orig, c["level"], SEED)
    f = Path(root) / "runs" / "noisy" / f"{c['id']}.txt"
    if f.exists() and f.read_bytes().decode("utf-8") != text:
        raise IncompatibleCheckpoint(f"cached noisy input {f.name} differs from the regenerated one")
    if not f.exists():
        write_atomic(f, text.encode("utf-8"))
    return orig, text


def fingerprint(version, c, noisy, prompts):
    blob = json.dumps([version, c, hashlib.sha256(noisy.encode()).hexdigest(), SEED, MODELS, prompts], sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def ckpt_path(root, version, cid):
    return Path(root) / "runs" / f"ckpt-{version}" / f"{cid}.json"


def load_ckpt(root, version, c, orig, noisy, fp):
    p = ckpt_path(root, version, c["id"])
    if not p.exists():
        return {"id": c["id"], "cond": c, "fingerprint": fp, "original": orig, "noisy": noisy, "steps": {}, "metrics": None}
    state = json.loads(p.read_text(encoding="utf-8"))
    if state.get("fingerprint") != fp:
        raise IncompatibleCheckpoint(f"{p.name}: inputs, prompts or settings changed since it was saved")
    return state


def save_ckpt(root, version, state):
    write_atomic(ckpt_path(root, version, state["id"]), json.dumps(state, ensure_ascii=False, indent=1).encode("utf-8"))


def avail_gb():
    class M(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("tpf", "apf", "tv", "av", "ae")]
    m = M(); m.l = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2 ** 30


def safe_workers(requested, avail=None):
    """~0.35 GB per `claude -p` process plus 0.8 GB headroom; never below 1."""
    avail = avail_gb() if avail is None else avail
    return max(1, min(requested, int((avail - 0.8) / 0.35)))


_CWD = []


def claude_call(system, user, model, timeout=240, retries=3):
    """One isolated `claude -p` call (neutral cwd, no tools, no session saved). Returns text, usage, cost, seconds."""
    if not _CWD:
        _CWD.append(tempfile.mkdtemp(prefix="l09-claude-"))
    cmd = ["claude", "-p", "--model", model, "--system-prompt", system, "--output-format", "json", "--tools", "",
           "--no-session-persistence", "--disable-slash-commands", "--strict-mcp-config", "--setting-sources", "user"]
    for attempt in range(retries + 1):
        t0, msg = time.time(), ""
        try:
            r = subprocess.run(cmd, input=user.encode("utf-8"), capture_output=True, timeout=timeout, cwd=_CWD[0])
            out, err = r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
            try:
                d = json.loads(out)
            except ValueError:
                d = {}
            if r.returncode == 0 and not d.get("is_error") and str(d.get("result", "")).strip():
                u = d.get("usage") or {}
                return {"text": d["result"].strip(), "usage": {k: u.get(k) for k in USAGE_KEYS}, "cost_usd": d.get("total_cost_usd"),
                        "seconds": round(time.time() - t0, 2), "model": model, "model_usage": d.get("modelUsage")}
            msg = f"{d.get('result', '')} {err}".strip() or f"exit {r.returncode}"
        except subprocess.TimeoutExpired:
            msg = "timeout"
        if FATAL.search(msg):
            raise FatalError(msg[:300])
        if attempt == retries or not TRANSIENT.search(msg):
            raise RuntimeError(f"claude call failed ({model}): {msg[:300]}")
        time.sleep(5 * 3 ** attempt)


def parse_judge(text):
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    d = json.loads(t)
    ok = set(d) == set(JUDGE_TYPES) and all(
        (isinstance(d[k], (int, float)) and not isinstance(d[k], bool)) if ty is float else type(d[k]) is ty for k, ty in JUDGE_TYPES.items())
    if not ok or not 1 <= d["score"] <= 5:
        raise ValueError("judge JSON has wrong fields, types or score range")
    return d


def totals(state):
    st = state["steps"]
    u = lambda k: sum((s["usage"].get(k) or 0) for s in st.values())
    costs = [s["cost_usd"] for s in st.values()]
    return {"input_tokens": u("input_tokens") + u("cache_creation_input_tokens") + u("cache_read_input_tokens"),
            "output_tokens": u("output_tokens"), "cost_usd": round(sum(costs), 6) if None not in costs else "",
            "seconds": round(sum(s["seconds"] for s in st.values()), 2)}


def write_outputs(root, version, states):
    """Rebuild runs/log-V.jsonl and results/V.csv from checkpoints (complete loops only, no duplicates)."""
    done = [s for s in states if s["metrics"] and {"fr", "he", "en", "judge"} <= set(s["steps"])]
    rows, lines = [], []
    for s in done:
        j, m, t = s["steps"]["judge"]["parsed"], s["metrics"], totals(s)
        rows.append({"id": s["id"], "text": s["cond"]["text"], "noise": s["cond"]["noise"], "level": s["cond"]["level"],
                     "cosine_sim": m["cosine_sim"], "levenshtein_sim": m["levenshtein_sim"], "judge_score": j["score"],
                     "meaning_preserved": j["meaning_preserved"], **t})
        lines.append(json.dumps({**s, "totals": t, "cost_note": "cost_usd = CLI-reported estimate, not subscription billing"}, ensure_ascii=False))
    import io
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, CSV_COLS, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    write_atomic(Path(root) / "results" / f"{version}.csv", buf.getvalue().encode("utf-8"))
    write_atomic(Path(root) / "runs" / f"log-{version}.jsonl", ("\n".join(lines) + ("\n" if lines else "")).encode("utf-8"))
    return len(rows)
