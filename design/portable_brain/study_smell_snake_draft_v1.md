# Study plan: Bob without eyes (smell, heat and a sense of his own body), DRAFT v1

**Draft v1, 22 Dec 2026**, after the creator's idea: "remove his eyes and only add smelling ... he should feel the
barriers like they are hot ... same thing as nematode worms", and "we should give something general, something that
matches every body every world" (on how Bob should feel his own body). Not frozen: next the council, then the creator's
yes, then freeze. **The next study after this one (the creator): eyes + smell together.**

## Why
The portable brain's goal is to learn to survive in any world, in any body, with nothing changed inside it. So far its
bodies have all "seen" (ButtonWorld's lamps, Snake's 8 ray eyes). A body with no eyes at all, only smell and heat, is a
much harder test of that claim, and it is how real animals without eyes live: the worm *C. elegans* finds food by smell
and avoids bad temperatures by feeling heat.

## A general design rule (the creator, 22 Dec 2026): every body reports its own shape
Humans feel where their limbs are through sensors in muscles and joints; every robot joint has a sensor reporting its
angle. So **every body gives the brain the bend of each of its joints as plain numbers** (if it has joints), never told
what they mean. Snake is a chain of joints, so it reports each joint's bend. ButtonWorld has none, so it reports
nothing extra. This rule goes into the portable brain's design (`design.md`), for every new body (Crafter, ACL, a robot).
A "warm body" was considered and rejected: it only works in a world where we decide bodies are warm.

## The body: SmellSnake (a new body; the brain unchanged)
Same world rules as `SnakeWorld` (10 x 10, 2 apples, hunger, death on walls and own body, 3 turns, life 600). Senses
(13 numbers, none labelled):
- **Smell** (1): at the tip of the head only, the sum over apples of `1 / (1 + d)`, d the straight-line distance from
  the head to the apple, through walls and body alike (smell spreads; nothing is seen). One nose, like the worm: which
  way the smell rises must be found by moving and remembering, not given.
- **Heat** (1): `1 / d_wall`, d_wall the distance from the head to the nearest wall cell (1 next to a wall). The walls
  are a property of this world, like the temperature a worm feels.
- **Joint sense** (11): the bend at each of the first 10 joints behind the head (-1 bent left, 0 straight, +1 bent
  right; 0 beyond the body's end), and the body's length divided by the board's 100 cells.
- **Hunger** (the need), as now.
Nothing else: no eyes, no direction to the apple, no position, no map.

## Question
Can the same brain, unchanged, learn to find food by smell, avoid walls by heat, and avoid its own body by its joint
sense?

## Arms (paired by seed; the merged brain, Candidate B + curiosity as it is when this study is frozen)
- **SMELL:** the body above.
- **SMELL-SHAM:** the same, but the smell comes from two points that move at random and never hold apples (the same
  amount of signal, no relation to food). If SMELL beats it, Bob uses the smell.
- **NO-JOINT:** SMELL with the joint numbers always 0. If SMELL dies less by its own body, Bob uses the joint sense.

## Primary (decided before data)
Apples per life over lives 41-120 (after the start), SMELL - SMELL-SHAM, paired by seed, 95% bootstrap CI (10,000,
default_rng(0)). Above 0 = Bob learned to use smell; spanning 0 = INCONCLUSIVE; below 0 = worse.
Second primary: self-collision deaths per life, SMELL - NO-JOINT (below 0 = the joint sense helps).

## Secondaries
- **The worm's way:** how often Bob turns when the smell just fell vs when it rose (real worms turn more when it falls).
- Heat: steps spent next to walls; wall deaths per life, SMELL vs SMELL-SHAM.
- Survival, steps, deaths by cause, learning curves in blocks of 20 lives.
- Reference only: the same seeds' eyes Snake (2D Snake) for scale.

## Seeds and lives
32 seeds, 120 lives each, life 600 steps; about 4-6 hours on this PC (to check with a timing run).

## Prior work (DOIs to check before citing)
- Chemotaxis in *C. elegans* by turning more when the smell falls ("pirouettes"): Pierce-Shimomura, Morse & Lockery
  1999, *Journal of Neuroscience*.
- Thermotaxis in *C. elegans*: Mori & Ohshima 1995, *Nature*.
- Proprioception in worms and in robots (joint encoders are standard on every robot joint).

## Next (the creator): eyes + smell together
After this study: Snake with both the 8 ray eyes and the nose (and the joint sense), to see whether Bob combines two
senses, and whether smell helps when the eyes cannot see (an apple hidden behind his body).

## Questions for the council (round 1)
1. Smell as `1 / (1 + d)` summed over apples, at one point: fair and learnable, or should it fall off faster?
2. Is the moving-source SMELL-SHAM a fair control?
3. 10 joints plus length: a sensible fixed-size joint sense for a body that grows?
4. Anything that would make a positive result misleading?
