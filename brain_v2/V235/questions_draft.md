# V2-35: Paper 1's winter studies on the clean Bob, DRAFT v2

**Draft v2, 19 Dec 2026.** v1 kept as `questions_draft_v1.md`; council round 1 in `roundtable_v235_2026-12-19.md`.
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
   Food, regrowth and everything else are unchanged until winter. The values 5 and 3 are fixed here, before any pilot.
   Bob can notice the change only through his eye (lines stop seeing things further than the light reaches).
4. **The forecast** (V2-17's linear TD predictor of his own future hunger, discount 0.995) takes, each with a short and a
   long trace (time constants 30 and 100): the body levels (hunger, tiredness, curiosity, stored energy above the
   setpoint) and **a summary of what his eye reports now**: the share of receptors that hit something and their mean
   brightness (1/distance). Nothing about food or winter is singled out; the same inputs feed every forecast arm.
5. **The sham world U:** the same winters, and two dark spells (the same fade 5 -> 3 over 200 steps, then back to 5
   after 165 steps) scheduled independently of the winters (uniformly at random over the life, not overlapping a winter
   or each other): darkness carries no information about when winter comes.
6. **Gates before any training (each frozen; if one fails the study stops and is redrafted, the world is never made
   easier):**
   - **Detectability:** on FROZEN's lives in W (pilot lands), a linear classifier on the forecast's inputs separates the
     last 100 autumn steps from summer steps with AUROC >= 0.70 (cross-validated by land).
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
  ordinary piece of information, **not** felt as hunger and not in the drive.
- **FELT:** adult learning; the forecast's hunger is felt: it replaces hunger in the brain's levels and in the drive
  (V2-17's ANTIC2R).
- Secondary: **FELT-BODY** (FELT whose forecast has only the body levels, no eye summary), in W and U.

## Tests (50 lives per brain per world, lands never used in training; learning off)
W and U; probes on W's lands: DO (dark spells, no winters) and WO (winters, no darkening); matched no-winter home
survival for every arm; checkpoints at 250k, 500k, 750k, 1M steps.

## Primary (decision rule)
**Energy at winter onset, FELT - FREE, as the season interaction**: (FELT - FREE in W) - (FELT - FREE in U), paired by
seed, 95% bootstrap interval over brains (10,000 resamples, generator 0); **preparation** if that interval's lower bound
is above 0 and FELT - FREE in W is also above 0 (lower bound). Onset energy is averaged over winters reached alive, and
pre-winter deaths are reported beside it.
Key secondaries, the same interaction: LONG - FREE (is a longer horizon enough?), PREDICT - FREE (does knowing the
forecast help?), **FELT - PREDICT (does feeling it matter beyond knowing it?)**; survival past the last winter; FELT -
LONG; FELT-BODY - FELT (does the forecast read the light?).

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
A gate fails: 30%. Given the gates pass: FELT prepares 40%, PREDICT 20%, LONG 10%; FELT > PREDICT 30%.

## Compute
5 arms x 2 worlds x 16 seeds x 1M steps + FELT-BODY + tests, on the three machines (Azure started and stopped by the
creator's sign-in): about 2 days.
