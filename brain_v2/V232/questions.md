# V2-32: two learning Bobs (a pair that learns from each other) (FROZEN)

**Frozen 19 Dec 2026 with the creator's "yes go ahead freeze it and start"** (draft v2). Tag `V232-frozen`; any change
goes into `amendment.md` before the data it touches.

**Draft v2, 19 Dec 2026.** v1 after the creator's "yes go ahead" to the plan "two real Bobs next" (kept as
`questions_draft_v1.md`); round 1 with ChatGPT, Gemini, DeepSeek and Grok (`roundtable_v232_2026-12-19.md`); v2 (this).

v2 changes after round 1: the gate counts **pair-lives with an informative opportunity** (v1's per-life gate could
never pass: only one Bob of a pair can hear the other's first cry before its own first sickness); SHAM **shuffles the
colours among the seen bites** (same timing and same colour frequencies); each pair is **twins** (both Bobs start from
the same home brain: only 16 home brains exist, so two different ones per pair would reuse brains across pairs); new
secondaries (who ate poison first, exposure, never-sick share, after-a-cry windows, a test with the watched memory
switched off).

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

## Arms (16 pairs x 2 delays; both Bobs of pair s start from home brain s (twins) with their own random streams, and train together)
- **PAIR-WATCH:** both Bobs use V2-31's watched memory (watched harm and watched trust).
- **PAIR-DEAF (the control):** the same pair in the same world, memories ignore each other (= two WARY Bobs sharing
  food and shelter).
- **PAIR-SHAM:** PAIR-WATCH, but each Bob's record of the other's seen bites has its colours shuffled among those bites
  (the same times, the same colour frequencies; cries real).
- Reference, not in the verdict: a lone WARY Bob (V2-30d's), and V2-31's WATCH beside a scripted companion.

## Primary (per delay; per pair, both Bobs pooled; paired by pair seed; exact one-sided sign-flip; Holm over the two delays)
**Poison bites before a Bob's own first sickness** (per life, mean over both Bobs' 50 test lives), PAIR-WATCH -
PAIR-DEAF (lower). YES at a delay if Holm passes, PAIR-WATCH - PAIR-SHAM is lower too (upper bound < 0), and:
1. survival, PAIR-WATCH - PAIR-DEAF: lower bound above -0.03;
2. whole-life poison per 1,000, PAIR-WATCH - 1.25 x PAIR-DEAF: upper bound below 0;
3. all meals per 1,000, PAIR-WATCH - PAIR-DEAF: lower bound above -10%.
Both Bobs' lives are pooled per pair (the pair is the unit, n = 16); a life with no sickness counts all its poison bites.
NOT TESTABLE at a delay if fewer than half of PAIR-WATCH's **pair-lives** contain an informative opportunity: one Bob
saw the other's poison bite and heard the cry it caused, before its own first sickness (also logged in PAIR-DEAF).

## Secondaries
- **Who teaches whom:** split each pair-life by which Bob ate the poison first (not by who fell ill first, which is an
  outcome); the second Bob's poison before its own first sickness; the share of lives in which neither, one or both
  Bobs ever eat the poison; never-sick share per arm.
- **Exposure:** poison cells in view before the first sickness; poison taken when offered; poison's share of new-food
  bites; meetings (time within each other's view; how much of it at the shelter); food competition (meals per Bob vs a
  lone Bob).
- **After a cry:** poison per opportunity in windows of 500 steps after a heard informative cry, against DEAF's matching
  windows; cries per 500 steps; late-life poison (steps 1,500-3,000). (Fading proper, a naive newcomer joining an
  informed Bob, is a later study.)
- **Watched memory off at test:** PAIR-WATCH brains tested with the watched memory switched off (separates using the
  other's experience in life from differences the training left, such as pi); pi per arm.
- Safe food per 1,000 and untried safe food taken (the trust half).

## Expected before data (the creator fills in; Claude's guesses)
YES at delay 14: 50%; at delay 42: 45%. (Fewer meetings than with a companion at 1 cell, and lessons that fade.)

## Build and compute
The biggest engine change since C++ step 6: two Bobs in one World in `fast/adult.cpp` (shared food, walls, shelter and
relocation; each Bob with its own body, memory, map, tables, reflexes, brain and learning), the watched memory of
V2-31 fed from the other real Bob. Checks before data: with the other Bob absent, each Bob equals V2-31's NOWATCH / WATCH
step for step; the shared world (food eaten by one is gone for the other); the watched tables replayed; SHAM's colours;
determinism. A pilot (twins of home brain 1 on lands no study uses) reports meetings, informative opportunities and cries before
the freeze; nothing is chosen from it. Size about 96 adult pairs + tests on
Azure (started for the run, stopped after).
