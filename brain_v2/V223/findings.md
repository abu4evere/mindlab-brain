# V2-23 findings: a faster sense of tomorrow? (14 Dec 2026)

**Status: final. The blind recompute matches every number** (`recompute_v223_blind.md`: a fresh session that never
opened `analyse_v223.py` or its outputs; every mean and interval identical to the third decimal; population 22
condition-arm sets × 16 seeds × 50 lives, no duplicate lands). Plan: `questions.md` (V223-frozen, the creator's "go
ahead with V2-23"); round-table `roundtable_v223_2026-12-13.md`; notes `amendment.md` (A1). Numbers: `output/analysis.md`
(the frozen `analyse_v223.py`, committed before data). Checks 6/6 on the PC, Oracle, Google and the Uzbekistan PC.
Runs: Oracle seeds 1-7, Google 8-10, the Uzbekistan PC 11-16 (normal priority); 48 jobs, 0 failures; 352 test files
(17,600 test lives), 48 brains, 144 snapshots (saved by V2-17's code into V2-17's folder on each machine; kept here
under `output/snapshots`).

## The question
V2-20: Bob's felt hunger memory (V2-17 ANTIC2R, one slow trace of each body level at time constant 100) prepares him
for warned winters, but not when the warning is half as long (100 steps). Would traces at several speeds (MULTI: 25,
100, 400) let him notice a short warning in time? SLOW (100, 400, 1600) is the control (more traces, none faster);
ONE is V2-17's memory retrained in the same pipeline.

## Answer: no. A faster sense of tomorrow was not shown; the bank of speeds made things slightly worse.

**Primary (SHORT, energy at winter onset; both must pass):**
| contrast (16 seeds, paired) | mean [95% CI] | seeds +/− |
|---|---|---|
| MULTI − SLOW | −2.41 [−5.51, +0.57] | 6 / 10 |
| MULTI − ONE | −2.28 [−4.65, −0.08] | 5 / 11 |
Neither lower end is above 0. NOT SHOWN. Expected before data: 35%.

Arm means, SHORT onset energy: ONE 162.7, MULTI 160.4, SLOW 162.8.

## Secondaries
- **Anticipation (SHORT probes, vs ONE):** MULTI AO gain −2.04 [−4.73, +0.53], WO gain −0.43 [−2.20, +1.30], AO − WO
  −1.61 [−4.88, +1.51]: no anticipation. SLOW: AO − WO +0.58 [−2.67, +3.66]: none.
- **W (the 200-step warning):** MULTI − ONE onset −1.37 [−2.62, −0.02] (the no-loss limit −10 holds) but **survival
  past the last winter MULTI − ONE −0.12 [−0.17, −0.06]** (ONE 0.453, MULTI 0.334, SLOW 0.364). In SHORT −0.03
  [−0.05, −0.01].
- **Clamps (full − clamped, SHORT onset):** without the 25 trace +4.87 [+3.63, +6.10]; without 100 +8.00 [+6.45, +9.50];
  without 400 +2.95 [+1.88, +4.00]; the swap (25 reads the 100) +1.74 [+0.78, +2.70]; SLOW without 1600 +1.40
  [+0.39, +2.35]. Every trace speed is used; the fast one carries real weight.
- **Felt hunger, late warning:** SHORT ONE 0.099, MULTI 0.050, SLOW 0.048; W ONE 0.217, MULTI 0.129, SLOW 0.142.
  Calm-time energy no different (no chronic overeating).
- **Memory weights by speed** (mean |w| per trace block): MULTI 25: 43, 100: 134, 400: 89; SLOW 100: 154, 400: 96,
  1600: 25.
- **Pipeline check:** ONE (retrained here) against V2-17's saved ANTIC2R: W onset +0.36 [−0.73, +1.58]; SHORT −1.23
  [−3.14, +0.30]. V2-17 reproduces in a fresh retraining on other machines.

## What it means (the assistant's reading; descriptive beyond the frozen readings)
- **Not speed, signal.** The fast trace is used (removing it costs about 5 energy), but with three traces the
  learned prediction of hunger is weaker: felt hunger in the last part of the warning is about half ONE's, in both
  warning lengths. The memory spread its weight over three collinear inputs, each scaled by 1/sqrt(3), and the felt
  signal came out smaller. So Bob felt the coming winter less, not sooner, and survived less often (W −0.12).
- The short-warning limit (V2-20) is therefore not fixed by faster inputs to the same predictor. The next candidate
  (`docs/research/multi_timescale_memory_2026-12-13.md`) is several **discounts** (predictions at several horizons,
  Masset et al. 2025; Fedus et al. 2019) rather than several input speeds, or a mixed-warning training arm (round 1).
- For paper 1: this is a clean negative result on a natural fix, and it shows the mechanism's sensitivity: the
  strength of the felt prediction, not just its timing, is what drives preparation.

## Engine note
Step 4 (`D:/mindlab/fast/S4`) repeated this study with the C++ engine: the same verdict (MULTI − SLOW +0.34
[−3.16, +3.41], MULTI − ONE −3.32 [−6.30, +0.01]), ONE's onset energy within ±1.3 of this Python run.
