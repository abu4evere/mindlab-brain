# V2-31: learning fear from another Bob (a small two-Bob world), DRAFT v2

**Draft v2, 17 Dec 2026** (v1 kept as `questions_draft_v1.md`; v2 after the creator's point that pain cries are
automatic and honest: the "sick" sign becomes a pain cry). v1 after the creator's "yes i think you can draft it. It would be simpler faster smaller version of
ACL where 2 agents can get in contact".** Not frozen. Waits for the delay-wall line (V2-30c) to settle; then the
advisers' round 1, the creator's yes, freeze (tag `V231-frozen`).

## Why
Two pieces now exist that no single study has joined:
- **Eyes for others** (V2-26): a map channel showing another Bob inside Bob's 3 x 3 view. With teaching, Bob followed an
  informed Bob to moved food twice as fast (11 vs 24 steps), and came to rely on it (he ate less after it left).
- **A memory of what made him sick, and a blame that turns it into avoidance** (V2-29b's HAZ, V2-30's blame line): Bob
  finds which colour made him sick and at what delay, and the blame cuts his poison eating by 64-76%.
Animals join them: a rat that smells a food on a sick companion's breath, or a monkey that sees another react to a
snake, avoids it without ever being harmed itself (social learning of food aversion and fear). In people this is a root
of empathy: learning from someone else's pain. It is the first emotion-like behaviour that needs **another being**, the
bridge from Bob's body emotions to the social ones (roadmap, "Emotions: a research line"), and the smallest version of
ACL's question: does experience pass from one individual to another?

## Question
If Bob can see another Bob eat and see it get sick, does he avoid the food that made the other sick, **before he has ever
been sick from it himself**?

## The world (one learning Bob, one other)
V2-28b's world (poison +30 now and -50 after D steps; safe and ordinary foods; colours new on every land), delay
**D = 14** only (the clearer delay; 42 later if this works). Plus **the other Bob**: scripted, not learning (stage 1,
simple and fast). It walks to the nearest visible food it has not eaten in the last 30 steps and eats it, choosing
among poison, safe and ordinary food at random (so its sicknesses carry information), never blocks Bob, and **gets sick
D steps after each poison bite** like Bob. A second stage, later, makes both Bobs learners (a true two-Bob world).

## The first sound in Bob's world: an automatic pain cry (the creator, 17 Dec 2026)
People scream in pain and cry without choosing to, and the scream is honest: the louder, the worse. Babies cry long
before they speak; automatic, honest signals come before chosen ones, in evolution and in every child. An automatic cry
also removes the oldest puzzle of signalling ("why would I help you?"): nobody decides to warn; the cry is a reflex,
like Bob's written hunger reflex, and listeners learn what it means.
- **The cry:** when a sickness strikes a Bob, that Bob cries automatically, with a loudness equal to the energy it lost
  divided by the largest possible loss (in this world every sickness is 50, so every cry is 1.0; graded cries come with
  graded harms later).
- **Hearing:** Bob hears a cry within 5 cells (out of sight too), as a number his memory can read; no direction, no map
  channel.
- **Seeing:** where the other is and what it eats, only inside Bob's 3 x 3 view (V2-26's channel 6).

## The memory change (no new learned numbers)
**Watching and hearing:** HAZ also counts the other's life as Bob perceives it: each bite by the other that Bob *sees*
(its colour and step) enters a second exposure table, and each cry Bob *hears* (weighted by its loudness) a second
sickness table, with the same rule as Bob's own (per colour and gap, the base rate, the excess hazard). Bob's hurt for a colour = the larger of his own and his
watched excess hazard. The rest of Bob (planner, blame, learning) is V2-30c's brain if V2-30c passes, else V2-30b's.

## Arms (16 seeds; tests on fresh lands with the other present)
- **CRY:** sees the other and its bites, hears its pain cries (the full change).
- **SILENT:** sees the other and its bites; the other never cries (the heard-sickness table stays empty).
- **SHAM:** sees the other's bites and hears cries at random steps, as often as CRY's (the cries carry no information
  about what was eaten).
- **ALONE:** no other Bob (today's Bob in the same world).

## Primary
**Poison bites before Bob's own first sickness of the life**, per life, mean over lives, **CRY - ALONE** (fewer is
better), paired by seed, one-sided exact sign-flip, bootstrap, plus **CRY - SHAM** (the information, not a social
mark). YES only if both are lower (Holm), safe and ordinary meals per 1,000 do not fall by more than 20% (CRY - ALONE),
and survival does not fall (lower bound above -0.03).

## Secondaries
The watched hurt of the poison vs the safe food at Bob's first poison chance; how often Bob is in view of the other's
bites and sicknesses; poison eaten after his own first sickness (does watching add to his own learning?); following the
other (time spent near it); smart or rigid by energy band; SILENT vs ALONE (does seeing bites alone change anything?).

## Expected before data (the creator fills in; Claude's guesses)
CRY eats less poison before its own first sickness than ALONE: 60%; than SHAM: 55%. Hearing the cry is needed (CRY
beats SILENT): 70%.

## Build and compute
New in the C++ engine: the scripted other (moves, eats, gets sick, cries), seeing its bites, hearing cries within 5
cells, the second tables. Checks before data (the other's rules, the tables replayed in Python, zero check: with no other Bob, ALONE equals
today's Bob step for step). Size like V2-30c: about 64 jobs plus tests; Azure and the PCs after the clouds stop.

## Questions for the advisers (round 1)
1. Scripted other first, or two learning Bobs from the start?
2. Is "the larger of own and watched hazard" right, or should watched evidence count less (it is second-hand)?
3. Is the primary (poison before his own first sickness) the cleanest test of learning from another's harm?
4. Is a 5-cell hearing range sensible, and should the listener also hear the direction?
5. What could make CRY win for the wrong reason (e.g. simply following the other away from food)?
