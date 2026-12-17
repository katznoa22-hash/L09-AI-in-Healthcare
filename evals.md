# Evals Report — AI in Healthcare: Preserving Medical Meaning Across Translations

## 1. Experimental setup
- **Loop:** English → French → Hebrew → English with three independent Haiku sub-agents (one per hop). **Judge:** independent Sonnet agent, 1–5 rubric, never sees translator reasoning.
- **Data:** 4 fictional healthcare texts (academic, news, informal, factual; 84–93 words) × 5 conditions (none, char 20/40%, word 20/40%), noise seed 42 = 20 planned loops per version.
- **Versions:** A = one-line prompts; B = structured ROLE/TASK/FORMAT prompts (identify names, numbers, dates, negations, verify). Same texts, inputs, models, judge prompt, metrics.
- **Metrics:** normalized Levenshtein, cosine (`paraphrase-multilingual-MiniLM-L12-v2`, 384-d; threshold 0.85), judge score. Human check: 10 samples (seed 1).

## 2. Results
| | Version A | Version B |
|---|--:|--:|
| Technically completed loops (of 20) | 16 | 15 |
| Structurally valid translations (heuristic) | 11 | 15 |
| Provider-blocked conditions | 4 | 5 |
| **Primary: 15 matched pairs** — mean judge (1–5) | 2.333 | 2.467 (p = 0.433, d = 0.10) |
| **Primary: 15 matched pairs** — mean cosine | 0.751 | 0.791 (p = 0.219, d = 0.23) |
| Sensitivity: 10 valid-in-both pairs — judge / cosine | 2.700 / 0.800 | 2.400 / 0.764 (p = 1.00 / 0.92) |

**H0:** B is not better than A; **H1:** B is better (one-sided paired permutation, 10,000 sign flips, seed 0, α = 0.05). **Conclusion:** improvement was *not statistically demonstrated* (a valid outcome; not evidence that B is worse). **Human labels (n = 10; 2 yes, 8 no):** judge TP 2 / FP 0 / TN 8 / FN 0 (acc 1.00); cosine ≥ 0.85 TP 1 / FP 2 / TN 6 / FN 1 (acc 0.70, precision 0.33, recall 0.50). **Noise:** word noise at 20% lowered cosine and judge more than character noise; Levenshtein barely moved (descriptive, n ≤ 4).
Files: [A.csv](results/A.csv) · [B.csv](results/B.csv) · [noise-A.png](results/noise-A.png) · [confusion.md](results/confusion.md) · [confusion.png](results/confusion.png) · [ab.md](results/ab.md) · [verification](results/verification.md) · [README](README.md)

## 3. Metric limitations
- **Levenshtein:** misleading when a faithful paraphrase changes many characters (low score) or when a dropped "not" leaves most characters intact (high score).
- **Cosine:** misleading because embeddings stay close for sentences that differ by a negation, name or number (two loops had cosine > 0.9 yet were labeled "meaning changed").
- **LLM judge:** one model with one rubric and an ordinal scale; it can be prompt-sensitive, share biases with the translators and cannot check ground truth (its agreement here may be influenced by the labeling limitation below).

## 4. The 10/90 audit (recorded usage; CLI estimates, not billing; [details](results/token-audit.md))
| Category | Calls | Input | Cache write | Cache read | Output | Total tokens | Est. cost† |
|---|--:|--:|--:|--:|--:|--:|--:|
| Product: baseline A translators (+ Step 4 loop) | 51 | 106 | 65,910 | 3,935 | 40,886 | 110,837 (34.8%) | $0.031 (10.0%) |
| Evaluation: judges (A, B, test) + Version B translators | 78 | 160 | 113,907 | 30,241 | 63,532 | 207,840 (65.2%) | $0.278 (90.0%) |

†Only for the A/B loop runs (Step 4/7 cost not computed). **Measured, not assumed:** by total tokens 35/65, by output tokens 39/61, by cache reads 12/88; the 10/90 cost split mainly reflects Sonnet judge pricing and is not evidence for the principle. Not recorded: Step 4 same-session translation, Step 7 orchestrator, failed calls, the main coding conversation. B vs A per completed loop: +51% output tokens, +27% call time, +10% cost est. (total recorded cost difference +$0.006, incl. one partial blocked loop).

## 5. Limitations
Only 4 source texts (reused across noise levels, so observations are dependent); 1 run per condition; 10 human labels (the required sample size; single annotator, made without judge scores or metrics; AI was consulted for comparison and the student chose the final labels, so not fully independent of AI); incomplete coverage (A 16/20, B 15/20) and provider-blocked conditions, all at 40% noise (selection bias); structural validity is a heuristic; limited statistical power and coarse p-values.

## 6. Future work
More source texts and ≥ 3 repetitions per condition; independent, multi-rater human labeling without AI consultation; a stricter judge (second model, calibration against humans) and a named-entity/negation check beside cosine; test B-style prompts at heavier noise once provider refusals are handled; track costs from billing data.
