"""Step 11A: Version B prompt and experimental-control verification (local, no model calls)."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); import loop_core as lc, noise
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(f"  [{'PASS' if c else 'FAIL'}] {n}")
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:12]
pairs = {"fr": ("English", "French"), "he": ("French", "Hebrew"), "en": ("Hebrew", "English")}
for h, (x, y) in pairs.items():
    t = (ROOT / "versions/B" / f"translator-{h}.md").read_text(encoding="utf-8")
    chk(f"B translator-{h}: ROLE/TASK/FORMAT, '{x} to {y}', 3 TASK lines, output-only format",
        re.fullmatch(rf"ROLE:\nYou are a professional translator from {x} to {y}\.\n\nTASK:\nIdentify every name, number, date and negation in the source text before translating\.\nTranslate the text faithfully\.\nCheck that every identified item has been preserved in the translation\.\n\nFORMAT:\nOutput only the final translation\.\nDo not print intermediate notes, explanations, lists or additional commentary\.\n", t) is not None)
chk("Version A prompts unchanged vs. git HEAD (versions/A, .claude/agents)", subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "versions/A", ".claude/agents"], cwd=ROOT).returncode == 0)
pa, pb = lc.load_prompts("A"), lc.load_prompts("B")
chk(f"judge prompt identical in both versions (sha {sha(pa['judge'])})", pa["judge"] == pb["judge"])
chk("translator prompts differ (A != B) for all three hops", all(pa[h] != pb[h] for h in pairs))
chk("models identical: Haiku translators, Sonnet judge; hop order EN->FR->HE->EN", lc.MODELS == {"fr": "haiku", "he": "haiku", "en": "haiku", "judge": "sonnet"} and [h[0] for h in lc.HOPS] == ["fr", "he", "en"])
chk("noise seed 42 constant", lc.SEED == 42)
bad, n, ck = 0, 0, 0
for c in lc.conditions():
    orig = (ROOT / "texts" / f"{c['text']}.txt").read_text(encoding="utf-8").strip()
    fn = {"none": lambda s, lv, sd: s, "char": noise.char_noise, "word": noise.word_noise}[c["noise"]]
    exp = fn(orig, c["level"], 42); n += 1
    cached = ROOT / "runs/noisy" / f"{c['id']}.txt"
    if cached.exists(): bad += cached.read_text(encoding="utf-8").strip("\n") != exp.strip("\n")
    p = ROOT / "runs/ckpt-A" / f"{c['id']}.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8")); ck += 1; bad += (d["noisy"] != exp) + (d["original"] != orig)
chk(f"noisy-input hashes: {n} conditions recomputed (seed 42); cached files and {ck} Version A checkpoints match; one shared cache for A and B", bad == 0)
chk("condition ids identical for A and B (shared grid, 20 conditions)", len({c["id"] for c in lc.conditions()}) == 20)
chk("separate B outputs: runs/ckpt-B, runs/log-B.jsonl, results/B.csv (none exist yet; A untouched)", not any((ROOT / p).exists() for p in ("runs/ckpt-B", "runs/log-B.jsonl", "results/B.csv")) and (ROOT / "results/A.csv").exists())
a = lc.avail_gb(); print(f"\nFree RAM: {a:.2f} GB -> safe workers for a requested 2: {lc.safe_workers(2, a)} (requested 4: {lc.safe_workers(4, a)})")
print("VALIDATION PASSED" if ok else "VALIDATION FAILED"); sys.exit(0 if ok else 1)
