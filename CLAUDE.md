# CLAUDE.md — L09-AI-in-Healthcare

Individual assignment, Lesson 09 (Evals: Translation Loop), Part B only. No bonus, no Homework 04.
Topic: AI in healthcare — AI-assisted diagnosis; preserving medical meaning across translations.
Chat with the user in Hebrew. Code and docs in professional English. UTF-8 everywhere (paths contain Hebrew + spaces; quote them).

## Experiment constraints
- Loop: English -> French -> Hebrew -> English. Three independent translation sub-agents (Haiku), one per hop.
- Independent QA judge (Sonnet), scores 1-5. Judge never sees the translators' reasoning.
- Four fictional English healthcare texts, 60-100 words each: academic, news, informal, factual.
- Conditions: none, char 20%, char 40%, word 20%, word 40%. Noise seed = 42.
- Metrics: normalized Levenshtein similarity; cosine similarity/distance with
  `paraphrase-multilingual-MiniLM-L12-v2` (384-dim, local HF cache, never committed). Threshold cosine >= 0.85.
- Version A = simple prompts; Version B = improved structured prompts. 20 loops per version.
- Blind human evaluation: 10 samples, seed 1. Confusion matrices (human vs judge; human vs cosine>=0.85),
  accuracy/precision/recall.
- Paired permutation test: 10,000 sign flips, seed 0, one-sided p-value + effect size.
- Track token usage and cost per run.

## Token efficiency rules
- Be concise. Do not print whole files; read only relevant parts.
- Use Python for all deterministic calculations (metrics, stats, plots) — never by LLM estimation.
- Avoid unnecessary sub-agent calls; reuse cached results and models.
- Never rerun a successful expensive experiment; check `runs/` and `results/` first.
- Update docs incrementally (README checklist, PRD only when scope changes).
- Commit meaningfully after each completed stage.
- NEVER fabricate data, results, screenshots or evidence. Unfinished work stays marked "pending".

## Stages (official)
1 Setup+embedding · 2 Four texts · 3 Three sub-agents (A) · 4 First loop + context leakage 📸 ·
5 Char/word noise · 6 Cosine+Levenshtein 📸 · 7 LLM judge rubric · 8 20 loops (A) ·
9 Noise sensitivity graph 📸 · 10 Human labels + confusion matrices 📸 · 11 Version B + permutation test 📸 ·
12 Report, reflection, token cost audit. Remind the user to take a real screenshot at each 📸 checkpoint.
Keep `evals.md` updated (analysis, insights, tokens, cost). Final: personal PDF on instructor template (outside Git);
verify instructor repo access before submission. Do not start a step until told.

## Evidence automation (every stage)
- Real screenshots only: `uv run --with pillow python tools/shot.py run --out screenshots/stepNN-name.png --title "L09 ..." -- "<cmd>"`
  (runs cmd in a dedicated console, tees raw output to `results/evidence/`, captures that window only). Never fake or redraw output.
- Capture from the cached/finished run (a cheap summary/print script); never rerun paid experiments just for a screenshot.
- After each stage: view the PNG to verify readability, embed it in README with a relative path, add analysis, tick checklist,
  update evals.md, verify links, commit and push. No personal data/credentials in captures. No invitations/visibility changes unasked.
- Needed shots: s4 (3 agent calls, 5 versions, blind vs same-session) · s6 (judge_tools.py, Lev+cosine table) · s9 (graph + output) ·
  s10 (both matrices, acc/prec/rec) · s11 (A vs B, permutation, p, effect size) · plus agents registered, 20 loops done, token/cost.
  Graph PNGs are saved in `results/`; capture them in a viewer window or via the console output.

## Computer safety (permanent)
Never terminate existing user applications, personal windows, shared processes or unrelated browser tabs. Never force-close
applications by process name. Only close isolated processes created for this project after verifying ownership.
Never capture unrelated personal content. Preserve all existing user files and unsaved work.

## Repo layout
`.claude/agents/` agent definitions · `texts/` source texts · `versions/A|B/` prompts ·
`evals.md` analysis/cost log · `runs/` raw run logs · `results/` metrics, graphs, tables · `screenshots/` instructor checkpoints.

## Git / GitHub
- Personal account only (verify with `gh auth status` before pushing). Never use another person's account.
- Branch `main`; private repo `L09-AI-in-Healthcare`. No secrets, tokens or model weights in Git.
- Do not change global Git config.
