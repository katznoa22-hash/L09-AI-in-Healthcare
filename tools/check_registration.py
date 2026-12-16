"""Ask a fresh Claude Code session which agents it registered (system/init event). Killed before any model reply."""
import subprocess, json
p = subprocess.Popen(["claude", "-p", "ok", "--output-format", "stream-json", "--verbose", "--model", "haiku", "--max-turns", "1"],
                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
agents = []
for line in p.stdout:
    try: d = json.loads(line)
    except ValueError: continue
    if d.get("type") == "system" and d.get("subtype") == "init":
        agents = d.get("agents", []); break
p.kill()
print("Agents registered in a fresh Claude Code session (init event):")
for a in agents: print(("  * " if a.startswith("translator-") or a == "judge" else "    ") + a)
import sys
need = set(sys.argv[1:]) or {"translator-fr", "translator-he", "translator-en"}
print("\nREGISTRATION VERIFIED: required agents found: " + ", ".join(sorted(need)) + "" if need <= set(agents) else "\nREGISTRATION FAILED")
