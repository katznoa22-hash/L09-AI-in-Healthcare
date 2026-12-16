"""Step 4: summarise the REAL Claude Code sub-agent execution records (subagents/*.jsonl + meta.json).
Reads only metadata, the first user message and token usage; writes results/step4_agent_runs.json."""
import glob, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
IDS = sys.argv[1:]
base = None
orig_marker = "Background: Early detection"
rows = []
def _base(i):
    return str(Path(glob.glob(str(Path.home() / f".claude/projects/*/*/subagents/agent-{i}.meta.json"))[0]).parent)
for i in IDS:
    base = _base(i)
    meta = json.loads(Path(base, f"agent-{i}.meta.json").read_text(encoding="utf-8"))
    msgs = [json.loads(l) for l in Path(base, f"agent-{i}.jsonl").read_text(encoding="utf-8").splitlines()]
    first = next(m for m in msgs if m.get("type") == "user")["message"]["content"]
    first = first if isinstance(first, str) else " ".join(b.get("text", "") for b in first)
    asst = [m for m in msgs if m.get("type") == "assistant"]
    u = asst[0]["message"]["usage"]
    tools = [b.get("name") for m in asst for b in m["message"]["content"] if b.get("type") == "tool_use"]
    out = next(b["input"] for m in asst for b in m["message"]["content"] if b.get("name") == "SubagentHandback")
    out = json.dumps(out, ensure_ascii=False)
    rows.append(dict(agent=meta["agentType"], model=asst[0]["message"]["model"], finished=meta["finished"],
        input_chars=len(first), input_head=first[:45].replace("\n", " "), has_original_english=orig_marker in first,
        file_tools_used=[t for t in tools if t in ("Read", "Bash", "Glob", "Grep")],
        input_tokens=u["input_tokens"], cache_creation_tokens=u["cache_creation_input_tokens"],
        cache_read_tokens=u["cache_read_input_tokens"], output_tokens=u["output_tokens"]))
(ROOT / "results" / "step4_agent_runs.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
print("REAL sub-agent execution records (Claude Code transcripts)\n")
for n, r in enumerate(rows, 1):
    print(f"Call {n}: {r['agent']:14} model={r['model']}  finished={r['finished']}")
    head = r['input_head'] if r['input_head'].isascii() or r['agent'] != "translator-en" else "<Hebrew text>"
    print(f"   received {r['input_chars']} chars ({head[:28]}...)  original EN visible: {r['has_original_english']}")
    print(f"   file tools: {r['file_tools_used'] or 'none'}  tokens in/cache-wr/cache-rd/out: "
          f"{r['input_tokens']}/{r['cache_creation_tokens']}/{r['cache_read_tokens']}/{r['output_tokens']}")
print("\nTotals: input", sum(r['input_tokens'] for r in rows), "cache-write", sum(r['cache_creation_tokens'] for r in rows),
      "output", sum(r['output_tokens'] for r in rows), "(cost not computed: pricing not verified)")
