# V2-32: two learning Bobs (a pair that learns from each other), DRAFT v1

**Draft v1, 19 Dec 2026, after the creator's "yes go ahead" to the plan "two real Bobs next".** Not frozen: the
advisers' round 1, then the creator's yes, then freeze (tag `V232-frozen`).

## Why
V2-31 (YES, avoid): Bob avoided a poison he had never eaten because he saw a companion fall ill from it (he never ate the
poison in 31% of lives, against 1%). But that companion was scripted: it stayed beside Bob, tasted at random and never
learned. A cumulative mind needs **learners teaching learners**. The smallest version: two real Bobs (both V2-31's WATCH
brain: own memory, caution, watched memory, automatic cries) in one world, each able to learn from the other.
There is a built-in puzzle. A Bob who learned to avoid the poison stops eating it, so he stops falling ill and stops
crying: **the lesson may fade once both know it**, unless the first Bob to fall ill teaches the other in time. Human
culture met the same problem (warnings outlive the people who suffered). This study measures whether passing on still
pays when the teacher is a learner too.

## Question
Do two Bobs that watch each other eat less poison before their own first sickness, and survive at least as well, as two
Bobs in the same world whose memories ignore each other?

## The world
V2-30d's world (ordinary food, a safe new food, the poison +30 now and -50 D steps later; colours new on every land),
delays D = 14 and 42, with **two Bobs** in it. Both start at the shelter (the world's start cell and a free cell next to
it), both eat real food (food a Bob eats is gone until it regrows, for both), both sleep at the one shelter (the sleep
reflex), neither blocks the other. **Neither planner sees the other Bob** (as in V2-31): each can learn from the other
only through memory, from the other's bites it sees in its 3 x 3 view and the other's cries it hears within 5 cells.
How often they meet is not set by us; it follows from the shared shelter and food (the pilot reports it).

## Arms (16 pairs x 2 delays; both Bobs of a pair trained together from two home brains, seeds s and s + 16)
- **PAIR-WATCH:** both Bobs use V2-31's watched memory (watched harm and watched trust).
- **PAIR-DEAF (the control):** the same pair in the same world, memories ignore each other (= two WARY Bobs sharing
  food and shelter).
- **PAIR-SHAM:** PAIR-WATCH with the other's seen bites recorded under random food colours (cries real).
- Reference, not in the verdict: a lone WARY Bob (V2-30d's), and V2-31's WATCH beside a scripted companion.

## Primary (per delay; per pair, both Bobs pooled; paired by pair seed; exact one-sided sign-flip; Holm over the two delays)
**Poison bites before a Bob's own first sickness** (per life, mean over both Bobs' 50 test lives), PAIR-WATCH -
PAIR-DEAF (lower). YES at a delay if Holm passes, PAIR-WATCH - PAIR-SHAM is lower too (upper bound < 0), and:
1. survival, PAIR-WATCH - PAIR-DEAF: lower bound above -0.03;
2. whole-life poison per 1,000, PAIR-WATCH - 1.25 x PAIR-DEAF: upper bound below 0;
3. all meals per 1,000, PAIR-WATCH - PAIR-DEAF: lower bound above -10%.
NOT TESTABLE at a delay if fewer than half of PAIR-WATCH's test lives contain a cry heard by the other Bob before that
Bob's own first sickness.

## Secondaries
- **Who teaches whom:** per pair, the first Bob to fall ill and whether the other then avoided the poison; poison
  before the first sickness for the "first" and the "second" Bob of each life.
- **Fading:** cries heard per 500 steps over the life; poison per 1,000 late in life (steps 1,500-3,000) in WATCH vs
  DEAF.
- How often the Bobs are within each other's view; time spent near each other; food competition (meals per Bob vs a
  lone Bob).
- Safe food per 1,000 and untried safe food taken (the trust half; V2-31 found nothing).

## Expected before data (the creator fills in; Claude's guesses)
YES at delay 14: 50%; at delay 42: 45%. (Fewer meetings than with a companion at 1 cell, and lessons that fade.)

## Build and compute
The biggest engine change since C++ step 6: two Bobs in one World in `fast/adult.cpp` (shared food, walls, shelter and
relocation; each Bob with its own body, memory, map, tables, reflexes, brain and learning), the watched memory of
V2-31 fed from the other real Bob. Checks before data: with the other Bob absent, each Bob equals V2-31's NOWATCH / WATCH
step for step; the shared world (food eaten by one is gone for the other); the watched tables replayed; SHAM's colours;
determinism. A pilot (pair seed 17) reports meetings and cries before freezing. Size about 96 adult pairs + tests on
Azure (started for the run, stopped after).

## Questions for the advisers (round 1)
1. Is "two WATCH Bobs, planners blind to each other" the right first two-learner test, or should they see each other?
2. Is PAIR-DEAF the right control (it keeps food competition and the shared shelter)?
3. Is the primary right for a pair, and how should the two Bobs' results be combined (pooled, or "first" and "second")?
4. How should "fading" be measured, and should a longer life or a second generation be added?
5. What could make PAIR-WATCH win for the wrong reason?
