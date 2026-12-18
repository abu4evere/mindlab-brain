# V2-30e findings: mixed food (a slow poison and a fast bad food together)

**Answer: NO at both delays, on appetite.** In a world with a slow poison and a fast bad food, the combined Bob (WARY:
HAZ's memory, blame on the map, fading caution with new food) **survives far better than every other Bob** (0.72 / 0.68
vs HAZ 0.49 / 0.34, MEAN 0.43 / 0.32) and eats much less of both harmful foods, but he eats 38-39% less food in all than
HAZ (per-life rates; 28-30% pooled), beyond the plan's 20% line (guard 4), and 25% less harmless food per life (guard 5;
-7% pooled, a pass in that reading). The primary and guards 1-3 pass easily.

Plan: `questions.md` (tag `V230e-frozen`); `amendment.md` (A1 build notes). Checks 6/6 on the PC, Google and Azure.
Runs: 128 jobs, 17-18 Dec 2026, none failed. Numbers: the frozen `analyse_v230e.py` -> `findings_numbers.md`.
**Blind recompute** (`recompute_v230e_blind.md`): the same verdicts and numbers; NO in both readings (per-life and
pooled), since guard 4 fails either way.

## Primary and guards (one-sided 95% bounds, paired by seed; per-life rates as frozen)
| | delay 14 | delay 42 |
|---|---|---|
| **survival, WARY - MEAN (primary)** | **+0.289 [+0.231, +0.353], 16/16, p 0.00002: pass** | **+0.366 [+0.307, +0.421], 16/16, p 0.00002: pass** |
| 1 survival, WARY - HAZ | +0.229 (lo +0.188): pass | +0.341 (lo +0.299): pass |
| 2 poison, WARY - HAZ | -11.11 (-70%): pass | -10.32 (-70%): pass |
| 3 fast bad food, WARY - HAZ | -9.33 (-50%): pass | -9.22 (-54%): pass |
| 4 all meals, WARY - HAZ (lo > -20%) | -33.7 (-38%): **fail** | -33.1 (-39%): **fail** |
| 5 harmless food, WARY - HAZ (lo > -20%) | -13.2 (-25%): **fail** | -13.6 (-25%): **fail** |

## What else the data show (secondaries)
- **The mixed world is hard.** HAZ survives 0.49 / 0.34 (0.92 in the one-poison world); the fast bad food is its biggest
  killer. **HAZ only partly learns even the fast harm:** its bad-food rate falls about 70% after the first harm in a
  life but stays high, and it takes the bad food when offered (0.25 / 0.29) more often than the poison. Without blame,
  Bob's brain does not use what HAZ knows, even when the harm comes at once (V2-29b's finding, now for fast harm too).
- **Blame lands on the right food.** WARY's blame falls on the true cause 98.5% of the time (by weight), SURE's 99%;
  MEAN without caution puts 10-13% of poison blame on harmless food. The two harmful foods are rarely confused (0.3-2.9%).
- **Blame without caution hurts here:** MEAN survives worse than HAZ at delay 14 (-0.060); 95% of its deaths come before
  step 300.
- **How WARY survives:** it bites new foods about twice as late, and about a third of its lives never bite each harmful
  food; after a first harm, it learns like the other blame arms. Against MEAN, poison deaths -160 / -238. The fast bad
  food is now WARY's main killer (159 / 161 of 225 / 253 deaths, early).
- **Pi adapted to the world:** about 0.39-0.41 at the end (0.23-0.24 in the one-poison world), peaking near 0.46.
- **One caution rule, the same wait:** WARY waits about the same long time before trusting poison, bad and safe food
  (gaps of 150-210 steps); it does not tell fast from slow harm. The planned "time to trust" (median gap) was
  uninformative: Bob usually eats a neighbouring cell of the same patch on the next step.
- SURE (diagnostic) comes close to WARY on survival (0.66 / 0.61).

## Reading (after the data, labelled as such; not tested)
The appetite guard compared WARY with a Bob that dies in half or more of his lives and eats harmful food freely. Pooled,
about 81% of WARY's lower eating is harmful food, his ordinary food is up 5%, and the real cost is the safe new food
(-46%; taken when offered 0.16 vs 0.35). So "eats less" here is mostly "eats less poison"; the guard counted harmful food
as appetite. The rule was written before the data and the verdict stays NO. What a better rule would check is the
harmless foods alone, pooled, and that would have passed (-7%). The true weak spot is the safe new food: with two of
four new foods harmful, Bob treats every new food as likely harmful and rarely learns that the safe one is safe. Next
ideas (the creator decides): caution that learns per colour faster once a food proves safe; or telling fast from slow
harm (trusting sooner a food whose fast harm did not come).
