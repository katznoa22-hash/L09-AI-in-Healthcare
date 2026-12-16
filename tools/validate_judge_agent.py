"""Step 7: validate .claude/agents/judge.md and versions/judge.md (stdlib only)."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ok = True
def check(c, m):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + m)
raw = (ROOT / ".claude/agents/judge.md").read_bytes().decode("utf-8")
m = re.match(r"---\n(.*?)\n---\n(.*)\Z", raw.replace("\r\n", "\n"), re.S)
fm = dict(l.split(": ", 1) for l in m.group(1).splitlines()); body = m.group(2)
print("judge.md front matter:", fm)
check(fm["name"] == "judge" and fm["model"] == "sonnet", "name=judge, model=sonnet")
check(fm["tools"] == "Bash, Read", "tools = Bash, Read only")
check(fm["description"] == "Independent translation quality assurance judge.", "description as specified")
check(body == (ROOT / "versions/judge.md").read_text(encoding="utf-8").replace("\r\n", "\n"), "versions/judge.md identical to the agent body (no front matter)")
for kw in ["judge_tools.py", "5 = Meaning fully preserved", "1 = Reversed meaning", "names", "numbers and dates", "negations", "invented", "meaning_preserved", "Never estimate or invent metric values"]:
    check(kw.lower() in body.lower(), f"prompt contains: {kw}")
check(not re.search(r"translator|Version [AB]|haiku", body, re.I), "prompt mentions no translator prompts or version labels")
print("\nALL VALID" if ok else "\nVALIDATION FAILED"); sys.exit(0 if ok else 1)
