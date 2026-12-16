# evals.md — Evaluation Log

Running log of experiments, analysis, insights and token/cost tracking. Only real results are recorded.

## Token and cost tracker
| Step | Model | Input tokens | Output tokens | Cost (USD) | Notes |
|------|-------|--------------|---------------|-----------|-------|
| 1 | — | 0 | 0 | 0.00 | Setup only; no paid experiment calls |
| 2 | — | 0 | 0 | 0.00 | Texts written and validated locally with Python |
| 3 | — | 0 | 0 | 0.00 | Agents defined; registration check made no model reply |

## Per-step analysis
| Step | Status | Findings / insights |
|------|--------|---------------------|
| 1 Project setup and local embedding model | done | Embedding model verified: 384 dimensions. |
| 2 Create four English evaluation texts | done | All four texts pass validation (60–100 words; t4 has 2 names, 7 numbers, 1 date, 4 negations). Synthetic data only. |
| 3 Create three translation sub-agents, Version A | done | 3 Haiku agents (Read only), one-line prompts; registration verified from a fresh session. |
| 4 First translation loop and context leakage experiment | pending | — |
| 5 Controlled character and word noise injection | pending | — |
| 6 Semantic similarity and Levenshtein evaluation | pending | — |
| 7 Independent LLM judge with a structured rubric | pending | — |
| 8 Automated execution of 20 translation loops, Version A | pending | — |
| 9 Noise sensitivity visualization and analysis | pending | — |
| 10 Blind human labeling and confusion matrices | pending | — |
| 11 Version B and paired permutation hypothesis testing | pending | — |
| 12 Evaluation report, reflection and token cost audit | pending | — |

## Evidence log
| File | Description | Raw output |
|------|-------------|-----------|
| screenshots/setup-embedding-model-check.png | Embedding model verification (384-dim) | results/evidence/setup-embedding-model-check.txt |
| screenshots/step02-dataset-validation.png | Dataset validation table | results/evidence/step02-dataset-validation.txt |
| screenshots/step03-agents-registered.png | Agent registration | results/evidence/step03-agents-registered.txt |
| screenshots/step03-agent-validation.png | Agent config validation | results/evidence/step03-agent-validation.txt |
