"""Step 9 validation: recompute every plotted aggregate independently from the CSVs (stdlib only, no model).
Prints aggregates only; groups with n<2 are masked (blind human evaluation)."""
import csv, re, struct, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "results"
rd = lambda p: list(csv.DictReader((R / p).open(encoding="utf-8", newline="")))
A, S, T = rd("A.csv"), {r["id"]: r for r in rd("A-condition-status.csv")}, rd("noise-summary-A.csv")
ok = True
def chk(name, cond):
    global ok; ok &= bool(cond); print(f"  [{'PASS' if cond else 'FAIL'}] {name}")
chk("A.csv ids are a subset of the status CSV, all technically_completed", all(S[r["id"]]["technically_completed"] == "True" for r in A))
chk("status CSV has 20 unique planned conditions", len(S) == 20)
mean = lambda v: sum(v) / len(v)
bad = 0; n_rows = 0
for t in T:
    only = t["analysis"].startswith("B")
    rs = [r for r in A if r["noise"] == t["noise"] and float(r["level"]) == float(t["level"]) and (not only or S[r["id"]]["genuine_translation"] == "True")]
    n_rows += 1
    if len(rs) != int(t["n_observed"]): bad += 1; continue
    if not rs:
        bad += t["cosine_sim"] != "N/A"; continue
    exp = {"cosine_sim": mean([float(r["cosine_sim"]) for r in rs]), "levenshtein_sim": mean([float(r["levenshtein_sim"]) for r in rs]), "judge_over_5": mean([int(r["judge_score"]) / 5 for r in rs])}
    bad += any(abs(exp[k] - float(t[k])) > 1e-6 for k in exp)
chk(f"all {n_rows} summary rows match an independent recomputation (means and n)", bad == 0)
exp_n = {("none", 0.0): 4, ("char", 0.2): 4, ("char", 0.4): 3, ("word", 0.2): 4, ("word", 0.4): 1}
got = {(t["noise"], float(t["level"])): int(t["n_observed"]) for t in T if t["analysis"].startswith("A")}
chk("technical coverage 4/4, 4/4, 3/4, 4/4, 1/4", got == exp_n)
chk("no zero-imputation: every observed metric comes from a real row (n_observed <= 4, N/A for empty groups)", all(int(t["n_observed"]) <= 4 and (int(t["n_observed"]) > 0 or t["cosine_sim"] == "N/A") for t in T))
chk("values within [0,1]", all(0 <= float(t[k]) <= 1 for t in T for k in ("cosine_sim", "levenshtein_sim", "judge_over_5") if t[k] != "N/A"))
for name in ("noise-A.png", "coverage-A.png"):
    b = (R / name).read_bytes(); w, h = struct.unpack(">II", b[16:24]); m = re.search(rb"pHYs(.{4})(.{4})(.)", b, re.S)
    dpi = round(struct.unpack(">I", m.group(1))[0] * 0.0254) if m else 0
    chk(f"{name}: {w}x{h}px, {dpi} dpi", w >= 3000 and dpi >= 299)
print("VALIDATION PASSED" if ok else "VALIDATION FAILED"); sys.exit(0 if ok else 1)
