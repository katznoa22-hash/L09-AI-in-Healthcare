# /// script
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Step 7: read the REAL transcript of a judge sub-agent call and validate it. Usage: judge_run_report.py AGENT_ID
Writes results/step7_judge_run.json (metadata, tokens, verdict; no system prompts)."""
import glob, json, math, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); import judge_tools as j
aid = sys.argv[1]
meta_f = glob.glob(os.path.expanduser(f"~/.claude/projects/*/*/subagents/agent-{aid}.meta.json"))[0]
meta = json.loads(Path(meta_f).read_text(encoding="utf-8"))
msgs = [json.loads(l) for l in Path(meta_f.replace(".meta.json", ".jsonl")).read_text(encoding="utf-8").splitlines()]
first = next(m for m in msgs if m.get("type") == "user")["message"]["content"]
first = first if isinstance(first, str) else " ".join(b.get("text", "") for b in first)
asst = [m for m in msgs if m.get("type") == "assistant"]
blocks = [b for m in asst for b in m["message"]["content"]]
uses = [(b["name"], b["input"]) for b in blocks if b.get("type") == "tool_use"]
final_blocks = [b for b in blocks if b.get("name") == "SubagentHandback"]
raw = final_blocks[-1]["input"] if final_blocks else next(b["text"] for b in reversed(blocks) if b.get("type") == "text")
raw = json.dumps(raw) if not isinstance(raw, str) else raw
raw_s = raw if isinstance(raw, str) else str(raw)
text = raw_s
try: text = next(iter(json.loads(raw_s).values())) if raw_s.lstrip().startswith("{") and "score" not in raw_s[:20] else raw_s
except Exception: pass
usage = [m["message"]["usage"] for m in asst]
tok = {k: sum(u.get(k, 0) for u in {json.dumps(x, sort_keys=True): x for x in usage}.values()) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}
ok = True
def check(c, m):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + m)
print(f"Judge call: agentType={meta['agentType']} model={meta['model']} finished={meta['finished']}")
print(f"Input received : {first.strip()!r}")
def short(n, i):
    c = i.get("command")
    return "Bash(" + (re.search(r"(uv run judge_tools\.py \S+ \S+)", c).group(1) if c and "judge_tools" in c else "?") + ")" if n == "Bash" else f"{n}({Path(i.get('file_path', '')).name})"
print("Tool calls     : " + "; ".join(short(n, i) for n, i in uses))
res = [b for m in msgs if m.get("type") == "user" and isinstance(m["message"]["content"], list) for b in m["message"]["content"] if b.get("type") == "tool_result"]
for b in res:
    t = b["content"] if isinstance(b["content"], str) else " ".join(x.get("text", "") for x in b["content"])
    if "levenshtein_sim" in t and "score" not in t: print("judge_tools.py output seen by judge:", t.strip()[:200])
try: v = json.loads(text); valid = True
except Exception: v, valid = {}, False
print("Judge raw reply: " + text.strip()[:600])
check(meta["agentType"] == "judge" and "sonnet" in meta["model"], "actual judge sub-agent, Sonnet model")
check(any(n == "Bash" and "judge_tools.py" in i.get("command", "") for n, i in uses), "executed judge_tools.py through Bash")
check(all(n in ("Bash", "Read") for n, _ in uses), "only Bash/Read tools used")
check("Haiku" not in first and "translator" not in first.lower() and "version" not in first.lower() and "tests/selftest/orig.txt" in first and "r3.txt" in first, "input contained only the two file paths (no translations, prompts or version labels)")
check(valid and not text.strip().startswith("```"), "reply is bare valid JSON (no Markdown fence)")
T = {"score": int, "meaning_preserved": bool, "names_ok": bool, "numbers_ok": bool, "negation_ok": bool, "invented": bool, "cosine_sim": float, "levenshtein_sim": float, "reason": str}
check(set(v) == set(T) and all(type(v[k]) is t or (t is float and isinstance(v[k], (int, float)) and not isinstance(v[k], bool)) for k, t in T.items()) if v else False, "required fields and types (booleans are real JSON booleans)")
check(v and 1 <= v["score"] <= 5, "score in 1..5")
ref = j.compare(j.read_text(ROOT / "tests/selftest/orig.txt"), j.read_text(ROOT / "tests/selftest/r3.txt"))
check(v and math.isclose(v["cosine_sim"], ref["cosine_sim"], abs_tol=1e-6) and math.isclose(v["levenshtein_sim"], ref["levenshtein_sim"], abs_tol=1e-6), f"metrics match Step 6 (cos {ref['cosine_sim']:.4f}, lev {ref['levenshtein_sim']:.4f}) within 1e-6")
if v: print("Detected: negation lost =", not v["negation_ok"], "| name changed =", not v["names_ok"], "| meaning preserved =", v["meaning_preserved"], "| score =", v["score"])
print("Tokens (judge sub-agent): ", tok)
(ROOT / "results" / "step7_judge_run.json").write_text(json.dumps({"agent": meta["agentType"], "model": meta["model"], "input": first.strip(), "tools": [n for n, _ in uses], "raw_reply": text.strip(), "tokens": tok, "all_checks_passed": bool(ok)}, indent=1, ensure_ascii=False), encoding="utf-8")
print("\nALL VALID" if ok else "\nVALIDATION FAILED")
