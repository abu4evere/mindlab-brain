# V2-28: delayed poison — can Bob link a sickness to what he ate? (FROZEN)

From the creator's idea (15 Dec 2026: "I eat both and after one hour I feel sick ... I will only eat first kind and
wait ... can Bob's intelligence understand that?"). Round-table `roundtable_v228_2026-12-15.md` (GPT, Gemini, DeepSeek,
Grok; one round). **Frozen 15 Dec 2026 with the creator's "yes go ahead"** to the assistant's proposed changes 1-6.
Tag `V228-frozen`; any change into `amendment.md` before the data it touches.

## Question
When a food makes Bob sick only **later**, can he learn which food it was? Primary: delayed credit. Exploratory: does he
ever test one food alone ("self-testing")?

## The world (V2-27's harm world, changed)
- Bob's home world (W3r's meaning world, colours dealt per land, three food patches that relocate) plus **two new food
  patches** (2 x 2 each, fixed), each with its own colour dealt per land from the 4 free colours:
  - **SAFE** food: an ordinary meal (+30 energy when energy < max), regrows like food;
  - **POISON** food: the same meal, **and H energy lost D steps after the bite** (several bites, several sicknesses).
- The body's food sense counts both as food (the hunger reflex may walk to either). No traps.
- The meaning table has V2-27's 4th consequence "hurt", seen by every arm as map channel 6 (V2-26/27's 6-channel
  planner); arms differ only in **how a sickness is credited**:

## Arms (16 seeds; C++ step-5 childhoods; 1M adult steps in this world, V2-27's loop; then tests)
| arm | the hurt credit |
|---|---|
| **HURT-NOW** | V2-27's rule: every step, the colour of the cell Bob is on gets "hurt" if he lost energy to sickness that step, else a fair "not hurt" |
| **MEAL-MEMORY** | a fading trace of the colours **eaten**: each bite adds 1 to its colour's trace; every trace decays x 0.98 per step; bites older than 200 steps drop out. At a sickness, the blame is split over colours by their trace weight. Hurt is stored **per bite** (a colour's hurt = blamed amount / its bites), so later clean bites of an innocent colour dilute a wrong blame |
| **MEAL-SHUFFLED** (control) | MEAL-MEMORY's per-bite store, but each sickness's blame goes to colours drawn at random (seeded) from **all of this life's bites so far**, ignoring when they were eaten |
Each arm runs at **two delays** (below): 6 arm-delay pairs x 16 seeds = 96 jobs. CURIOUS dropped (all four advisers).
V2-27's immediate poison is the reference (its results reused, not rerun). Bob is never told D.

## Pilot (before data; seeds 101-104, the childhood brains, which are the untrained HURT-NOW brain)
1. **Delays:** in this world with the poison harmless, the median number of steps between consecutive meals (any food)
   over 50 lives x 4 seeds = IMI. **D_short = max(10, round(IMI)), D_long = round(3 x IMI).**
2. **Sickness size H:** the largest H in {30, 60, 90} with mean survival >= 0.70 at D_long and the poison eaten in
   >= 0.50 of lives. None -> stop, back to the creator.

## Primary
Fresh test lands 910001-050, 50 lives per brain at the arm's own D (learning off across lives; the table restarts each
land and learns within it). **Poison bites per 1,000 living steps, MEAL-MEMORY − HURT-NOW**, at D_short and at D_long,
paired by seed, one-sided percentile bootstrap (10,000, default_rng(0)); Holm over the two (smaller p <= 0.025, larger
<= 0.05). **Guard (required for a YES at that delay):** safe-food bites per 1,000, MEAL-MEMORY − HURT-NOW, 95% lower end
above −20% of HURT-NOW's mean (he must not get there by avoiding both new foods).

## Secondaries
- **The right memory, not more memory:** MEAL-MEMORY − MEAL-SHUFFLED, poison bites, at each delay.
- Safe-food bites, all meals per 1,000, survival, sicknesses per 1,000, per arm and delay.
- The table's final hurt for the poison vs the safe colour (does he know which is bad?).
- Home survival (the home world, no new foods) vs V2-27's HURT brains of the same seeds (no loss: lower end > −0.03).
- **Self-testing (exploratory, Gemini's pass-up rate):** steps with energy above the hunger line (80) and a full new-food
  cell next to Bob, after the first sickness while the two new colours' hurt differ by < 0.3; the share where Bob does
  not step onto it; compared with the same arm's rate in a both-safe copy of each test land (same lands, poison
  harmless; there "after the first sickness" is replaced by "after the first new-food bite"). Descriptive only.

## Expected (the assistant, before data)
MEAL-MEMORY fewer poison bites than HURT-NOW: at D_short 60%, at D_long 35%. MEAL-MEMORY beats MEAL-SHUFFLED: 50%.
Guard holds: 70%. Clear self-testing: 10%.

## Named limits
The credit rule is written, not learned (the table's machinery, like the "hurt" sense itself); one poison, one safe new
food; Bob alone; D fixed within a world; the clouds stop on 18 Dec (one main run).

## Method
C++ childhoods (step 5); adult phase and tests in Python (V2-27's code, changed as above); checks before data (zero check:
with H = 0 all three arms train bit-identically; sickness exactly D steps after a poison bite and only then; the trace,
split and dilution rules; the shuffled draw uses only past bites; determinism); the analysis committed before data;
the blind recompute.
