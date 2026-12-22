# Diagnosis (read-only, post-hoc): why v1.2's cuts never separated "lamp on" from "lamp off"

After the frozen check (`findings_check.md`). Nothing about Bob changed and no verdict changes. `diagnose_splits.py`
reran V12-REAL for 8 of the check's 32 seeds (400..407) with a recorder; all 8 reruns equal the frozen runs (steps,
progress sum, meals per life). `diagnose_splits_analyse.py` computed the numbers below, on the food switch's presses
after step 1000 in 36 lives. For the accuracies, each rule is fitted on the first half of a life's presses and scored
on the second half.

| how well the code tells lamp on from lamp off | accuracy |
|---|---|
| always guessing the more common state | 70.1% |
| the whole code (linear read-out) | **87.9%** |
| the best single dimension, best threshold | 69.7% |
| that dimension cut at its median, as v1.2 cuts | 64.1% |

## What it shows
1. **The lamp is not on any one dimension (main cause).** The whole 24-number code holds it; the best single number is
   no better than guessing. v1.2 can only cut on one number at a time.
2. **Too few useful presses per choice.** A situation's 40-visit buffer holds on average 3.6 presses of the food switch
   with its lamp on. In those buffers the most lamp-like dimension has a median of 10 of the 24 dimensions scoring above
   it, close to the middle, and comes first 7.5% of the time (chance: 4.2%).
3. **The median does not help.** The lamp is on in 31% of the presses, so a cut in the middle cannot sit on its edge.

975 cuts were chosen and 45 confirmed (4.6%), spread over 18 dimensions. The kept cuts separated the lamp states by 0.15
on average (0 = not at all, 1 = fully; 116 cut-lives).

## Limits
- 8 seeds, descriptive, no intervals. The buffers in point 2 are consecutive 40-visit blocks rebuilt from the log, not
  exactly the chooser's own (it also waits after a failed cut).
- A first version of the script picked the best dimension on the same half it was scored on and gave 83.8%; that is
  selection, and was corrected before this was written. It also pooled lives, although lamps are dealt anew every life.

## If there is a v1.3 (a suggestion, not a plan)
Cut along a direction made of all 24 numbers, fitted to the action errors, instead of one number at its median; and
collect more visits per button before choosing. A richer cut finds false patterns more easily, so the SHAM limit on
splits must be calibrated again before freezing.
