# V2-20: Does preparing for tomorrow hold up? (DRAFT; not frozen)

**Status: draft, 12 Dec 2026, 21:41 EST.** The creator: "did you run?" after V2-17, and earlier agreement to test whether
the result holds ("unless you say otherwise, I'll draft step 1 and send it to the council"). Next: the round-table, the
creator's yes, checks and the frozen analysis before any data. **Tests only** (no training), so it fits the last cloud
days (download before about 15 Dec).

## Why
V2-17 (final): with a slow memory of his own hunger that is felt and hurts (ANTIC2R), Bob fills up before a warned
winter, for the warning, and survives both winters in 0.44 of lives (untrained 0.05). Before building on it (toward
ACL), we should know whether this is a real ability or a fit to one world: does it **transfer, untrained, to winters it
has not met**?

## Question
Do V2-17's trained Bobs (ANTIC2R, and ANTIC2 beside it) still fill up before winter and survive it better than untrained
Bob and plain learners when the winters change: **longer**, **more often**, or **warned for half as long**?

## Conditions (world W's rules otherwise; new test lands; no training anywhere)
| condition | what changes | why |
|---|---|---|
| **LONG** | winters of 180 steps instead of 165 | harsher: the oracle that fills up survived both winters in 0.50 of pilot lives at 180 (V2-15's pilot), 0.92 at 165 |
| **THREE** | three winters per life (165 steps), at random times at least 400 steps apart | more often than trained |
| **SHORT** | the warning (autumn) lasts 100 steps instead of 200, rising 0 -> 1 over 100 | the memory learned a 200-step autumn through its slow trace; a shorter one tests whether it learned "warning" or "this exact autumn" |
| SHORT-AO / SHORT-WO | SHORT's probes: autumns with no winter; winters with no autumn | anticipation under the new warning |
Test lands: LONG 994001-050, THREE 993001-050, SHORT (and its probes) 992001-050.

## Arms (16 seeds, the saved V2-15/V2-17 brains; tests only)
FROZEN (BEST), RULE (FROZEN + "walk to food while warned"), FREE (V2-15), ANTIC2 and ANTIC2R (V2-17, memories frozen
as at their tests).

## Measures (per seed mean over 50 lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples)
For ANTIC2R in each of LONG, THREE, SHORT:
- **P1 fill-up:** energy at winter onset, ANTIC2R - FROZEN, lower end above 0.
- **P2 beyond plain learning:** energy at winter onset, ANTIC2R - FREE, lower end above 0.
- **P3 it matters:** share of lives alive at the end of the last winter, ANTIC2R - FROZEN, lower end above 0.
- **HOLDS = P1, P2 and P3 pass in all three conditions.** Reported per condition too.
- **SHORT probes:** autumn-end energy after a warning with no winter vs winter-onset energy with no warning
  (ANTIC2R - FROZEN in each; anticipation = AO gain above 0 and above WO's).
- Secondaries: the same for ANTIC2; ANTIC2R vs RULE (how close learning comes to the written rule); h in late warning
  vs calm per condition.

## Predictions (before data)
LONG holds: about 80% (the same warning, only a longer winter; survival will fall for everyone). THREE holds: about
75%. SHORT holds: about 45% (the slow trace may not rise enough in 100 steps). Overall HOLDS: about 35%.

## Not in this study (a question for the council)
**Preparing with no warning at all** (winters on a regular schedule, no season sense) would need an inner clock; Bob's
memory sees about 100 steps back through its traces, while winters come about 1,000 steps apart. As built it would very
likely fail, teaching little. Should a sense of time be its own later study (for example a slow body rhythm the brain
can learn to read, as animals have circannual rhythms), or should it be tried now?

## Compute
5 arms x 16 seeds x 5 test sets x 50 lives, tests only: about 3-4 hours on Oracle (16 at once) and Google (8 at once).

---------------------------------------------------------------------------------------------------------------------
## Proposed changes after round 1 (12 Dec 2026; `roundtable_v220_2026-12-12.md`); all four: "run with changes"
1. **SPARSE added** (all four asked for a food/energy transfer): food regrows half as slowly again all life (regrowth
   time x 1.5), winters as W (165). Test lands 991001-050.
2. **HOLDS = P1, P2, P3 pass in LONG, THREE and SPARSE.** SHORT (and its probes) is reported separately as a warning-
   length dose-response (Gemini, DeepSeek, Grok), with h and energy through the warning (GPT).
3. **Secondaries added:** calm-time energy vs FROZEN (no chronic overeating; Gemini); the share of the written rule's
   gain closed, (ANTIC2R - FREE) / (RULE - FREE) (Gemini); winters reached and survival per winter in THREE
   (survivorship; GPT, Gemini); survival vs plain learning (GPT).
4. **Labelled zero-shot transfer** of frozen brains, not robustness of the learner (all four).
5. **No warning at all** becomes its own later study with a slow body rhythm (all four).
