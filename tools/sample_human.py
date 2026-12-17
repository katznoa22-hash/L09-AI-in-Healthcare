"""Step 10A: reproducible sampling of 10 of the 16 technically completed Version A loops (seed 1) -> results/human.csv.
Selection uses ONLY the id list (sorted) and random.Random(1); no score, metric or text property is read for selection.
Refuses to overwrite an existing human.csv that contains any label."""
import csv, json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
out = ROOT / "results" / "human.csv"
if out.exists() and any(r["human_kept"].strip() for r in csv.DictReader(out.open(encoding="utf-8", newline=""))):
    sys.exit("human.csv already contains labels - refusing to overwrite")
ids = sorted(r["id"] for r in csv.DictReader((ROOT / "results/A.csv").open(encoding="utf-8", newline="")))
assert len(ids) == 16
pick = random.Random(1).sample(ids, 10)           # order is also random -> presentation order carries no information
rows = []
for i in pick:
    ck = json.loads((ROOT / "runs/ckpt-A" / f"{i}.json").read_text(encoding="utf-8"))
    rows.append({"id": i, "original": (ROOT / "texts" / f"{i.split('-')[0]}.txt").read_text(encoding="utf-8").strip(),
                 "final": ck["steps"]["en"]["text"].strip(), "human_kept": ""})
with out.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, ["id", "original", "final", "human_kept"], lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(f"wrote {out.name}: {len(rows)} unique samples (seed 1, from {len(ids)} completed loops), all human_kept empty")
