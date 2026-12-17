# A/B test: Version B vs Version A (paired one-sided permutation test)

H0: Version B is not better than Version A. H1: Version B is better (mean of B - A > 0). Alpha = 0.05. 10,000 random sign flips, seed 0.
p = (1 + #flips with mean >= observed) / (1 + 10,000); `p (plain)` = #/10,000. Effect size = mean difference / sample SD of differences.

## Completion (reported separately from quality)

| | Version A | Version B |
|---|--:|--:|
| Technically completed (of 20) | 16 | 15 |
| Structurally valid translations | 11 | 15 |

Matched pairs with scores in both versions: **15**. Excluded: 5.

| Excluded pair | Reason |
|---|---|
| t1-char40 | missing in B; A: completed_genuine, B: provider_blocked |
| t1-word40 | missing in A and B; A: provider_blocked, B: provider_blocked_after_partial |
| t2-char40 | missing in A and B; A: provider_blocked, B: provider_blocked |
| t2-word40 | missing in A and B; A: provider_blocked, B: provider_blocked |
| t3-word40 | missing in A and B; A: provider_blocked, B: provider_blocked |

## Coverage comparison (completion reported separately from quality)

| | Version A | Version B |
|---|--:|--:|
| Planned loops | 20 | 20 |
| Technically completed | 16 | 15 |
| Structurally valid translations | 11 | 15 |
| Non-translation responses (incl. wrong-language hop) | 4 | 0 |
| Mixed-language deviations | 1 | 0 |
| Provider-blocked conditions | 4 | 5 |
| Completion % | 80% | 75% |
| Tokens in/out (+cache write/read) | 132 / 40,984 (+81,323 / 12,976) | 120 / 58,157 (+80,507 / 11,018) |
| CLI cost estimate (USD, not billing) | 0.1512 | 0.1561 |
| Summed call time (s) | 383 | 457 |

Version B totals above cover completed loops only. Additional recorded usage in blocked loops t1-word40: 1 successful call(s), 4 in / 1,650 out (+2,675 cache write), $0.0014 estimate. Failed calls have no usage record.

## Primary: all technically completed matched pairs (end-to-end, incl. non-translation outputs)

| Metric | Pairs | Mean A | Mean B | Mean diff (B-A) | p (one-sided) | p (plain) | Effect size | p < 0.05 |
|---|--:|--:|--:|--:|--:|--:|--:|---|
| judge_score | 15 | 2.3333 | 2.4667 | 0.1333 | 0.4332 | 0.4331 | 0.102 | no |
| cosine_sim | 15 | 0.7508 | 0.7913 | 0.0406 | 0.2192 | 0.2191 | 0.228 | no |

## Sensitivity: pairs structurally valid in both versions (automated heuristic)

| Metric | Pairs | Mean A | Mean B | Mean diff (B-A) | p (one-sided) | p (plain) | Effect size | p < 0.05 |
|---|--:|--:|--:|--:|--:|--:|--:|---|
| judge_score | 10 | 2.7000 | 2.4000 | -0.3000 | 1.0000 | 1.0000 | -0.621 | no |
| cosine_sim | 10 | 0.7999 | 0.7641 | -0.0358 | 0.9233 | 0.9233 | -0.518 | no |

**Conclusion (primary, 15 matched pairs):** Version B showed no statistically demonstrated improvement on judge_score (p = 0.4332) and no statistically demonstrated improvement on cosine_sim (p = 0.2192) at alpha = 0.05; a non-significant result means improvement was not statistically demonstrated, not that B is worse.

Notes: descriptive small-sample analysis; with few pairs the number of distinct sign patterns (2^n) is limited, so p-values are coarse. Missing measurements are excluded, never imputed. Structural validity is an automated heuristic.
