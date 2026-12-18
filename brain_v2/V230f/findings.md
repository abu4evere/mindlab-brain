# V2-30f findings: "trust sooner" (learned harm window)

Frozen plan `questions.md` (tag V230f-frozen, the creator's yes, 18 Dec 2026), amendment A1 (before data). Run on the
Azure VM `mindlab-azure` (ARM, 4 at once), 136/136 jobs, 0 failed; checks 6/6 there. Analysis `analyse_v230f.py`
(committed before data) -> `analysis.json`, `findings_numbers.md`. Blind recompute: `recompute_v230f_blind.md`
(matches on every number and verdict).

## Question
V2-30d's cautious Bob (WARY) survives as well as a normal eater and eats far less poison, but in the mixed-food world
(V2-30e) it eats much less safe food than a trusting Bob (HAZ). WARY waits a fixed 200 steps before it counts a new
food as tried. Does a Bob that **learns** how long harm takes (the window w) and trusts a food once that long has passed
since a bite (TRUST) eat more safe food, while keeping survival and poison avoidance?

## Answer: NO at both delays (16 seeds per arm, 50 test lives each)
- **The window learns perfectly.** w = 15 at delay 14 and 43 at delay 42 in every one of 16 seeds, in both worlds
  (true delay + 1). Nothing near the failure line (150).
- **Delay 14:** safe food per 1,000 steps, TRUSTX - WARYX = **+0.660 [+0.132, +1.210]**, 11+/5-, exact sign-flip
  p 0.019, Holm pass. Guards 1, 2, 3, 4 and 6 pass (survival 0.719 vs 0.719; poison and bad food no higher; hunger no
  worse). **Guard 5 fails: the gain is 0.119 of WARY's safe-food deficit against HAZ (needed 0.25).** -> NO.
- **Delay 42:** +0.135 [-0.579, +0.854], 8+/8-, p 0.362, Holm fail; guards 3 (one-poison survival lower bound
  -0.031 < -0.03, narrow), 4 and 5 (size 0.026) fail. -> NO.
- Means (survival / safe / poison / bad per 1,000): D 14 TRUSTX 0.719 / 7.06 / 0.99 / 1.20, WARYX 0.719 / 6.40 /
  1.01 / 1.29, HAZ-MIX 0.490 / 11.93 / 7.94 / 9.50. D 42 TRUSTX 0.724 / 6.88 / 0.95 / 1.12, WARYX 0.684 / 6.74 /
  1.02 / 1.26, HAZ-MIX 0.343 / 11.98 / 9.45 / 10.79.
- Reuse check: the 8 reruns equal the reused WARY brains number for number.

## What it means
The waiting time was not the bottleneck. Bob learns exactly how long harm takes and trusts sooner, and that is safe
(no extra poison, no worse survival), but it brings back only about a tenth (delay 14) or almost none (delay 42) of the
safe food the trusting Bob eats. Most of the gap comes from elsewhere: diagnostics show safe food taken when offered is
low even for foods never tried (n_c = 0: about 0.035 in the mixed world for both arms vs ~0.17 in the one-poison
world), so cautious Bob mostly declines new food in the first place; and no premature trust ever happened (prem_p 0).
The next question, if any, is the first bite of a new food, not the wait after it.

Population: 16 brains per arm per delay, 50 test lives each (800 lives per arm per delay).
