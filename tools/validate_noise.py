"""Step 5 self-validation of noise.py."""
import hashlib, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); import noise
ok = True
def check(c, m):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + m)
files = sorted((ROOT / "texts").glob("t*.txt"))
before = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
t = (ROOT / "texts/t4.txt").read_text(encoding="utf-8")
conds = [("char", .2), ("char", .4), ("word", .2), ("word", .4)]
run = lambda ty, lv, sd=42: (noise.char_noise if ty == "char" else noise.word_noise)(t, lv, sd)
for ty, lv in conds:
    a, b, c7 = run(ty, lv), run(ty, lv), run(ty, lv, 7)
    check(a == b, f"{ty} {lv:.0%}: seed 42 repeated -> identical output")
    check(a != c7, f"{ty} {lv:.0%}: seed 7 -> different output")
    check(a != t, f"{ty} {lv:.0%}: text actually changed")
    check(run(ty, 0) == t, f"{ty}: level 0 returns the original exactly")
punct = lambda s: re.findall(r"[^\w\s]", s)
check(punct(run("word", .4)) == punct(t), "word noise preserves every punctuation mark (and order)")
check(punct(run("char", .4)) == punct(t), "char noise preserves every punctuation mark (and order)")
check(re.findall(r"\s+", run("word", .4)) == re.findall(r"\s+", t), "word noise preserves whitespace exactly")
check(not re.search(r"\s{2,}|^\s", run("char", .4)), "char noise introduces no extra whitespace")
for lv in (-0.1, 1.5):
    try: noise.char_noise(t, lv); check(False, f"level {lv} rejected")
    except ValueError: check(True, f"level {lv} rejected (must be 0..1)")
n_letters = sum(c.isascii() and c.isalpha() for c in t); n_words = len(noise.WORD_RE.findall(t))
check(n_letters > 0 and n_words > 0, f"selected units: char 20% -> {noise.count_for(.2, n_letters)} of {n_letters} letters; word 20% -> {noise.count_for(.2, n_words)} of {n_words} words")
for ty, lv in conds:
    r = subprocess.run(["uv", "run", "noise.py", "texts/t4.txt", "--type", ty, "--level", str(lv), "--seed", "42"], cwd=ROOT, capture_output=True)
    check(r.returncode == 0 and r.stdout.decode("utf-8") == run(ty, lv), f"CLI `--type {ty} --level {lv} --seed 42` runs and matches API")
check(before == {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, "original texts/t1-t4 unchanged (SHA-256)")
src = (ROOT / "noise.py").read_text(encoding="utf-8"); lines = src.count("\n")
check(lines <= 150, f"noise.py has {lines} lines (<= 150)")
mods = set(re.findall(r"^(?:import|from) (\w+)", src, re.M))
std = {m for m in mods if m in sys.stdlib_module_names}
check(mods == std, f"standard library only: {sorted(mods)}")
print("\nALL VALID" if ok else "\nVALIDATION FAILED"); sys.exit(0 if ok else 1)
