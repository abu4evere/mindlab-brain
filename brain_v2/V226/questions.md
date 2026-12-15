# V2-26: eyes for others — does Bob gain lasting knowledge from another Bob? (FROZEN)

After the round-table `roundtable_v226_2026-12-15.md` (2 rounds; GPT, Gemini, DeepSeek, Grok). Roadmap part 2 ("learning
from others") and body step 1 ("eyes for others"), agreed by the creator on 15 Dec.
**Frozen 15 Dec 2026, the creator's "yes i agree"** (to freezing and building it, with the voice as the next study). Tag
`V226-frozen`; changes go into `amendment.md` before data.

## Question
With one new sense (seeing another Bob), can Bob use an informed Bob to find food he did not know about, **and keep
using that knowledge after the other has gone**? (Local enhancement: going where a knower is; then his own eyes write
the food into his own map.) Not tested here: copying actions, choosing whom to copy, a naturally informed expert.

## The body change (one change)
- **Channel 6, "another Bob":** each step, cleared everywhere, then written only inside Bob's 3 x 3 view: 1.0 where the
  other Bob is now, 0.5 where it was one step before (direction without a new input type). Nothing is kept outside the
  view.
- The filters read 6 channels (54 numbers per patch); the new weights start at 0.
- **Zero check:** with no other Bob, channel 6 is all zeros and Bob trains and acts exactly as today, step for step.

## The world
Bob's home world (lands, walls, 3 food patches relocating 6 times per life, reflexes, drives, 3,000-step lives) plus,
in the adult phase and the tests, a **knower**: an oracle Bob, labelled as an informed demonstrator, whose memory always
holds the true food. It walks the shortest way to the nearest true food patch and keeps cycling that patch's cells; it
never eats (non-depleting), never blocks a cell Bob can eat from, and others can pass through it.

## Arms (16 seeds each; one childhood each, BEST's recipe in the C++ engine; then 1M adult steps with the knower)
| arm | channel 6 | teaching | role |
|---|---|---|---|
| ALONE | 0 | none | today's Bob |
| SEE | on | none | does the sense alone help? |
| COPY | on | local enhancement: while the knower is in view, every 4th step one supervised step (w3b's imitate, weight 0.5) toward the first move of Bob's own shortest known path to the knower's cell | the test |
| COPY-NAIVE | on | the same rule toward a naive demonstrator: a frozen ALONE adult (searches as Bob does, non-depleting) | sham: social approach without knowledge |
| EXPOSED | 0 | no other Bob; the moved food cells that the paired COPY seed saw are written into his map at the same steps (training only) | exposure control (information-matched) |

## Tests (learning and teaching off; the map memory still writes what the eyes see)
Bob's fresh lands 910001-050, 50 lives per brain. After each relocation, the knower (or, for COPY-NAIVE, the naive
demonstrator) is present for a window of W steps, then removed (and its trail gone); W is set by the pilot. Measured until
that patch's next relocation (or the end of life).

## Primary
**Meals from the moved patch after the demonstrator is removed, per relocation, COPY − ALONE and COPY − COPY-NAIVE**,
paired by seed, one-sided 95% bootstrap lower ends > 0 (Holm over the two). "Bob gains lasting knowledge from another
Bob" only if both hold.

## Secondaries
- COPY − SEE; COPY − EXPOSED (beyond equal information; a tie would mean the other Bob is a route to knowledge Bob could
  also get alone, still useful); COPY − COPY-CH6-OFF (trained COPY tested with channel 6 forced to 0 in the window:
  live use of the cue, no extra runs).
- First-discovery time of the moved patch; meals while the demonstrator is present (following, reported as such).
- No loss beyond −0.03 on earlier abilities (fresh-land survival; V2-17's winter test W; V2-7's detour R2): COPY − ALONE.

## Pilot (before the main runs; separate seeds 101-104)
ALONE's median first-discovery time M of a moved patch on the test lands; **W = max(60, floor(0.5 M))**. Checks that COPY's
demonstrator is met within W in most relocations are reported.

## Expected (the assistant, before data)
COPY beats ALONE after removal: 55%. COPY beats COPY-NAIVE: 50%. SEE ≈ ALONE: 70%. COPY beats EXPOSED: 30%. No loss on
earlier abilities: 75%.

## Named limits
Local enhancement only, scripted as a teaching step (claim: "scripted local enhancement gives lasting knowledge"), not
learned imitation; an oracle demonstrator; EXPOSED matches information, not experience (GPT's yoked guided-trips control
named, not run); one world.

## Compute and method
The C++ engine (step 5's childhood, if its check passes), with the second Bob and channel 6 added to `life.cpp`; checks
before data (the zero check step for step; channel 6 written only in view and cleared; the knower's rules; the window and
removal; EXPOSED's yoking); the analysis committed before data; the blind recompute.
