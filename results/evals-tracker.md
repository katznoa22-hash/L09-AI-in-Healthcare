> Archived per-step tracker (token/cost rows, per-step analysis, evidence log). The final one-page report is [../evals.md](../evals.md).

# evals.md — Evaluation Log

Running log of experiments, analysis, insights and token/cost tracking. Only real results are recorded.

## Token and cost tracker
| Step | Model | Input tokens | Output tokens | Cost (USD) | Notes |
|------|-------|--------------|---------------|-----------|-------|
| 1 | — | 0 | 0 | 0.00 | Setup only; no paid experiment calls |
| 2 | — | 0 | 0 | 0.00 | Texts written and validated locally with Python |
| 3 | — | 0 | 0 | 0.00 | Agents defined; registration check made no model reply |
| 4 | Haiku x3 | 6 (+6,514 cache-write, +2,764 cache-read) | 3,041 | n/a | From real transcripts; price not verified, so cost not computed. Same-session translation by main session: usage not separately available |
| 5 | — | 0 | 0 | 0.00 | Deterministic Python only; no model calls |
| 6 | — | 0 | 0 | 0.00 | Local embedding model only; no API calls |
| 8A | — | 0 | 0 | 0.00 | Local dry run with fixtures only; no model calls |
| 11B | Haiku x45, Sonnet x15 | 120 (+80,507 cache-write, +11,018 cache-read) | 58,157 | 0.1561 (CLI estimate, not billing) | Version B, 15/20 loops; ~3,877 out tokens/loop vs A 2,561; 5 refused conditions recorded no usage |
| 8B | Haiku x48, Sonnet x16 | 132 (+81,323 cache-write, +12,976 cache-read) | 40,984 | 0.1512 (CLI estimate, not billing) | 16 loops; failed refused calls recorded no usage |
| 7 | Sonnet (judge) | 4 (+8,798 cache-write, +7,418 cache-read) | 586 | 0.0389 (CLI-reported, whole headless session incl. Haiku orchestrator) | Judge-only cost not separable |

## Per-step analysis
| Step | Status | Findings / insights |
|------|--------|---------------------|
| 1 Project setup and local embedding model | done | Embedding model verified: 384 dimensions. |
| 2 Create four English evaluation texts | done | All four texts pass validation (60–100 words; t4 has 2 names, 7 numbers, 1 date, 4 negations). Synthetic data only. |
| 3 Create three translation sub-agents, Version A | done | 3 Haiku agents (Read only), one-line prompts; registration verified from a fresh session. |
| 4 First translation loop and context leakage experiment | done | Blind vs same-session outputs nearly identical (9/12 items equal); same-session marginally closer. Numbers and hedge preserved; "suggests" became "shows" in blind (potential semantic shift). Differences descriptively small; significance not tested (n=1); no causal claim. |
| 5 Controlled character and word noise injection | done | noise.py (102 lines, stdlib). Seed 42 reproducible, seed 7 differs, level 0 identity, punctuation preserved. t4: char 83/414 letters (20%), word 18/88 words (20%). |
| 6 Semantic similarity and Levenshtein evaluation | done | Self-test matches instructor refs: ORIG/R1 L=0.7342 cos=0.9838; ORIG/R3 L=0.7595 cos=0.6845 (dist 0.3155). Levenshtein ranks wrong R3 higher; cosine does not, but still gives 0.83 when "not" is removed and 0.98 for because→although. |
| 7 Independent LLM judge with a structured rubric | done | Sonnet judge on ORIG vs R3: score 1, negation lost, name changed, numbers ok; metrics equal Step 6. Valid bare JSON. n=1 test. |
| 8 Automated execution of 20 translation loops, Version A | executed, INCOMPLETE | 16/20 technically completed (11 genuine, 4 non-translation replies, 1 mixed-language hop); 4 provider-blocked at hop 1 (t1-word40, t2-char40, t2-word40, t3-word40). 40%: 4/8 technical, 2/8 genuine. Selection bias: missing loops are all 40% noise. No imputation. See results/A-condition-status.csv. |
| 9 Noise sensitivity visualization and analysis | done | Word noise at 20% lowers cosine/judge more than char noise at 20%; Levenshtein flat -> metrics disagree. Cosine>=0.85 yet judge rejects: seen at 0% and char 20%. Baseline depressed by non-translations; 40% too incomplete/biased (4/8, blocked) for conclusions; no significance claimed. No model calls, 0 tokens. |
| 10 Blind human labeling and confusion matrices | done | n=10 labels (2 yes, 8 no; AI suggestions were consulted, so not fully independent). Judge TP2 FP0 TN8 FN0 (acc 1.0); cosine>=0.85 TP1 FP2 TN6 FN1 (acc 0.70, prec 0.33, rec 0.50). Cosine high but meaning broken: 2 cases (char20). Tiny n, no significance. 0 tokens. |
| 11 Version B and paired permutation hypothesis testing | done | B completed 15/20 (5 blocked; A 16/20). 15 pairs: judge A 2.33 B 2.47 p=0.433 d=0.10; cosine A 0.751 B 0.791 p=0.219 d=0.23 -> improvement NOT statistically demonstrated. Sensitivity (10 valid-in-both pairs): B lower, p>=0.92. B had 0 structural failures vs 5 in A (heuristic). Extra ~51% output tokens not justified. Small n, repeated texts. |
| 12 Evaluation report, reflection and token cost audit | pending | — |

## Evidence log
| File | Description | Raw output |
|------|-------------|-----------|
| screenshots/setup-embedding-model-check.png | Embedding model verification (384-dim) | results/evidence/setup-embedding-model-check.txt |
| screenshots/step02-dataset-validation.png | Dataset validation table | results/evidence/step02-dataset-validation.txt |
| screenshots/step03-agents-registered.png | Agent registration | results/evidence/step03-agents-registered.txt |
| screenshots/step03-agent-validation.png | Agent config validation | results/evidence/step03-agent-validation.txt |
| screenshots/step04-agent-invocations.png | 3 real sub-agent calls (from transcripts) | results/evidence/step04-agent-invocations.txt |
| screenshots/step04-translation-loop-1/2.jpg | Five versions (saved results) | runs/t1-loop.md |
| screenshots/step04-context-comparison.jpg | Comparison table (saved results) | results/step4_comparison.md |
| screenshots/step05-*.png | Noise demos (char, word) and validation | results/evidence/step05-*.txt |
| screenshots/step06-similarity-selftest.png | Instructor self-test (mandatory) | results/evidence/step06-similarity-selftest.txt |
| screenshots/step06-validation.png | judge_tools validation | results/evidence/step06-validation.txt |
| screenshots/step07-judge-agent.png | Judge registered | results/evidence/step07-judge-agent.txt |
| screenshots/step07-judge-validation.png | Judge config validation | results/evidence/step07-judge-validation.txt |
| screenshots/step07-judge-result.png | Judge call + JSON | results/evidence/step07-judge-result.txt |
| screenshots/step08a-dry-run.png | Dry-run validation | results/evidence/step08a-dry-run.txt |
| screenshots/step08a-precheck.png | RAM/auth/estimate precheck | results/evidence/step08a-precheck.txt |
| screenshots/step08b-*.png | Real run end states, progress log, validation | results/evidence/step08b-*.txt |
| screenshots/step08-coverage-audit.png | Coverage audit (aggregate) | results/evidence/step08-coverage-audit.txt |
| screenshots/step09-plot-run.png, step09-noise-figure.png, step09-coverage-figure.png, step09-validation.png | plot.py run (real), graph viewers, aggregate validation | results/evidence/step09-plot-run.txt, step09-validation.txt (viewer shots have no text log) |
| screenshots/step10-confusion-run.png, step10-metrics-table.png, step10-confusion-matrices.png | confusion.py run, metrics table, matrices graph viewer | results/evidence/step10-*.txt |
| screenshots/step11b-*.png | B run log views, live validation/audit/ab_test, A/B graph | results/evidence/step11b-*.txt |
