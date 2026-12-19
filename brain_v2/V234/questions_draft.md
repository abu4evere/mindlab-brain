# V2-34: a clean foundation (Bob grown without written meanings), DRAFT v3

**Draft v2, 19 Dec 2026.** v1 after the creator's "yes" to step 1 of the order of fixes (`AUDIT_meanings_2026-12-18.md`;
kept as `questions_draft_v1.md`); round 1 with ChatGPT, Gemini, DeepSeek and Grok (`roundtable_v234_2026-12-19.md`);
v2 (this). Not frozen. **Renumbered V2-34 on 19 Dec 2026** (it was V2-33): the creator: "i think you gotta fix its eye converting it
to 1D view cuz if we do it at the end of the day our past results can change so lets go with just 1D dimension view eye
then the rest". The 1D eye is V2-33; this study will be redrafted on the 1D-eyed Bob after V2-33.

**v3 (19 Dec 2026, under the creator's sleep-mode autonomy: "when it comes to decide you can go ahead with our plan
freeze it run it without me"): rebuilt on the 1D eye of V2-33.** Every new arm sees with V2-33's ring eye (32
receptors, fog 5 cells); its memory is fed only by what the receptors report (V2-33's map-builder), now keeping the
**colour** seen instead of the kind decoded from it. A new anchor **EYE** (V2-33's EYE kept copies, reused: BEST with
the 1D eye, the parent, the walking reflexes and the kind memory) makes the price of removing what we wrote a paired
contrast with the eye held fixed. **Condition:** V2-34 uses V2-33's EYE only if V2-33 finds it at least "weaker but
used" (mean fresh-land survival >= 0.50); otherwise V2-34 waits and is redrafted. v2 is kept as `questions_draft_v2.md`.

v2 changes after round 1: the nursery in **every** new arm (v1 mixed it into the parent's part); a new arm BOTH (the
clean memory with the parent and the reflexes) so the memory fix and the interaction can be seen; the kept copy only
from normal-cost life (after the nursery) and the final brain reported too; two learning checks (an untrained brain and
CLEAN with its meaning table shuffled between colours); OLD and NOPARENT also tested with the walking reflexes off;
more diagnostics (first food and first rest found, replay counts).

## Why
The audit found that every Bob so far was given things he never earned: a hand-written parent he copied in childhood
(A2), reflexes that walk him to the cells the world knows are food or shelter (B1, E4), a memory that stores what each
cell *is* (wall, food, shelter) instead of what he *saw* (E5), a staleness map and curiosity reward that treat walls
specially before he has bumped one (E1), and a replay that starts on the true shelter cell (E6). This study removes
them all and asks the plain question: **can a Bob grown this honestly survive?** ChatGPT's warning, kept as a guide:
if survival collapses, that itself measures how much of Bob's skill was ours.

## The clean foundation (the same in every new arm)
- **The 1D eye (V2-33):** a ring of 32 receptors around Bob, each reporting the colour and distance of the first
  opaque cell along its line within 5 cells; Bob's own cell by touch.
- **Memory of what was seen:** Bob's map memory keeps, per cell, only what the receptors reported there and when: the
  colour of a cell a receptor stopped at, or "light passed" for a cell a line crossed (the colours are dealt anew on
  every land). The map's channels stay his meaning table's own learned predictions per colour (blocked, fed, rested,
  hurt), as now. No part of Bob reads the world's kinds.
- **Staleness and curiosity without the wall exception:** every seen cell grows stale with time, walls included; the
  curiosity level and reward average over all cells.
- **Replay on rest:** the childhood replay (FR) starts when Bob's tiredness falls (his body rests), not when he stands
  on the true shelter cell.
- Everything else as BEST (V2-8; the C++ childhood of step 5): 4M steps, MoveVIN, A2C, bump lessons, Y, FR, the kept
  copy CS, the lands, the seasons, the random streams.

## Arms (16 seeds each; childhood in the C++ engine)
- **OLD:** BEST as grown in step 5 (`fast/S5/output/C/C_CS_{seed}`), reused: the 3 x 3 view, the parent, the walking
  reflexes, the old memory, no nursery (a fixed historical anchor).
- **EYE:** V2-33's EYE kept copies (`brain_v2/V233/output/child/EYE_CS_{seed}`), reused, tested with its V2-33 body: the
  1D eye, the parent, the walking reflexes, the kind memory, no nursery (the anchor with the eye held fixed).
- **BOTH:** the clean memory, the parent and the walking reflexes kept, the nursery.
- **NOPARENT:** the clean memory, no parent, the walking reflexes kept, the nursery.
- **NOREFLEX:** the clean memory, the parent kept, no walking reflexes, the nursery.
- **CLEAN:** the clean memory, no parent, no walking reflexes, the nursery. **The main arm.**
- **CLEAN-HARD** (diagnostic): CLEAN without the nursery.
- **RANDOM** (a learning check, no childhood): the untrained starting brain of each seed with CLEAN's body.
BOTH, NOPARENT, NOREFLEX and CLEAN form a 2 x 2 (parent x walking reflexes) at the same nursery and memory. In the arms
that keep the parent or the reflexes, those still read the world's kinds as before: they are ablations that put a
violation back on purpose, not clean arms.

"No walking reflexes": the hunger reflex (walk to the nearest food) and the sleep reflex (walk to the shelter) are
removed. Eating when stepping onto full food stays (physics; a later study on choosing what to eat will need an eat
action), and tiredness still falls only at the shelter (physics).
**The nursery** replaces the parent's protection with physical protection, fixed now, before any data: during the first
2.4M of 4M steps (when the parent used to be present) each step's energy cost and tiredness gain are multiplied by
0.5 + 0.5 x (step / 2.4M), so the child starts with half the hunger and tiredness and reaches the normal world exactly
when the parent used to leave. It depends only on age; nothing about food, walls or the shelter is told. Every test is
at normal physics.
**The kept copy:** chosen, as in BEST, among the snapshots after the nursery has ended (from 2.4M plus BEST's start
offset), by the longest recent lives at normal cost; the final brain at 4M is tested too and reported beside it.

## Tests (each kept copy, 50 lives each, nothing learns; normal physics)
Fresh-land survival (Bob's fresh lands 910001-050, W3r's and V2-8's primary) and test-land survival (W3's lands
900001-050), each arm **with its own body** (OLD, EYE, BOTH and NOPARENT with the walking reflexes; the others without),
in the C++ adult engine on lands without new foods (as V2-33). Also, without retraining: EYE and NOPARENT **with the
walking reflexes off** (what their brains
kept), and CLEAN **with its meaning table's predictions shuffled between colours** at test (does what he learned about
colours keep him alive, or does wandering and eating on contact suffice?).

## Primary (decision rule, not a hypothesis test)
**CLEAN's fresh-land survival** (mean over the 16 brains; 95% bootstrap interval resampling brains, not lives; 10,000
resamples, generator 0), **counted only if CLEAN clearly beats both learning checks** (CLEAN - RANDOM and CLEAN -
CLEAN-shuffled, paired by seed, lower bounds above 0):
- **Viable** if the lower bound is at least 0.80: the clean foundation replaces BEST for every later study (viability,
  not equality with BEST's 0.99).
- **Weaker but used** if the mean is at least 0.50: it replaces BEST, and the gap is reported in every later study.
- **Not viable** if the mean is below 0.50 (or the learning checks fail): the general learning is improved (never by
  adding written rules) before step 2.
Reported beside it, with intervals: CLEAN - EYE ("the price of removing what we wrote", the eye held fixed), CLEAN - OLD, the parent's part
(NOREFLEX - CLEAN), the reflexes' part (NOPARENT - CLEAN), their interaction (BOTH - NOPARENT - NOREFLEX + CLEAN), the
memory fix (EYE vs BOTH: the colour memory and the nursery together), and CLEAN-HARD vs CLEAN (does the nursery matter?).

## Secondaries
Test-land survival; life length; meals per 1,000 steps; share of steps hungry; deaths by starvation; **when Bob first
gained energy and first rested by himself, and how often he returned** (discovery against use); what Bob learned (the
meaning table's fed / rested / blocked predictions for the food, shelter and wall colours); unique cells visited and
wall bumps per life; how often Y and FR ran in childhood; learning curves around the end of the nursery; the final
brain vs the kept copy; speed.

## Expected before data (the creator fills in; Claude's guesses)
CLEAN viable (lower bound >= 0.80): 25%; at least 0.50: 55% (a little lower than v2: the eye with fog 5 is new). The walking reflexes matter more than the parent.

## Build and compute
In `fast/life.cpp` (childhood) and `fast/adult.cpp` (tests), on V2-33's eye: the memory of colours (fed by
`eye::build`'s receptor outputs only), the staleness without the wall
exception, replay on rest, switches for the parent, the walking reflexes and the nursery; the colour-shuffled test. Checks before data: with
every switch in the old position, the engine equals V2-33's build (EYE's childhood and tests) bit for bit; the
memory holds no kind (a test that swaps the world's hidden kinds while keeping every colour and consequence: Bob's
actions and learning must not change, ChatGPT's test; it must also catch random draws or loop orders that follow the
hidden kinds, Gemini); the meaning table starts empty on every land; the nursery factor; replay only on rest; determinism. A pilot
(seed 17, not a study seed) reports survival only. 80 new childhoods (about an hour each on the PCs) + tests, on the
Uzbekistan PC and the creator's PC at Idle priority (or Azure if the creator signs in), about 15 hours.
