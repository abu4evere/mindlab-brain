# V2-26 (DRAFT, not frozen): eyes for others — can Bob learn from another Bob?

**Status: draft by the assistant, 15 December 2026**, the roadmap's part 2 ("learning from others", the creator agreed
15 Dec) and body step 1 ("eyes for others"). It needs the round-table, a frozen plan and the creator's sign-off before
any code or data.

## Why
Bob learns alone: his only teacher is the scripted parent of his childhood. Cradle (C2, C2-K3) showed two things with
other brains: **seeing is not enough, the child needs a way to copy** (C2: watching I − E −0.013; copying Ic − I
+0.090), and with memory, **choosing whom to copy pays** (C2-K3: +0.069). Today's Bob has never been tested on either,
and he cannot even see another Bob. This study gives his body one new sense and asks whether he can then learn from
someone who knows more.

## The body change (one change only)
- A 6th map channel, **"another Bob is here"**, written like the others from what Bob has seen (the 3 x 3 view; the
  memory keeps where the other was last seen, fading with staleness).
- The brain's filters read the 6 channels (54 numbers per patch instead of 45); the new weights start at 0.
- **Zero check:** with no other Bob in the world the channel is all zeros, and Bob must train and act exactly as today
  (step for step, in the C++ engine).

## The world (the home world, with a knower)
- Food patches move (they already relocate in Bob's world). A **knower** walks among the patches: an adult Bob whose
  memory is kept up to date with the true food (it knows where food moved). The learner meets the knower now and then.
- Everything else as Bob's home world (reflexes, drives, lands, 3,000-step lives).

## Arms (16 seeds each; the same childhood, BEST's recipe in the C++ engine; then an adult phase with the knower)
| arm | sees the other | copies the other | role |
|---|---|---|---|
| ALONE | no (channel 0) | no | today's Bob |
| SEE | yes | no | C2's "watching": does the sense alone help? |
| COPY | yes | yes: when the knower is in view, one copy step toward its move (w3b's imitate, as the parent's) | the test |
| COPY-NAIVE | yes | yes, but the other Bob knows nothing (a second learner) | sham: copying itself, not knowledge |

## Primary (proposed)
Meals per life after a patch has moved, COPY − ALONE, in tests with the knower present (learning off); and COPY −
COPY-NAIVE (the gain must come from copying someone who knows).

## Secondaries (proposed)
Survival; finding a moved patch without the knower after the adult phase (did the knowledge stay?); the other
abilities kept (winter preparation in V2-17's W world, meanings on fresh lands, detours): no loss beyond −0.03.

## Questions for the round-table
1. Is a knower with an up-to-date memory a fair "expert", or should the expert be a Bob who simply found the food
   first?
2. Copy step: only when the knower is in view, or also from memory of where it went?
3. Is COPY-NAIVE the right sham, or a knower whose moves are random?
4. Should "whom to copy" (two others, one knowing) come now or in a later study?

## Expected (the assistant, before data)
SEE − ALONE about 0 (C2's lesson): 70%. COPY beats ALONE on the primary: 60%. COPY beats COPY-NAIVE: 55%. No loss on
the earlier abilities: 75%.

## Compute
With the C++ childhood (step 5: a whole childhood in about 26 minutes on Oracle, if step 5's check passes), 64
childhoods plus an adult phase: about a day on two machines, after the engine work (the second Bob in `life.cpp`,
about 2-3 days).
