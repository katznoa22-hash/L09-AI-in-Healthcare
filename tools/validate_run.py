"""Step 8B: validate results/V.csv and runs/log-V.jsonl and summarise usage. Prints NO per-text scores (blind-evaluation safe)."""
import csv, json, math, sys, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); import loop_core as lc
V = sys.argv[1] if len(sys.argv) > 1 else "A"
ok = True
def check(c, m):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + m)
rows = list(csv.DictReader((ROOT / f"results/{V}.csv").open(encoding="utf-8", newline="")))
recs = [json.loads(l) for l in (ROOT / f"runs/log-{V}.jsonl").read_text(encoding="utf-8").splitlines()]
want = [c["id"] for c in lc.conditions()]; have = [r["id"] for r in rows]
missing = [i for i in want if i not in have]
print(f"Version {V}: {len(rows)}/20 conditions complete; missing: {missing or 'none'}")
check(list(rows[0]) == lc.CSV_COLS, "CSV has exactly the required columns")
check(len(set(have)) == len(have) and set(have) <= set(want), "no duplicate or unknown condition rows")
check(len(recs) == len(rows) and [r["id"] for r in recs] == have, "JSONL and CSV contain the same conditions, no duplicates")
f = lambda r, k: float(r[k])
check(all(-1 <= f(r, "cosine_sim") <= 1 and 0 <= f(r, "levenshtein_sim") <= 1 for r in rows), "similarity metrics valid (cosine in [-1,1], Levenshtein in [0,1])")
check(all(r["judge_score"] in "12345" and len(r["judge_score"]) == 1 for r in rows), "judge scores are integers 1-5")
check(all(r["meaning_preserved"] in ("True", "False") for r in rows), "meaning_preserved is Boolean")
B = ("meaning_preserved", "names_ok", "numbers_ok", "negation_ok", "invented")
check(all(all(type(x["steps"]["judge"]["parsed"][b]) is bool for b in B) for x in recs), "all judge responses have real Boolean fields")
check(all(x["steps"][s]["text"].strip() for x in recs for s in ("fr", "he", "en", "judge")), "all intermediate translations and the full judge response are saved")
orig = lambda t: (ROOT / "texts" / f"{t}.txt").read_text(encoding="utf-8").strip()
check(all(x["original"] == orig(x["cond"]["text"]) and x["noisy"] == (ROOT / "runs/noisy" / f"{x['id']}.txt").read_bytes().decode("utf-8") for x in recs), "original and noisy texts preserved and identical to the cached inputs")
check(all(x["metrics"]["cosine_sim"] == float(r["cosine_sim"]) for x, r in zip(recs, rows)), "CSV metrics equal the logged full-precision metrics")
check(all(r["input_tokens"] and r["output_tokens"] and r["seconds"] for r in rows), "token usage and execution time recorded for every loop")
agents = {}
for x in recs:
    for s, st in x["steps"].items():
        a = agents.setdefault(s, dict(model=st["model"], calls=0, **{k: 0 for k in lc.USAGE_KEYS}, cost_usd_estimate=0.0, seconds=0.0))
        a["calls"] += 1; a["seconds"] = round(a["seconds"] + st["seconds"], 2); a["cost_usd_estimate"] = round(a["cost_usd_estimate"] + (st["cost_usd"] or 0), 6)
        for k in lc.USAGE_KEYS: a[k] += st["usage"][k] or 0
print("\nUsage by agent (completed loops only):")
for s, a in agents.items(): print(f"  {s:<6}{a['model']:<7}calls={a['calls']:<3}in={a['input_tokens']:<4}cache_wr={a['cache_creation_input_tokens']:<7}cache_rd={a['cache_read_input_tokens']:<6}out={a['output_tokens']:<6}est${a['cost_usd_estimate']:.4f}")
tot = {k: sum(a[k] for a in agents.values()) for k in lc.USAGE_KEYS}
print(f"  TOTAL calls={sum(a['calls'] for a in agents.values())}  in={tot['input_tokens']}  cache_wr={tot['cache_creation_input_tokens']}  cache_rd={tot['cache_read_input_tokens']}  out={tot['output_tokens']}")
print(f"  CLI cost estimate (not billing): ${sum(a['cost_usd_estimate'] for a in agents.values()):.4f}; summed call time {sum(a['seconds'] for a in agents.values()):.0f}s")
partial = {"loops": [], **{k: 0 for k in lc.USAGE_KEYS}, "cost_usd_estimate": 0.0, "calls": 0}
for p_ in sorted((ROOT / "runs" / f"ckpt-{V}").glob("*.json")):
    c_ = json.loads(p_.read_text(encoding="utf-8"))
    if not c_["metrics"] and c_["steps"]:
        partial["loops"].append(c_["id"])
        for st_ in c_["steps"].values():
            partial["calls"] += 1; partial["cost_usd_estimate"] = round(partial["cost_usd_estimate"] + (st_["cost_usd"] or 0), 6)
            for k in lc.USAGE_KEYS: partial[k] += st_["usage"][k] or 0
if partial["loops"]: print(f"  PLUS partial usage in blocked loops {partial['loops']}: calls={partial['calls']} in={partial['input_tokens']} cache_wr={partial['cache_creation_input_tokens']} out={partial['output_tokens']} est${partial['cost_usd_estimate']:.4f} (not in the totals above)")
(ROOT / "results" / f"{V}-usage-summary.json").write_text(json.dumps({"version": V, **({"partial_blocked_loops_usage": partial} if partial["loops"] else {}), "complete_loops": len(rows), "missing": missing, "agents": agents, "note": "cost = CLI-reported estimate, not subscription billing; completed loops only"}, indent=1), encoding="utf-8")
print("\nVALID (partial: %d/20)" % len(rows) if ok and missing else "\nALL VALID" if ok else "\nVALIDATION FAILED")
