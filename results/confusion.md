# Confusion matrices vs. submitted human labels (Version A, n = 10)

Positive class = *meaning preserved*. Human labels: yes = positive. Predictions: judge `meaning_preserved`; cosine >= 0.85. Human label counts: 2 yes, 8 no. Descriptive only; no significance claimed.

| Method | TP | FP | TN | FN | Accuracy | Precision | Recall |
|---|--:|--:|--:|--:|--:|--:|--:|
| LLM judge (meaning_preserved) | 2 | 0 | 8 | 0 | 1.000 | 1.000 | 1.000 |
| Cosine similarity >= 0.85 | 1 | 2 | 6 | 1 | 0.700 | 0.333 | 0.500 |

Undefined metrics (0/0) are reported as undefined, never as 0 or 1.

## Per-sample comparison (anonymous order = human.csv order)

| # | id | human | judge | cosine | cosine>=0.85 |
|--:|---|---|---|--:|---|
| 1 | t2-char20 | no | no | 0.909 | yes |
| 2 | t3-none00 | yes | yes | 0.906 | yes |
| 3 | t4-none00 | no | no | 0.535 | no |
| 4 | t4-char40 | no | no | 0.822 | no |
| 5 | t1-char40 | no | no | 0.713 | no |
| 6 | t4-word40 | no | no | 0.008 | no |
| 7 | t4-char20 | no | no | 0.923 | yes |
| 8 | t3-char20 | yes | yes | 0.772 | no |
| 9 | t3-char40 | no | no | 0.811 | no |
| 10 | t1-word20 | no | no | 0.690 | no |
