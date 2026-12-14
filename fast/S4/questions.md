# Step 4: does the C++ engine give the same results as the Python? (FROZEN plan)

**Frozen 14 December 2026, the creator's "ok go ahead start step 4"** (the C++ move, `fast/README.md`). Tag
`CPP4-frozen` (Mind Lab). An engineering check, not a brain study: no council round (named). Changes after this go
into `amendment.md`, never here.

## Why
Steps 1-3 showed the C++ engine repeats the Python exactly over short runs (20k training steps; every test row). Over
long runs the two part by rounding chaos (`diag_divergence_ONE_pc.log`: identical for 80 lives, then a random choice
tips), as Windows and Linux already do in Python. So a long run in C++ is a new draw, and the only fair test is
statistical: does a whole study come out the same?

## Design
Repeat V2-23 (`brain_v2/V223/questions.md`, V223-frozen) with the C++ engine: the same arms (ONE, MULTI, SLOW), BEST
seeds 1-16, 1M training steps, the same tests (W, SHORT, SHORT-AO, SHORT-WO; 50 lives each) and clamps, the same lands
and random streams (`fast/ctrain.py`, `fast/ctest.py`). Outputs in `fast/S4/output/` (snapshots there too). The Python
side is V2-23's own raw output (`brain_v2/V223/output/test/`, when V2-23 has finished), never its analysis.
Machines: the PC (Idle, 2 at once while the creator is around), later Oracle, Google and the Uzbekistan PC when
V2-23 has finished; each record names its machine.

## Measures (per seed: the mean over its 50 lives, as V2-23)
Onset energy (pooled over winters reached alive) and survival past the last winter, for each arm in W and SHORT.

## Primary (equivalence)
**ONE's onset energy in W and in SHORT: C++ − Python, paired by seed, 95% bootstrap interval over the 16 seeds (10,000,
seed 0), entirely inside ±5 energy units.** Both must hold for "the engine gives the same results".
(±5: about 1.2-2 standard deviations of a seed's mean across seeds, V2-17 W 2.3, V2-20 SHORT 4.2; below every effect
these studies call real, +10 to +28.)

## Secondaries
- The same for MULTI and SLOW (onset energy, W and SHORT, ±5) and survival past the last winter (all arms, W and
  SHORT, ±0.10).
- V2-23's own contrasts computed on both engines (SHORT onset, MULTI − SLOW and MULTI − ONE; anticipation for MULTI):
  the same verdict? (descriptive)
- Yardstick (descriptive): Python against Python on another machine, V2-17's ANTIC2R (V2-17's W tests) against
  V2-23's ONE in W, the same design retrained: how far two Python runs already differ.
- Speed: training and test time per job on each machine.

## Expected (the assistant, before data)
Equivalence holds for ONE in both conditions: 75%. All secondaries inside their margins: 55% (24 intervals; one
outside by chance is plausible).

## If it fails
The engine is not used for new studies until the cause is found (a logic difference shows as a shifted mean; the
step-by-step checks would then be extended to the failing condition).

## Method
Checks before data (`check_bobcore`, `check_life`, `check_tests`: all pass on the PC; the other machines' logs
before they run any job); the analysis (`analyse_s4.py`) committed before data; a blind recompute by a fresh session
from the raw files.
