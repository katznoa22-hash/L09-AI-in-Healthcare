# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Step 10B: confusion matrices vs. human labels (local only). Positive class = meaning preserved.
A: LLM judge (meaning_preserved). B: cosine similarity >= 0.85.  -> results/confusion.md, results/confusion.png"""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parent / "results"
TH = 0.85
rd = lambda p: list(csv.DictReader((R / p).open(encoding="utf-8", newline="")))
H = rd("human.csv"); A = {r["id"]: r for r in rd("A.csv")}
assert len(H) == 10 and len({r["id"] for r in H}) == 10 and all(r["human_kept"] in ("yes", "no") for r in H), "invalid human.csv"
rows = []
for h in H:
    a = A[h["id"]]
    rows.append({"id": h["id"], "human": h["human_kept"] == "yes", "judge": a["meaning_preserved"] == "True", "cos": float(a["cosine_sim"]), "cos_pred": float(a["cosine_sim"]) >= TH})

def stats(key):
    tp = sum(r["human"] and r[key] for r in rows); fp = sum(not r["human"] and r[key] for r in rows)
    tn = sum(not r["human"] and not r[key] for r in rows); fn = sum(r["human"] and not r[key] for r in rows)
    div = lambda a, b: a / b if b else None
    return dict(TP=tp, FP=fp, TN=tn, FN=fn, accuracy=div(tp + tn, len(rows)), precision=div(tp, tp + fp), recall=div(tp, tp + fn))

S = {"LLM judge (meaning_preserved)": stats("judge"), f"Cosine similarity >= {TH}": stats("cos_pred")}
fmt = lambda v: "undefined (0/0)" if v is None else f"{v:.3f}"
pos, neg = sum(r["human"] for r in rows), sum(not r["human"] for r in rows)

md = ["# Confusion matrices vs. submitted human labels (Version A, n = 10)", "",
      "Positive class = *meaning preserved*. Human labels: yes = positive. Predictions: judge `meaning_preserved`; cosine >= 0.85. "
      f"Human label counts: {pos} yes, {neg} no. Descriptive only; no significance claimed.", "",
      "| Method | TP | FP | TN | FN | Accuracy | Precision | Recall |", "|---|--:|--:|--:|--:|--:|--:|--:|"]
for k, s in S.items():
    md.append(f"| {k} | {s['TP']} | {s['FP']} | {s['TN']} | {s['FN']} | {fmt(s['accuracy'])} | {fmt(s['precision'])} | {fmt(s['recall'])} |")
md += ["", "Undefined metrics (0/0) are reported as undefined, never as 0 or 1.", "", "## Per-sample comparison (anonymous order = human.csv order)", "",
       "| # | id | human | judge | cosine | cosine>=0.85 |", "|--:|---|---|---|--:|---|"]
for i, r in enumerate(rows, 1):
    md.append(f"| {i} | {r['id']} | {'yes' if r['human'] else 'no'} | {'yes' if r['judge'] else 'no'} | {r['cos']:.3f} | {'yes' if r['cos_pred'] else 'no'} |")
(R / "confusion.md").write_text("\n".join(md) + "\n", encoding="utf-8")

fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, (name, s) in zip(axes, S.items()):
    m = [[s["TP"], s["FP"]], [s["FN"], s["TN"]]]
    ax.imshow(m, cmap="Blues", vmin=0, vmax=10)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{["TP", "FP", "FN", "TN"][i * 2 + j]}\n{m[i][j]}", ha="center", va="center", fontsize=18, color="white" if m[i][j] > 5 else "black")
    ax.set_xticks([0, 1], ["Human: preserved\n(yes)", "Human: changed\n(no)"]); ax.set_yticks([0, 1], ["Predicted:\npreserved", "Predicted:\nchanged"])
    ax.xaxis.tick_top(); ax.xaxis.set_label_position("top")
    ax.set_title(f"{name}\nacc {fmt(s['accuracy'])} | prec {fmt(s['precision'])} | rec {fmt(s['recall'])}", fontsize=11, pad=48)
fig.suptitle("Version A: confusion matrices vs. human labels (n = 10, positive = meaning preserved)", fontsize=13, y=0.01, va="bottom")
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(R / "confusion.png", dpi=200, facecolor="white")

print("Confusion matrices vs submitted human labels (n=10, positive = meaning preserved)")
print(f"human labels: yes={pos} no={neg}\n")
print(f"{'method':<32}{'TP':>3}{'FP':>3}{'TN':>3}{'FN':>3}{'acc':>7}{'prec':>16}{'rec':>16}")
for k, s in S.items():
    print(f"{k:<32}{s['TP']:>3}{s['FP']:>3}{s['TN']:>3}{s['FN']:>3}{fmt(s['accuracy']):>7}{fmt(s['precision']):>16}{fmt(s['recall']):>16}")
print("\nFiles: results/confusion.md, results/confusion.png")
