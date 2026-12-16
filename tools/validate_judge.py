"""Step 6 validation of judge_tools.py (run with: uv run tools/validate_judge.py)."""
# /// script
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
import json, math, re, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); import judge_tools as j
ok = True
def check(c, m):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + m)
ORIG = "Dr. Cohen did not approve the budget for 2025, because the report arrived late."
R1 = "Dr. Cohen did not approve the 2025 budget because the report came late."
R3 = "Dr. Kahn approved the budget for 2025, although the report arrived late."
for n, s in (("orig", ORIG), ("r1", R1), ("r3", R3)):
    check(j.read_text(ROOT / "tests/selftest" / f"{n}.txt") == s, f"tests/selftest/{n}.txt matches the slide sentence exactly")
same = j.compare(ORIG, ORIG)
check(math.isclose(same["cosine_sim"], 1, abs_tol=1e-6) and same["levenshtein_sim"] == 1, "identical texts: cosine_sim ~ 1, levenshtein_sim = 1")
check(abs(same["cosine_dist"]) < 1e-6, "identical texts: cosine_dist ~ 0")
m = j.compare(ORIG, R3)
check(math.isclose(m["cosine_dist"], 1 - m["cosine_sim"], abs_tol=1e-12), "cosine_dist == 1 - cosine_sim")
check(math.isclose(j.levenshtein_sim("kitten", "sitting"), 1 - 3 / 7), "levenshtein_sim('kitten','sitting') = 1 - 3/7")
check(j.levenshtein_sim("", "") == 1.0 and j.levenshtein_sim("", "abc") == 0.0, "empty strings handled")
rev = j.compare(R3, ORIG)
check(all(math.isclose(m[k], rev[k], abs_tol=1e-6) for k in m), "input order does not matter")
check(j._model().get_embedding_dimension() == 384 and j.MODEL_NAME == "paraphrase-multilingual-MiniLM-L12-v2", "required model, 384-dim, local cache")
r = subprocess.run(["uv", "run", "judge_tools.py", "tests/selftest/orig.txt", "tests/selftest/r1.txt"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
d = json.loads(r.stdout)
check(r.returncode == 0 and set(d) == {"levenshtein_sim", "cosine_sim", "cosine_dist"}, f"CLI returns valid JSON with 3 keys: {json.dumps({k: round(v, 4) for k, v in d.items()})}")
r = subprocess.run(["uv", "run", "judge_tools.py", "--selftest"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
check(r.returncode == 0 and "ORIG vs R1" in r.stdout and "ORIG vs R3" in r.stdout, "--selftest executes successfully")
src = (ROOT / "judge_tools.py").read_text(encoding="utf-8"); n = src.count("\n")
check(n <= 150 and "# /// script" in src and "rapidfuzz" in src and "sentence-transformers" in src, f"judge_tools.py: {n} lines (<=150), inline PEP 723 dependencies")
print("\nALL VALID" if ok else "\nVALIDATION FAILED"); sys.exit(0 if ok else 1)
