# V2-35: Paper 1's winter studies on the clean Bob

**FROZEN 19 Dec 2026 (tag V235-frozen), the creator's sign-off: "yes do it".** Draft history: v1, v2 kept as
`questions_draft_v1.md`, `questions_draft_v2.md`; council rounds 1 and 2 in `roundtable_v235_2026-12-19.md`.

**Draft v3, 19 Dec 2026, after council round 2** (all three: U was not a true sham; fixed in items 3 and 5; FELT -
PREDICT made a co-primary; v2 kept as `questions_draft_v2.md`). **Draft v2, 19 Dec 2026.** v1 kept as `questions_draft_v1.md`; council round 1 in `roundtable_v235_2026-12-19.md`.
v1's autumn cue (slower regrowth) was found invisible before winter (regrowth timers are set when food is eaten; food
eaten in a 200-step autumn returns at winter's start even at normal speed). The creator chose the replacement: **darker
days** ("we will go with your recommendation"). Not frozen; for council round 2 and the creator's sign-off. Paper 1 is
to be written from these runs only, by about 19 Jan 2027.

## The question
Can a small learning agent prepare for a winter it is never told about, when the only sign is in the world (the light
fading)? Is a longer horizon enough, does it help to know a forecast of its own hunger, or must the forecast be felt?

## What changes from the old studies (and only this)
1. **The agent is the clean Bob** (V2-34's CLEAN kept copies, 16 seeds): the 1D eye, a memory of only what he sensed,
   no wall gifts, no walking reflexes, no parent, replay on rest.
2. **No season sense anywhere:** the brain's levels are hunger, tiredness, curiosity (the season level and its filter
   removed); the forecast has no season input.
3. **Autumn is darker days, in the world:** over the 200 steps before each winter the light fades, so the eye's reach
   (fog) shrinks linearly from 5 cells to 3; it stays at 3 through the winter and returns to 5 when the winter ends.
   **Winters are equally dark in every world** (fog 3 in W, U and every probe), so the winters themselves never differ.
   Food, regrowth and everything else are unchanged until winter. The values 5 and 3 are fixed here, before any pilot.
   Bob can notice the change only through his eye (lines stop seeing things further than the light reaches).
4. **The forecast** (V2-17's linear TD predictor of his own future hunger, discount 0.995) takes, each with a short and a
   long trace (time constants 30 and 100): the body levels (hunger, tiredness, curiosity, stored energy above the
   setpoint) and **a summary of what his eye reports now**: the share of receptors that hit something and their mean
   brightness (1/distance, 0 for a receptor that hits nothing, averaged over all receptors). Nothing about food or
   winter is singled out; the same inputs feed every forecast arm.
5. **The sham world U:** the same winters, as dark as W's (the light drops to fog 3 when each winter starts and returns
   when it ends), and two fades (5 -> 3 over 200 steps, then straight back to 5) whose starts are drawn **independently
   of the winters**, uniformly over the life, overlaps allowed: darkness carries no information about when winter comes,
   and U's total dark time matches W's (two winters plus two 200-step fades in each).
6. **Gates before any training (each frozen; if one fails the study stops and is redrafted, the world is never made
   easier):**
   - **Detectability:** on FROZEN's lives in W (pilot lands), a linear classifier on the forecast's inputs separates the
     last 100 autumn steps from summer steps with AUROC >= 0.70 (cross-validated by land), reported beside a body-only
     classifier and the same classifier on a world with no darkening.
   - **Winter length L** by V2-15's rule with an **eye-matched informed script** (the same 1D eye and its own map,
     no reflexes, told when autumn starts: walks to the nearest remembered food when E < 150, and in autumn whenever
     E < 175): the smallest L in {150, 165, 180, 195, 210} at which it survives both winters in >= 0.90 of lives while
     the hungry-only script (E < 150 only, same eye) and FROZEN survive in <= 0.50.
   - **Overeating is possible:** the informed script's energy at winter onset exceeds the hungry-only script's by
     >= 15 on average (the body lets an agent store above the setpoint).

## Arms (16 seeds; 1M adult steps from CLEAN's kept copies, in W, each with a twin in U)
- **FROZEN:** CLEAN, no adult learning.
- **FREE:** adult learning, discount 0.97.
- **LONG:** adult learning, discount 0.995 (in the learner and the planner).
- **PREDICT:** adult learning; the forecast (the same inputs and learning) is given to the brain as a fourth level, an
  ordinary piece of information, **not** felt as hunger and not in the drive; its filter starts as a copy of the
  hunger filter, so it has as easy a route into behaviour as FELT's.
- **FELT:** adult learning; the forecast's hunger is felt: it replaces hunger in the brain's levels and in the drive
  (V2-17's ANTIC2R).
- Secondary: **FELT-BODY** (FELT whose forecast has only the body levels, no eye summary), in W and U.

## Tests (50 lives per brain per world, lands never used in training; learning off)
W and U; probes on W's lands: DO (dark spells, no winters) and WO (winters, no darkening); matched no-winter home
survival for every arm; checkpoints at 250k, 500k, 750k, 1M steps.

## Primary (two co-primaries, Holm)
Both on **energy at the first winter's onset** (the cleanest measure: no earlier winter, least selection), paired by
seed, 95% bootstrap interval over brains (10,000 resamples, generator 0), as season interactions:
1. **FELT - FREE**: (FELT - FREE in W) - (FELT - FREE in U); **preparation** if its lower bound is above 0 **and**
   FELT - FREE in W is above 0 (lower bound), so the effect comes from W, not from losses in U.
2. **FELT - PREDICT**: the same interaction and condition: does feeling the forecast matter beyond knowing it?
A life that dies before the first winter counts with its energy at death (pre-winter deaths reported beside).
Key secondaries, the same interaction: LONG - FREE (is a longer horizon enough?), PREDICT - FREE (does knowing help?);
onset energy at both winters; survival past the last winter; FELT - LONG; FELT-BODY - FELT (does the forecast read the
light?); W- and U-trained brains tested on the same held-out dark autumns.

## Other secondaries
The timing of preparation: forecast, hunger, energy and visibility across autumn (reserves built while still fed);
the mind reader on FELT (unplugging the felt forecast on autumn steps against a size-matched random change); the
probes; the forecast's weights; the transfer worlds of V2-20 (longer winters, three winters, scarcer food, a 100-step
fade).

## Standard agents (a separate frozen study, V2-35b)
A2C-GRU (16 seeds, 0.97 and 0.995) and PPO-LSTM (8) with exactly the clean Bob's inputs (his map channels, his own cell,
three levels), no reflexes; the library RecurrentPPO if it fits in time.

## Build and checks (after the freeze)
In `fast/life.cpp`'s adult loop (`run()`): the clean switches as in V2-34; no season level or season input; the fading
fog in the world; the eye summary and two-trace forecast; PREDICT's fourth level. Checks before data: with every new
switch off, the old V2-17 path bit for bit; the season clock replaced by noise changes nothing in Bob; the fog follows
5 -> 3 exactly; the forecast's inputs hold no world truth (V2-34's swap check); determinism.

## Expected before data (the creator fills in; Claude's guesses)
A gate fails: 30%. Given the gates pass: FELT prepares 40%, PREDICT 20%, LONG 10%; FELT > PREDICT 30%. Council round 2:
DeepSeek FELT 45-55%, FELT > PREDICT 25-35%; ChatGPT FELT raises onset energy in W 75%.

## Compute
5 arms x 2 worlds x 16 seeds x 1M steps + FELT-BODY + tests, on the three machines (Azure started and stopped by the
creator's sign-in): about 2 days.
