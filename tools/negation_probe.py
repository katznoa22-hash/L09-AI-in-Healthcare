# /// script
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Supplementary local probe (Step 6 analysis): single-edit variants of ORIG, same metrics as judge_tools."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import judge_tools as j
ORIG = j.read_text("tests/selftest/orig.txt")
V = {"'not' removed": ORIG.replace("did not approve", "approved"), "Cohen -> Kahn": ORIG.replace("Cohen", "Kahn"),
     "because -> although": ORIG.replace("because", "although"), "2025 -> 2015": ORIG.replace("2025", "2015")}
print(f"{'Variant of ORIG':<22}{'Levenshtein':>12}{'Cosine sim':>12}{'Cosine dist':>13}")
for k, v in V.items():
    m = j.compare(ORIG, v); print(f"{k:<22}{m['levenshtein_sim']:>12.4f}{m['cosine_sim']:>12.4f}{m['cosine_dist']:>13.4f}")
