# V2-17: Hunger that remembers, fixed (FROZEN PLAN)

**Frozen** 12 Dec 2026 (tag V217-frozen). **Sign-off: the creator, 12 Dec 2026 (received before 06:10 EST, the clock read
when the round-table record was written): "do the fixed version first send it to council", then "after all of this
push it to cloud"**, i.e. run it after the council. The council's changes are adopted below
(`roundtable_v217_2026-12-12.md`). The draft (`questions_draft.md`) is the history; this file binds. Code, checks and
the frozen analysis come after this tag and before any data.

## Question
With V2-16's three build faults fixed, does the memory learn that the warning foretells hunger, and does Bob then **fill
up before a warned winter**, as **anticipation**, **beyond plain learning**? And does it matter whether the anticipated
hunger only steers (is felt) or also hurts (counts in the drive)?

## World, lands, seeds, comparison arms
V2-15's exactly (W with L = 165, U, probes AO and WO, test lands, home battery). FROZEN and FREE (V2-15) and ANTIC
(V2-16) are reused, no new runs.

## The memory (V2-16's, with the three fixes)
- x = (1, s, f, c, a, e, s~, f~, c~, a~, e~): the body levels now (s hunger deficit, f fatigue, c curiosity, a season
  sense, e = max(0, E - 150) / 50 fullness) and a **slow trace** of each (x~ += (x - x~) / 100 each step; set to the
  present values at birth). 11 weights, starting at 0.
- TD(0) on the hunger deficit: delta = s_t + 0.995 V(x_t+1) - V(x_t); w += 0.01 delta x_t.
- **Death is the worst hunger:** at death the target is s_t + 0.995 x Vmax, Vmax = 1 / (1 - 0.995) = 200. A life that
  reaches its end is cut without a target (as V2-16).
- Baseline Vbar: running mean of V, time constant 5,000 steps.
- **Felt hunger on a natural scale:** h = clip((V - Vbar) / (Vmax - Vbar), 0, 1); s_eff = max(s, h).
- The memory learns during adult learning and is frozen (with the brain) at test.

## Arms (16 seeds; 1M adult steps, V2-15's FREE learner: discount 0.97, 64-step segments, bump lessons)
| arm | world | the felt hunger |
|---|---|---|
| **ANTIC2** | W | steers: the brain reads s_eff; the drive and reward unchanged (real s) |
| **ANTIC2-U** | U | as ANTIC2 |
| **ANTIC2R** | W | steers and hurts: the drive is s_eff^2 + f^2 (Gemini; a built-in coupling, labelled) |
| **ANTIC2R-U** | U | as ANTIC2R |
Snapshots at 250k / 500k / 750k tested on W.

## The gate (before any main run; seeds 1-4; pilot lands 999101-999150, never test lands)
The memory alone learns for 200k steps while FROZEN BEST lives (read only: the brain reads s, not s_eff), once in W and
once in U. Then, with the memory frozen, 50 held-out pilot lives per seed in each world:
- **G1 prediction:** in W, mean h in the last 50 autumn steps minus mean h in the first 50 autumn steps above 0, on all 4
  seeds; and W's last-50-autumn h above U's last-50-autumn h, on all 4 seeds.
- **G2 behaviour:** FROZEN BEST in world AO (autumns, no winters), with s_eff = max(s, 0.6) at all times vs s_eff = s:
  meals at or above the setpoint per 1,000 steps higher when clamped, on all 4 seeds.
- **G3 specificity:** in W, mean h in calm steps (a = 0, not in winter, no winter starting within the next 300 steps)
  below the last-50-autumn h, on all 4 seeds.
**All three pass -> the main runs start. Otherwise the study stops and returns to the creator** (and the remaining cloud
time goes to the body test, after its own council and sign-off).

## Measures (as V2-16; per seed mean over 50 test lives; 95% bootstrap over 16 seeds, 10,000 resamples)
For **ANTIC2 (the planned primary)**: P1 energy at winter onset vs FROZEN, lower end above +10; P2 season signature vs
ANTIC2-U, above 0; P3 alive past the last winter vs FROZEN, above 0; P4 energy at winter onset vs FREE, above 0; YES = all
four. **ANTIC2R**: the same four, reported the same way (the council's arm; its YES is read separately).
Secondaries: probes AO vs WO (anticipation by probes: AO gain above 0 and above WO's); the memory's weights (on a and on
a~) and h in late autumn vs calm, W vs U; ANTIC2 - ANTIC and ANTIC2R - ANTIC2 on P1 and P3; deaths outside winters (does
the death fix make Bob over-cautious?); the no-loss gate vs FROZEN and vs FREE; the curve rule.

## Predictions (before data)
Gate passes: about 50% (G1 60%, G2 90%, G3 75%). If it runs: ANTIC2 YES about 15%; ANTIC2R YES about 30%; ANTIC2R fills
up more than ANTIC2 about 55%.

## Limits recorded now
TD(0) (Gemini preferred TD(lambda)); the 100-step trace and gs 0.995 are chosen, not anchored; ANTIC2R's coupling
("anticipated need hurts") is built in, though what it anticipates is learned; trace(a) can encode the season's phase
(DeepSeek), the U twin controls for it.

## Machines
Gate on the Oracle VM. Main: ANTIC2 and ANTIC2R on Oracle (16 at once), the U arms on Google (8 at once). Never GitHub.
Download before ~15 Dec.
