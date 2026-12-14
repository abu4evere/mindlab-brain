# V2-23: a faster sense of tomorrow (FROZEN plan)

**Frozen 13 Dec 2026 (evening), the creator's "go ahead with V2-23"**, after the round-table
(`roundtable_v223_2026-12-13.md`). Draft and history: `questions_draft.md`. Tag `V223-frozen`. Changes after this go
to `amendment.md`.

## The question
V2-20: Bob's winter preparation (V2-17's ANTIC2R: a slow memory of his own hunger, felt and hurting) holds in new worlds
but **not with a warning half as long** (SHORT: the season sense rises 0 -> 1 over 100 steps instead of 200). If the
memory reads the body at **several speeds**, does he prepare for the short warning too, untrained, and is it the fast
speed that does it? (The fast time constant 25 was chosen after seeing SHORT fail: a hypothesis-driven change.)

## The memory (V2-17's, unchanged except its inputs; `v223.py`)
x = (1, the body now: hunger, tiredness, curiosity, season sense, energy surplus; and exponential traces of each body
level at the arm's time constants). Traces start at the body's values at birth and move by (b − tr)/tau each step. In
MULTI and SLOW every trace enters multiplied by 1/sqrt(3) (fixed; no standardization). Learning: V2-17's TD(0) (discount
0.995, death = the worst hunger), felt hunger h above the running baseline, s_eff = max(s, h), and the drive uses s_eff
(ANTIC2R: felt and hurts).

## Arms (BEST seeds 1-16; 1M adult steps in world W, 200-step warning; V2-17's ANTIC2R training, all fresh here)
| arm | trace time constants | role |
|---|---|---|
| **ONE** | 100 | V2-17's memory, retrained in this pipeline |
| **MULTI** | 25, 100, 400 | the test |
| **SLOW** | 100, 400, 1600 | the same number of traces, nothing faster than 100 |

## Tests (no learning; V2-20's code `v220.life` and lands; 50 lives per brain and condition)
W (V2-15's test lands 996001-996050), SHORT, SHORT-AO (autumns, no winters), SHORT-WO (winters, no autumns) (lands
992001-992050). Frozen clamps on MULTI in SHORT and SHORT-AO: the 25, 100 or 400 trace's weights set to zero; and the 25
trace replaced by the 100 trace ("swap"). On SLOW: the 1600 trace's weights set to zero.

## Primary (gated on both)
SHORT, energy at winter onset (pooled over winters reached alive, per seed the mean over 50 lives): **MULTI − SLOW and
MULTI − ONE, paired by seed, bootstrap over 16 seeds (10,000, seed 0). "A faster sense of tomorrow" only if both lower
ends > 0.**

## Secondaries
- **Anticipation:** in SHORT, AO gain (autumn-end energy in SHORT-AO) − WO gain (onset energy in SHORT-WO), each vs ONE;
  for MULTI; specificity required before the word "anticipation" is used.
- **No loss in W:** MULTI − ONE onset energy in W, lower end above −10; survival past the last winter in W and SHORT.
- **Clamps:** in SHORT, MULTI full − MULTI without 25 (onset energy, late-warning felt hunger); without 100, 400; the
  swap; SLOW full − SLOW without 1600.
- **Pipeline check:** ONE vs V2-17's saved ANTIC2R in W and SHORT (V2-17 and V2-20 records).
- Felt hunger by phase; calm-time energy (no chronic overeating); the memory's weights by time constant (descriptive).

## Expected (the assistant, before data)
MULTI beats ONE in SHORT 50%; beats SLOW 45%; both (the primary) 35%; no loss in W 75%; anticipation in SHORT 35%.

## Method and limits
Checks before data; analysis committed before data; blind recompute; machines recorded (Oracle, Google, the
Uzbekistan PC). Limits: one bank of speeds, chosen after V2-20; zero-shot transfer only; the frozen baseline is not
re-centred in SHORT (Gemini; named); 16 seeds; raw TD prediction not logged (only felt hunger by phase).
