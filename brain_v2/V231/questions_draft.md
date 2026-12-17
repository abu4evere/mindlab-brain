# V2-31: learning fear from another Bob (a small two-Bob world), DRAFT v1

**Draft, 17 Dec 2026, after the creator's "yes i think you can draft it. It would be simpler faster smaller version of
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

## What Bob can sense of the other (one new sense, two parts)
- **Where it is** (V2-26's channel 6, inside the 3 x 3 view);
- **That it is sick:** when the other's sickness strikes and the other is in view, that step is marked as "the other is
  sick" (a single number Bob's memory can read; not a map channel).

## The memory change (no new learned numbers)
**Watching:** HAZ also counts what Bob *sees*: each bite by the other that happens in Bob's view (its colour and step)
enters a second exposure table, and each "the other is sick" step a second sickness table, with the same rule as Bob's
own (per colour and gap, the base rate, the excess hazard). Bob's hurt for a colour = the larger of his own and his
watched excess hazard. The rest of Bob (planner, blame, learning) is V2-30c's brain if V2-30c passes, else V2-30b's.

## Arms (16 seeds; tests on fresh lands with the other present)
- **WATCH:** sees the other, its bites and its sickness (the full change).
- **NO-SICK:** sees the other and its bites, but never its sickness (the watched sickness table stays empty).
- **SHAM:** sees the other's bites and a "sick" mark at random steps, as often as WATCH's (the sickness carries no
  information about what was eaten).
- **ALONE:** no other Bob (today's Bob in the same world).

## Primary
**Poison bites before Bob's own first sickness of the life**, per life, mean over lives, **WATCH - ALONE** (fewer is
better), paired by seed, one-sided exact sign-flip, bootstrap, plus **WATCH - SHAM** (the information, not a social
mark). YES only if both are lower (Holm), safe and ordinary meals per 1,000 do not fall by more than 20% (WATCH - ALONE),
and survival does not fall (lower bound above -0.03).

## Secondaries
The watched hurt of the poison vs the safe food at Bob's first poison chance; how often Bob is in view of the other's
bites and sicknesses; poison eaten after his own first sickness (does watching add to his own learning?); following the
other (time spent near it); smart or rigid by energy band; NO-SICK vs ALONE (does seeing bites alone change anything?).

## Expected before data (the creator fills in; Claude's guesses)
WATCH eats less poison before its own first sickness than ALONE: 60%; than SHAM: 55%. Seeing the other's sickness is
needed (WATCH beats NO-SICK): 70%.

## Build and compute
New in the C++ engine: the scripted other (moves, eats, gets sick), its view, the "other is sick" mark, the watched
tables. Checks before data (the other's rules, the tables replayed in Python, zero check: with no other Bob, ALONE equals
today's Bob step for step). Size like V2-30c: about 64 jobs plus tests; Azure and the PCs after the clouds stop.

## Questions for the advisers (round 1)
1. Scripted other first, or two learning Bobs from the start?
2. Is "the larger of own and watched hazard" right, or should watched evidence count less (it is second-hand)?
3. Is the primary (poison before his own first sickness) the cleanest test of learning from another's harm?
4. What could make WATCH win for the wrong reason (e.g. simply following the other away from food)?
