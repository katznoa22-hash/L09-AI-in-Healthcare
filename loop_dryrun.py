"""Local dry-run validation for run_loop.py: no model calls, nothing written to runs/ or results/ (temp fixtures only)."""
import csv
import hashlib
import json
import shutil
import tempfile
import threading
from pathlib import Path

import loop_core as lc
import noise

OK = True


def check(cond, msg):
    global OK
    OK &= bool(cond)
    print(("PASS " if cond else "FAIL ") + msg)


class FakeClaude:
    """Fixture standing in for `claude -p`: deterministic replies, records every call, optional simulated usage limit."""

    def __init__(self, sample_judge, stop_after=None):
        self.keys, self.lock, self.sample, self.stop_after = [], threading.Lock(), sample_judge, stop_after

    def __call__(self, system, user, model):
        key = (model, hashlib.sha256(system.encode()).hexdigest()[:8], hashlib.sha256(user.encode()).hexdigest()[:12])
        with self.lock:
            if self.stop_after is not None and len(self.keys) >= self.stop_after:
                raise lc.FatalError("simulated usage limit")
            self.keys.append(key)
        usage = {"input_tokens": 3, "output_tokens": 50, "cache_creation_input_tokens": 100, "cache_read_input_tokens": 0}
        if model == "sonnet":
            m = json.loads(user.split("METRICS:\n")[1])
            text = json.dumps({**self.sample, **m})
        else:
            text = user  # identity "translation": fixture only
        return {"text": text, "usage": usage, "cost_usd": 0.001, "seconds": 0.01, "model": model, "model_usage": None}


def stub_metrics(pairs):  # used only when RAM is too low to load the real embedding model safely
    return [{"cosine_sim": 0.9, "levenshtein_sim": 0.8, "cosine_dist": 0.1} for _ in pairs], 1


def _snap(version):
    """Fingerprint of the real outputs of a version (files, sizes, mtimes) so a dry run can prove it touched nothing."""
    files = sorted((lc.ROOT / "runs" / f"ckpt-{version}").glob("*.json")) + [lc.ROOT / "results" / f"{version}.csv", lc.ROOT / "runs" / f"log-{version}.jsonl"]
    return [(f.name, f.stat().st_size, f.stat().st_mtime_ns) for f in files if f.exists()]


def main(version):
    real_before = _snap(version)
    import run_loop
    prompts = lc.load_prompts("A")  # fixture prompts (Version A files) so Version B can be dry-run before it exists
    conds = lc.conditions()
    print(f"DRY RUN (Version {version}) - local only, no model calls\n")
    check(len(conds) == 20 and len({c["id"] for c in conds}) == 20, "exactly 20 unique conditions (4 texts x 5 noise settings)")
    check([c["id"] for c in conds] == [c["id"] for c in lc.conditions()] and conds[0]["id"] == "t1-none00" and conds[-1]["id"] == "t4-word40",
          "condition IDs are stable and version-independent (e.g. t1-none00 ... t4-word40)")
    check(len(conds) * (len(lc.HOPS) + 1) == 80, "80 planned model calls (60 Haiku translations + 20 Sonnet judgments)")
    check([(h[2], h[3], h[1]) for h in lc.HOPS] == [("English", "French", "haiku"), ("French", "Hebrew", "haiku"), ("Hebrew", "English", "haiku")]
          and lc.MODELS["judge"] == "sonnet", "language order EN->FR->HE->EN with Haiku; judge = Sonnet")
    tmp = Path(tempfile.mkdtemp(prefix="l09-dryrun-"))
    ok_noise = True
    for c in conds:
        orig, noisy = lc.noisy_input(c, tmp)
        fn = {"none": lambda s, lv, sd: s, "char": noise.char_noise, "word": noise.word_noise}[c["noise"]]
        ok_noise &= noisy == fn(orig, c["level"], 42) == lc.noisy_input(c, tmp)[1] and ((noisy == orig) == (c["noise"] == "none"))
    check(ok_noise, "noisy inputs: seed 42, reproducible, 'none' unchanged, others changed")
    check(all("A" not in p.name and "B" not in p.name for p in (tmp / "runs" / "noisy").iterdir()) and (tmp / "runs" / "noisy").exists(),
          "noisy-input cache is shared (not per version)")
    try:
        lc.load_prompts("B") if not (lc.ROOT / "versions" / "B" / "translator-fr.md").exists() else None
        check((lc.ROOT / "versions" / "B" / "translator-fr.md").exists(), "Version B prompts present")
    except SystemExit as e:
        check("prompt files missing" in str(e), "Version B prompts not created yet -> clear error (expected until Step 11)")
    sample = json.loads(json.loads((lc.ROOT / "results" / "step7_judge_run.json").read_text(encoding="utf-8"))["raw_reply"])
    check(lc.parse_judge(json.dumps(sample))["score"] == 1 and lc.parse_judge("```json\n" + json.dumps(sample) + "\n```")["score"] == 1,
          "judge parser accepts the genuine Step 7 reply (also when fenced)")
    bad = [dict(sample, score=True), dict(sample, score=9), {k: v for k, v in sample.items() if k != "reason"}, dict(sample, negation_ok="no")]
    check(all(_raises(lambda b=b: lc.parse_judge(json.dumps(b))) for b in bad), "judge parser rejects bad types, range and missing fields")

    free = lc.avail_gb()
    real = free >= 1.3
    metrics = run_loop.compute_metrics if real else stub_metrics
    print(f"INFO free RAM {free:.1f} GB; metrics: {'REAL model, loaded once' if real else 'STUB (low RAM)'}; workers now: {lc.safe_workers(4)}")
    quiet = lambda *_: None
    f1 = FakeClaude(sample, stop_after=33)
    r1 = run_loop.run(version, tmp, 4, f1, metrics, quiet, prompts)
    saved = sum(len(json.loads(p.read_text(encoding="utf-8"))["steps"]) for p in (tmp / "runs" / f"ckpt-{version}").glob("*.json"))
    check(r1["fatal"] and r1["complete"] == 0 and saved == len(f1.keys) == 33, f"interrupted run (simulated usage limit): stopped cleanly, 33 calls saved, no partial rows")
    f2 = FakeClaude(sample)
    r2 = run_loop.run(version, tmp, 4, f2, metrics, quiet, prompts)
    check(len(f2.keys) == 47 and not set(f1.keys) & set(f2.keys) and len(set(f1.keys + f2.keys)) == 80,
          "resume: only the 47 missing calls were made; no completed call repeated (80 unique in total)")
    check(r2["complete"] == 20 and not r2["errors"], f"resume completed all 20 loops (embedding model loads this run: {r2['embedding_loads']})")
    csv_path, log_path = tmp / "results" / f"{version}.csv", tmp / "runs" / f"log-{version}.jsonl"
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8", newline="")))
    check(list(rows[0]) == lc.CSV_COLS and len(rows) == 20 and len({r["id"] for r in rows}) == 20, "CSV valid: exact required columns, 20 unique rows")
    recs = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    need = {"id", "original", "noisy", "steps", "metrics", "totals"}
    check(len(recs) == 20 and all(need <= set(r) and {"fr", "he", "en", "judge"} <= set(r["steps"]) and "parsed" in r["steps"]["judge"] for r in recs),
          "JSONL valid: 20 records with texts, per-step usage, judge response, metrics, totals")
    before = csv_path.read_bytes()
    f3 = FakeClaude(sample)
    r3 = run_loop.run(version, tmp, 4, f3, metrics, quiet, prompts)
    check(not f3.keys and csv_path.read_bytes() == before and r3["complete"] == 20, "re-running a finished experiment makes 0 calls and creates no duplicate rows")
    check(_raises(lambda: run_loop.run(version, tmp, 4, FakeClaude(sample), metrics, quiet, {**prompts, "fr": prompts["fr"] + " "}), lc.IncompatibleCheckpoint),
          "checkpoint compatibility: changed prompt is detected and refused")
    (tmp / "runs" / "noisy" / "t1-char20.txt").write_text("tampered", encoding="utf-8")
    check(_raises(lambda: run_loop.run(version, tmp, 4, FakeClaude(sample), metrics, quiet, prompts), lc.IncompatibleCheckpoint), "tampered cached noisy input is detected")
    check(_snap(version) == real_before, "no fixtures leaked into real runs/ or results/ (real checkpoints, CSV and log unchanged)")
    shutil.rmtree(tmp, ignore_errors=True)
    n = (lc.ROOT / "run_loop.py").read_text(encoding="utf-8").count("\n")
    check(n <= 150, f"run_loop.py has {n} lines (<= 150); loop_core.py {(lc.ROOT / 'loop_core.py').read_text(encoding='utf-8').count(chr(10))}, loop_dryrun.py (helper)")
    print("\nDRY RUN PASSED" if OK else "\nDRY RUN FAILED")
    return 0 if OK else 1


def _raises(fn, exc=Exception):
    try:
        fn()
    except exc:
        return True
    return False
