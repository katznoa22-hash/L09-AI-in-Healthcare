"""Step 12: repository audit (local, read-only). Checks files, links, images, line limits, agents, secrets patterns, temp artifacts."""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; ok = True
def chk(n, c, d=""):
    global ok; ok &= bool(c); print(f"[{'PASS' if c else 'FAIL'}] {n}" + (f" ({d})" if d else ""))
git = lambda *a: subprocess.run(["git", *a], cwd=R, capture_output=True, text=True, encoding="utf-8").stdout
tracked = git("ls-files").splitlines()
need = ["PRD.md", "README.md", "evals.md", "CLAUDE.md", "noise.py", "judge_tools.py", "run_loop.py", "loop_core.py", "plot.py", "confusion.py", "ab_test.py", "label_ui.py",
        "results/A.csv", "results/B.csv", "results/human.csv", "results/ab.md", "results/confusion.md", "results/confusion.png", "results/noise-A.png", "results/ab-comparison.png",
        "results/A-condition-status.csv", "results/B-condition-status.csv", "results/noise-summary-A.csv", "runs/log-A.jsonl", "runs/log-B.jsonl", "versions/judge.md",
        ".claude/agents/translator-fr.md", ".claude/agents/translator-he.md", ".claude/agents/translator-en.md", ".claude/agents/judge.md",
        "versions/A/translator-fr.md", "versions/A/translator-he.md", "versions/A/translator-en.md", "versions/B/translator-fr.md", "versions/B/translator-he.md", "versions/B/translator-en.md",
        "texts/t1.txt", "texts/t2.txt", "texts/t3.txt", "texts/t4.txt", "tests/selftest/orig.txt"]
chk("all required files tracked", not [f for f in need if f not in tracked], ", ".join(f for f in need if f not in tracked))
for f in ("noise.py", "judge_tools.py", "run_loop.py"): n = len((R / f).read_text(encoding="utf-8").splitlines()); chk(f"{f} <= 150 lines", n <= 150, str(n))
chk("agent models: translators haiku, judge sonnet", all(re.search(rf"^model: {m}$", (R / f".claude/agents/{a}.md").read_text(encoding="utf-8"), re.M) for a, m in (("translator-fr", "haiku"), ("translator-he", "haiku"), ("translator-en", "haiku"), ("judge", "sonnet"))))
chk("Version A prompts identical to agent bodies", all((R / f"versions/A/translator-{h}.md").read_text(encoding="utf-8").strip() == (R / f".claude/agents/translator-{h}.md").read_text(encoding="utf-8").split("---", 2)[2].strip() for h in ("fr", "he", "en")))
chk("seeds in code: noise 42, human sample 1, permutation 0", "SEED = 42" in (R / "loop_core.py").read_text(encoding="utf-8") and "Random(1)" in (R / "tools/sample_human.py").read_text(encoding="utf-8") and "SEED = 0" in (R / "ab_test.py").read_text(encoding="utf-8") or "SEED, = 0" in "")
md = ["README.md", "PRD.md", "evals.md", "results/ab.md", "results/confusion.md", "results/evals-tracker.md", "CLAUDE.md"]; bad_links, imgs = [], set()
for f in md:
    base = (R / f).parent
    for m in re.finditer(r"!?\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)", (R / f).read_text(encoding="utf-8")):
        t = m.group(1)
        if t.startswith(("http", "mailto")): continue
        if not (base / t).exists(): bad_links.append(f"{f}->{t}")
        if m.group(0).startswith("!"): imgs.add(Path(base / t).resolve())
chk("no broken relative links or images in docs", not bad_links, "; ".join(bad_links[:5]))
shots = sorted((R / "screenshots").glob("*")); unref = [s.name for s in shots if s.resolve() not in imgs and s.suffix in (".png", ".jpg")]
print(f"[INFO] screenshots: {len(shots)}; not embedded as images in README: {unref}")
pat = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20}|gho_[A-Za-z0-9]{20}|password\s*[:=]", re.I); hits = []
for f in tracked:
    p = R / f
    if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".bin", ".pdf") or not p.is_file(): continue
    try: t = p.read_text(encoding="utf-8")
    except Exception: continue
    for m in pat.finditer(t):
        if "noreply" in m.group(0) or "example" in m.group(0): continue
        hits.append(f"{f}:{m.group(0)[:30]}")
chk("no emails/keys/tokens/passwords in tracked text files", not hits, "; ".join(hits[:6]))
chk("no personal submission docs, PDFs, caches or temp files tracked", not [f for f in tracked if re.search(r"\.pdf$|\.tmp$|\.done$|__pycache__|\.venv|\.safetensors|\.bin$|submission|personal/", f, re.I)])
st = git("status", "--porcelain").strip(); chk("working tree clean", st == "", st.replace("\n", "; ")[:120])
print("AUDIT PASSED" if ok else "AUDIT HAS FAILURES"); sys.exit(0 if ok else 1)
