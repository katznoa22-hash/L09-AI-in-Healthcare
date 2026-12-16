# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Orchestrator for the translation-loop experiment (deterministic Python, no extra LLM orchestration).

    uv run run_loop.py --version A [--workers 4]      # real run (calls `claude -p`); resumes automatically
    uv run run_loop.py --version B
    uv run run_loop.py --version A --dry-run          # local validation only, no model calls

Grid: 4 texts x {none, char 20/40%, word 20/40%} = 20 loops, noise seed 42, applied only before the first translator.
Per loop: EN->FR (Haiku) -> FR->HE (Haiku) -> HE->EN (Haiku) -> judge (Sonnet) = 4 calls, 80 per version.
Phases keep memory low: (1) translations in parallel, (2) one embedding model computes metrics, then is released,
(3) judge calls in parallel. Every successful call is checkpointed (runs/ckpt-V/<id>.json); re-running skips finished calls.
Outputs: runs/log-V.jsonl and results/V.csv, rebuilt from the checkpoints.
"""
import argparse
import gc
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import loop_core as lc


def compute_metrics(pairs):
    """Levenshtein + cosine for (original, final) pairs with ONE embedding model, released afterwards."""
    import judge_tools as jt
    out = [jt.compare(a, b) for a, b in pairs]
    loads = jt._model.cache_info().misses
    jt._model.cache_clear()
    gc.collect()
    return out, loads


def merge_usage(a, b):
    return {k: (a.get(k) or 0) + (b.get(k) or 0) for k in lc.USAGE_KEYS}


def run(version, root=lc.ROOT, workers=4, call=lc.claude_call, metrics=compute_metrics, log=print, prompts=None):
    prompts = prompts or lc.load_prompts(version)
    stop, errors, states = threading.Event(), [], []
    for c in lc.conditions():
        orig, noisy = lc.noisy_input(c, root)
        states.append(lc.load_ckpt(root, version, c, orig, noisy, lc.fingerprint(version, c, noisy, prompts)))

    def record(s, name, r, **extra):
        s["steps"][name] = {**r, **extra}
        lc.save_ckpt(root, version, s)  # checkpoint immediately after every successful call
        log(f"[{version}] {s['id']:<10} {name:<5} ok {r['seconds']}s")

    def translate(s):
        prev = s["noisy"]
        for name, model, _src, _dst in lc.HOPS:
            if name not in s["steps"]:
                if stop.is_set():
                    return
                record(s, name, call(prompts[name], prev, model))
            prev = s["steps"][name]["text"]

    def judge(s):
        m = {k: s["metrics"][k] for k in ("cosine_sim", "levenshtein_sim")}
        user = f"ORIGINAL:\n{s['original']}\n\nFINAL:\n{s['steps']['en']['text']}\n\nMETRICS:\n{json.dumps(m)}"
        total = None
        for attempt in (1, 2):  # one re-ask only if the reply is not valid judge JSON
            if stop.is_set():
                return
            r = call(prompts["judge"], user, lc.MODELS["judge"])
            total = r if total is None else {**r, "usage": merge_usage(total["usage"], r["usage"]),
                                             "cost_usd": None if None in (total["cost_usd"], r["cost_usd"]) else total["cost_usd"] + r["cost_usd"],
                                             "seconds": total["seconds"] + r["seconds"]}
            try:
                return record(s, "judge", total, parsed=lc.parse_judge(r["text"]), attempts=attempt)
            except ValueError:
                log(f"[{version}] {s['id']} judge reply invalid (attempt {attempt})")
        raise RuntimeError(f"{s['id']}: judge returned invalid JSON twice")

    def parallel(fn, items):
        def guard(s):
            try:
                fn(s)
            except Exception as e:  # a fatal error stops everything; other errors only fail that loop
                errors.append((s["id"], e))
                if isinstance(e, lc.FatalError):
                    stop.set()
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(guard, items))

    parallel(translate, [s for s in states if "en" not in s["steps"]])
    todo = [s for s in states if "en" in s["steps"] and not s["metrics"]]
    loads = 0
    if todo and not stop.is_set():
        res, loads = metrics([(s["original"], s["steps"]["en"]["text"]) for s in todo])
        for s, m in zip(todo, res):
            s["metrics"] = m
            lc.save_ckpt(root, version, s)
    parallel(judge, [s for s in states if s["metrics"] and "judge" not in s["steps"]])
    done = lc.write_outputs(root, version, states)
    return {"complete": done, "errors": [(i, str(e)) for i, e in errors], "fatal": any(isinstance(e, lc.FatalError) for _, e in errors),
            "embedding_loads": loads}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the 20-loop translation experiment for one prompt version.")
    ap.add_argument("--version", choices=["A", "B"], required=True)
    ap.add_argument("--workers", type=int, default=4, help="parallel loops (auto-reduced when free RAM is low)")
    ap.add_argument("--dry-run", action="store_true", help="local validation only; no model calls")
    a = ap.parse_args(argv)
    if a.dry_run:
        import loop_dryrun
        return loop_dryrun.main(a.version)
    lc.load_prompts(a.version)  # fail early if the prompt files do not exist
    w = lc.safe_workers(a.workers)
    print(f"Version {a.version}: {lc.avail_gb():.1f} GB RAM free -> {w} worker(s)" + (f" (reduced from {a.workers})" if w < a.workers else ""))
    s = run(a.version, workers=w)
    print(f"complete loops: {s['complete']}/20; embedding model loads: {s['embedding_loads']}")
    for i, e in s["errors"]:
        print(f"  {i}: {e}")
    if s["fatal"]:
        print("STOPPED: usage limit or authentication problem. Progress is saved; run the same command to resume.")
        return 2
    return 0 if s["complete"] == 20 else 1


if __name__ == "__main__":
    sys.exit(main())
