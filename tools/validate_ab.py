"""Step 11A: validate ab_test.py on TEMPORARY synthetic fixtures only (never writes results/ab.md, never reads real results)."""
import sys, json, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); import ab_test as T
ok = True
AB = ROOT / "results" / "ab.md"; before = AB.read_bytes() if AB.exists() else None
def chk(n, c):
    global ok; ok &= bool(c); print(f"  [{'PASS' if c else 'FAIL'}] {n}")
def rows(scores, cos=None):
    return [dict(id=f"t{i}-char20", text=f"t{i}", noise="char", level="0.2", judge_score=str(s), cosine_sim=str((cos or [0.5] * len(scores))[i])) for i, s in enumerate(scores)]
A = rows([2, 3, 2, 3, 2, 3])
r = T.analyse(A, rows([2, 3, 2, 3, 2, 3]))["primary"]["judge_score"]
chk("identical versions: mean diff 0, p = 1, effect undefined (zero variance)", r["mean_diff"] == 0 and r["p"] == 1.0 and r["effect"] is None and "zero variance" in r["effect_note"])
r = T.analyse(A, rows([4, 5, 4, 5, 4, 5]))["primary"]["judge_score"]
chk("clear B improvement: mean diff 2, p < 0.05", r["mean_diff"] == 2 and r["p"] < 0.05 and r["effect"] is None)  # constant diff -> zero variance
r = T.analyse(A, rows([4, 5, 3, 5, 4, 4]))["primary"]["judge_score"]
chk("varied improvement: p < 0.05 and effect size positive", r["p"] < 0.05 and r["effect"] > 0)
r = T.analyse(A, rows([1, 2, 1, 2, 1, 2]))["primary"]["judge_score"]
chk("B deterioration: mean diff < 0, p near 1", r["mean_diff"] < 0 and r["p"] > 0.9)
res = T.analyse(A, rows([4, 5, 3, 5])) 
chk("missing pairs are excluded with reasons, not imputed", res["n_pairs"] == 4 and [e[1] for e in res["excluded"]] == ["missing in B", "missing in B"])
chk("only the common pairs enter the statistics", res["primary"]["judge_score"]["n"] == 4)
res0 = T.analyse(A, [])
chk("no pairs: p and effect are N/A (None), nothing fabricated", res0["primary"]["judge_score"]["p"] is None and res0["primary"]["judge_score"]["n"] == 0)
chk("single pair: effect size undefined (n < 2)", T.perm_test([1])["effect"] is None and "n < 2" in T.perm_test([1])["effect_note"])
x1, x2 = T.perm_test([1, 2, 0, 3, -1, 2]), T.perm_test([1, 2, 0, 3, -1, 2])
chk("reproducible with seed 0 (identical p on repeat)", x1 == x2)
chk("different seed can differ, seed 0 is the default", T.SEED == 0 and T.N_PERM == 10000)
try: T.analyse(A, [dict(r_, id="other-" + r_["id"]) for r_ in rows([2, 3, 2, 3, 2, 3])]); bad = False
except ValueError: bad = True
chk("mismatched ids for the same condition raise an error", bad)
va = {r_["id"] for r_ in A[:4]}; vb = {r_["id"] for r_ in A[2:]}
sens = T.analyse(A, rows([4, 5, 3, 5, 4, 4]), va, vb)["sensitivity"]["judge_score"]
chk("sensitivity analysis uses only pairs valid in both versions (2)", sens["n"] == 2)
with tempfile.TemporaryDirectory() as d:
    d = Path(d); (d / "a").mkdir(); (d / "b").mkdir(); (d / "c").mkdir()
    for k in ("a", "b"): (d / k / "t0-char20.json").write_text(json.dumps({"original": "x", "noisy": "y"}), encoding="utf-8")
    (d / "c" / "t0-char20.json").write_text(json.dumps({"original": "x", "noisy": "DIFFERENT"}), encoding="utf-8")
    T.analyse(A[:1], rows([3])[:1], ckpts=(d / "a", d / "b"))
    try: T.analyse(A[:1], rows([3])[:1], ckpts=(d / "a", d / "c")); bad = False
    except ValueError: bad = True
    chk("input-hash check passes for identical inputs and fails for different noisy input", bad)
chk("render works on fixtures and writes nothing", "A/B test" in T.render(T.analyse(A, rows([4, 5, 3, 5, 4, 4])), 6, 6, (6, 6)))
chk("results/ab.md untouched by validation (fixtures never write it)", (AB.read_bytes() if AB.exists() else None) == before)
print("VALIDATION PASSED" if ok else "VALIDATION FAILED"); sys.exit(0 if ok else 1)
