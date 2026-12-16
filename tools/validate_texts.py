"""Validate the Step 2 dataset: word counts and key meaning-bearing features."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
META = {
 "t1.txt": ("Academic abstract", [], ["1,240","94.1%","89.7%","90.3%","92.5%","0.03","five"],
            [], ["declined","may reduce"], "Technical terms, percentages, hedging (may/suggests)"),
 "t2.txt": ("Short news article", ["Northbridge Memorial Hospital","Helen Marsh"], ["8,500","212","37","six-month"],
            ["March 14, 2026","September"], ["probably"], "Proper nouns, quoted speech, counts, date"),
 "t3.txt": ("Informal / idiomatic", [], [],
            [], ["not brush"], "Idioms: heart skipped a beat, gut feeling, better safe than sorry, second opinion, weight off my shoulders, cloud nine"),
 "t4.txt": ("Factual medical report", ["Daniel Cohen","Maria Alvarez"], ["58","142/91","126","500","twice daily","four weeks","two"],
            ["12 January 2026"], ["no signs","does not","no history","not confirmed"], "Negations, confirmed vs suspected, doses, units"),
}
NEG = re.compile(r"\b(no|not|never|none|without|nor|n't|neither)\b", re.I)
def main():
    rows, ok = [], True
    for f, (genre, names, nums, dates, _, chal) in META.items():
        t = (ROOT/"texts"/f).read_text(encoding="utf-8").strip()
        wc = len(t.split()); neg = len(NEG.findall(t))
        n_names = sum(n in t for n in names); n_nums = sum(n in t for n in nums); n_dates = sum(d in t for d in dates)
        good = 60 <= wc <= 100
        if f=="t4.txt": good &= n_names>=2 and n_nums>=2 and n_dates>=1 and neg>=1
        if f=="t2.txt": good &= n_names>=2 and n_dates>=1
        ok &= good
        rows.append((f, genre, wc, n_names, n_nums, n_dates, neg, chal, "PASS" if good else "FAIL"))
    print(f"{'File':8}{'Genre':24}{'Words':>6}{'Names':>6}{'Nums':>6}{'Dates':>6}{'Negs':>5}  Status")
    for r in rows: print(f"{r[0]:8}{r[1]:24}{r[2]:>6}{r[3]:>6}{r[4]:>6}{r[5]:>6}{r[6]:>5}  {r[8]}")
    print("\nTranslation challenges:")
    for r in rows: print(f"  {r[0]}: {r[7]}")
    print("\nALL VALID" if ok else "\nVALIDATION FAILED"); sys.exit(0 if ok else 1)
main()
