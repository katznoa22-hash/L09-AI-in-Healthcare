"""Display saved sections of runs/t1-loop.md (saved experiment results, wrapped for readability)."""
import re, sys, textwrap
from pathlib import Path
t = (Path(__file__).resolve().parent.parent / "runs/t1-loop.md").read_text(encoding="utf-8")
secs = re.split(r"\n## ", t)[1:]
want = {"a": [0, 1, 2], "b": [3, 4]}[sys.argv[1]]
print(f"runs/t1-loop.md (saved results) - part {sys.argv[1]}\n")
for i in want:
    head, *body = secs[i].split("\n", 1)
    print("== " + head)
    for para in body[0].strip().split("\n\n"):
        if para.startswith("Translated by"): print(textwrap.fill(para, 118)); continue
        print(textwrap.fill(para.replace("\n", " "), 118)); 
    print()
