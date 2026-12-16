# Version A – incomplete conditions

16 of 20 conditions completed. Four loops could not start: the Haiku API refused the **first** call (EN→FR) with "API Error: Haiku 5.5 can't help with this … Details: `[bio]`" (provider content safeguard, flagged as a false positive on garbled medical text):

| Condition | Noise | Outcome |
|-----------|-------|---------|
| t1-word40 | word 40% | refused at hop 1 (attempted twice) |
| t2-char40 | char 40% | refused at hop 1 (attempted twice) |
| t2-word40 | word 40% | refused at hop 1 (attempted twice) |
| t3-word40 | word 40% | refused at hop 1 (attempted twice) |

No call for these loops succeeded, so no tokens or costs were recorded for them. The refusals were deterministic across the retry. Prompts and inputs were not altered. Raw run output: `results/evidence/step08b-experiment-run-first-attempt.txt` and `step08b-resume-run.txt`. **Decision (user): keep the result at 16/20.** The four conditions remain excluded; Versions A and B and all analyses use only the completed conditions, and the missing 40%-noise conditions are reported as a limitation.
