"""Validate Step 3: Version A agent definitions and saved prompts."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PAIRS = {"translator-fr": ("English", "French"), "translator-he": ("French", "Hebrew"), "translator-en": ("Hebrew", "English")}
ok = True
def check(cond, msg):
    global ok; ok &= bool(cond); print(("  PASS " if cond else "  FAIL ") + msg)
for n, (x, y) in PAIRS.items():
    a = (ROOT/".claude/agents"/f"{n}.md"); v = ROOT/"versions/A"/f"{n}.md"
    raw = a.read_bytes(); raw.decode("utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)\Z", raw.decode("utf-8"), re.S)
    fm = dict(l.split(": ", 1) for l in m.group(1).splitlines()); body = m.group(2).strip("\n")
    expected = f"Translate the text you receive from {x} to {y}. Output only the translation."
    print(f"{n}: name={fm['name']} model={fm['model']} tools={fm['tools']}")
    print(f"  prompt: {body}")
    check(fm["name"] == n and fm["model"] == "haiku" and fm["tools"] == "Read", "front matter (name, model=haiku, tools=Read)")
    check(body == expected and "\n" not in body, f"single-line prompt, direction {x} -> {y}")
    check(v.read_text(encoding="utf-8").strip("\n") == body, "versions/A prompt identical to agent body (no front matter)")
print("\nALL VALID" if ok else "\nVALIDATION FAILED"); sys.exit(0 if ok else 1)
