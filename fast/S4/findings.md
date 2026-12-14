# Step 4 findings: the C++ engine gives the same results as the Python (14 Dec 2026)

**Status: final. The blind recompute matches every number** (`recompute_s4_blind.md`: a fresh session that never
opened `analyse_s4.py`, its outputs or V2-23's analysis; every mean and interval identical). Plan: `questions.md`
(CPP4-frozen, the creator's "ok go ahead start step 4"). Numbers: `output/analysis.md` (the frozen `analyse_s4.py`,
committed before data). Runs: V2-23 repeated with the C++ engine on the creator's PC (Windows), seeds 1-16, 48 jobs,
0 failures, 352 test files; the Python side is V2-23's own output (Oracle 350, Google 150, the Uzbekistan PC 300 lives
per file set).

## Answer: yes. Inside the margin on the primary; 9 of 10 secondaries inside.

**Primary (ONE's energy at winter onset, C++ − Python, paired by seed, 16 seeds):**
| condition | mean [95% CI] | seeds +/− | inside ±5 |
|---|---|---|---|
| W | −1.05 [−2.30, +0.14] | 5 / 11 | yes |
| SHORT | +1.32 [−1.61, +4.40] | 7 / 9 | yes |
**SAME RESULTS.** Expected before data: 75%.

## Secondaries (margins ±5 energy, ±0.10 survival)
- Onset energy: MULTI W −0.32 [−1.96, +1.25], SLOW W +0.15 [−1.60, +2.03], MULTI SHORT +0.28 [−2.84, +3.22] inside;
  **SLOW SHORT −2.47 [−5.04, +0.07] outside by 0.04** at its lower end.
- Survival past the last winter: all six inside (largest: SLOW W −0.03 [−0.06, −0.00]).
- 9 of 10 inside (expected before data: all 10 inside, 55%; "one outside by chance is plausible", stated before data).
- **V2-23's verdict on both engines is the same: a faster sense of tomorrow not shown.** SHORT MULTI − SLOW: Python
  −2.41 [−5.51, +0.57], C++ +0.34 [−3.16, +3.41]; MULTI − ONE: Python −2.28 [−4.65, −0.08], C++ −3.32 [−6.30, +0.01].
  A nuance: MULTI's being *worse* than ONE is just significant in Python and just not in C++.
- **Yardstick:** two Python runs of the same design on different machines (V2-17's ANTIC2R against V2-23's ONE, W onset)
  differ by −0.36 [−1.58, +0.73]; C++ against Python, −1.05 [−2.30, +0.14]. So the engine sits within ordinary
  machine-to-machine spread, slightly wider on one cell.

## What it means
- The C++ engine (Mind Lab `fast/`) may be used for new studies, recorded as its own machine ("engine c++"), as
  Windows and Linux already are. It is about 12 times faster than the Python on the same machine.
- Studies that compare arms run each arm on the same engine (never one arm in C++ and another in Python).
- The one borderline cell (SLOW SHORT) is a reminder that a single seed set's short-warning onset energy carries
  about ±2.5 of engine/machine spread; effects below about 5 energy units should not be read from a cross-engine
  comparison.
