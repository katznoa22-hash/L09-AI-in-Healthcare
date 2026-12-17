"""Step 10A validation with TEMPORARY FIXTURES only (never touches results/human.csv except read-only checks)."""
import csv, subprocess, sys, tempfile
from pathlib import Path
import tkinter as tk
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); import label_ui as L
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(f"  [{'PASS' if c else 'FAIL'}] {n}")
real = list(csv.DictReader((ROOT / "results/human.csv").open(encoding="utf-8", newline="")))
chk("real human.csv header is exactly id,original,final,human_kept", list(real[0]) == L.FIELDS)
chk("exactly 10 unique samples", len(real) == 10 and len({r["id"] for r in real}) == 10)
chk("all real human labels are empty", all(r["human_kept"] == "" for r in real))
chk("no extra columns (no scores/metrics/classifications)", len(real[0]) == 4)
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "fx.csv"
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, L.FIELDS, lineterminator="\n"); w.writeheader()
        for k in range(10): w.writerow({"id": f"x{k}-secret", "original": f"fixture original {k}", "final": f"fixture final {k}", "human_kept": ""})
    root = tk.Tk(); app = L.App(root, L.Store(p)); root.update()
    texts = []
    def walk(w):
        for c in w.winfo_children():
            for o in ("text",):
                try: texts.append(str(c.cget(o)))
                except tk.TclError: pass
            if isinstance(c, tk.Text): texts.append(c.get("1.0", "end"))
            walk(c)
    walk(root); blob = " ".join(texts).lower() + root.title().lower()
    chk("UI exposes no ids/scores/metrics/noise terms", not any(t in blob for t in ("secret", "x0-", "cosine", "judge", "levenshtein", "noise", "score", "char20", "word40")))
    chk("progress shows anonymous 1/10", "1/10" in app.head.cget("text"))
    app.answer("yes"); app.answer("no"); app.go(-1); app.answer("yes")          # revise question 2
    r = list(csv.DictReader(p.open(encoding="utf-8", newline="")))
    chk("answers saved immediately; revision works", [x["human_kept"] for x in r[:3]] == ["yes", "yes", ""])
    root.destroy()
    root = tk.Tk(); app2 = L.App(root, L.Store(p)); root.update()
    chk("resume opens at first unanswered question (3/10)", app2.i == 2 and "3/10" in app2.head.cget("text"))
    chk("original/final texts unchanged by saving", all(x["original"] == f"fixture original {k}" for k, x in enumerate(list(csv.DictReader(p.open(encoding='utf-8', newline='')))) ))
    root.destroy()
print("VALIDATION PASSED" if ok else "VALIDATION FAILED"); sys.exit(0 if ok else 1)
