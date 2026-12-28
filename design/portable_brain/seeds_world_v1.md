# The seeds world, v1

27 December 2026. The creator: "yes go ahead build the seeds world" (21:42). It is the first piece of the growing-Bobs question (`growing_bobs_sketch_v1.md`): Bob must be able to change his world by what he does, and nobody may tell him so. No children, no generations and no bigger brains here. First only: does his world change where he lives, by accident?

Code: `portable/worlds/seeds.py` (14 tests in `portable/tests/test_seeds.py`). Walkers written by us: `portable/studies/growing/walkers.py`. The look: `portable/studies/growing/look68.py`.

## What we write (nature)
One land of 31 x 31 cells that stays when a body dies. Plants, good or bad to eat; only ripe fruits smell. The same laws for both kinds.
1. **Eaten:** the fruit is gone, the next one ripens (400 steps). The seed stays in the belly for 5 to 25 steps, then it falls where the body is.
2. **Sprout:** a seed that falls where nothing grows becomes a plant, the more seldom the more plants stand around. With three around, never. First fruit after 300 steps.
3. **Shade:** every plant around makes a fruit ripen a quarter slower.
4. **Wind:** a ripe fruit nobody eats falls some day (1 in 1,500 steps), its seed lands anywhere.
5. **Age:** a plant lives about 3,000 steps.

His body: nose (six receptors left, six right, smells mixed), touch, hunger, three moves, as in the worm exam. Smells fade faster here (1 / distance squared), because the land is large.

## What nobody writes
That he drops seeds. That plants come from seeds. That a garden is good, or where it is. That he should stay. He gets no reward for any of it, and no sense of it. He is not told that he died.
The word "garden" is ours: in the code there is none.

## The twin world
`dice`: the same land, the same Bob, the same moment, but his seed is carried anywhere. If plants stand thicker around him only because he walks to where plants are, it happens there too. Only what is MORE under `here` comes from his own seeds.
(A world where his seeds are lost is no fair twin: he empties the land and starves. Tried with walkers.)

## How the numbers were chosen, openly
With walkers we wrote, before any Bob. Not by nature alone: they were changed twice so that a garden is POSSIBLE.
- 15 x 15 and 800 steps to ripen: one can live, random moves starve. But one eater's seeds fill the whole land, so no place can differ from another.
- 23 or 31, the rest the same: a full garden of 7 x 7 cells bears 13 good fruits in 1,000 steps, a body needs 14. No garden could feed anybody.
- 31, 400 steps to ripen, wind 1 in 1,500: a full garden bears about 23, the same cells in the wild about 3. **These are the numbers. They are not changed any more for Bob's sake.** If he makes no garden, that is the result.

## What the walkers show (6 lands each, 12,000 steps, last third)
| walker | rule | good plants near him / near any cell | hunger | good bites of 1,000 steps |
|---|---|---|---|---|
| settler: goes back to his place when not hungry | here | 3.8 | 21 | 30 |
| settler | dice | 1.5 | 26 | 20 |
| nose: knows the good smell and just follows it | here | 1.15 | 4 | 169 |
| nose | dice | 1.04 | 1 | 231 |
| random moves | here | 1.1 | 38 | 27 (and 22 bad) |

So a garden is possible and it feeds the one who stays. But the one who wanders eats five times more.
**Four in one land, two settlers and two wanderers:** settlers 27 good bites, hunger 21; wanderers 122, hunger 5. The guess was that the settlers would be hungrier for it; they are not (23 in a land of settlers only). The wanderers sow too, everywhere, and the whole land gets richer. **In this nature staying does not pay more than wandering.** That matters for the children later: selection alone would breed wanderers, not gardeners.

## Look 68: one old Bob alone
24 old Bobs (4120-4143), 21,000 steps, six kinds of life (see the script). The Bob is "told small", the candidate for the one Bob, since he has a nose worth the name; the main Bob beside him. Old Bobs: a hint, not a test.

**What counts** (last third):
1. *He lives there:* good minus bad bites clearly more than random, than the one whose hunger lies, and than the one who never learns.
2. *A garden by accident:* near him / near any cell is clearly higher under `here` than under `dice` (the 95% interval of the difference, Bob by Bob, above 0) AND at least 1.5 under `here`. Clearly higher but below 1.5: "a little thicker where he goes", not a garden. Otherwise: no garden.
3. *It pays:* less hungry under `here` than under `dice`, clearly.

**Guesses (before the first Bob in this world, not even a practice one):**
- He lives there: 90%. Good bites 60, bad 15, hunger 20.
- near / any: 1.2 under `here`, 1.05 under `dice`. Clearly higher under `here`: 60%. A garden (1.5): 10%.
- It pays: 15%. He has no reason to stay anywhere, and seeds thrown wide feed a wanderer better.
- The main Bob: fewer good and more bad bites than "told small" (70%).
- The one whose hunger lies eats bad and good alike; the one who never learns starves more than random moves.

If there is no garden, the next question is the creator's: **what would make him stay in one place, without us telling him to?**

## Prior work
- Unmeant planting is an old thought about how farming began (the "dump heap" idea: Engelbrecht 1916, Anderson 1952) [as told in a review, search summary].
- **Closest model found:** Marriott & Chebib, *Domestication through unintentional selective planting in artificial cereal grains* (sent to *Artificial Life* 2026; github.com/algorithm0r/Domestication) [README read for me]: simulated people carry grain to a shared shelter, eat some and sow the rest again; the PLANTS change over generations without anybody meaning it. Their people follow fixed rules and do not learn.
- Changing one's own surroundings and then living under the change: niche construction (Laland, Odling-Smee, Feldman); as a drive toward more complex creatures in simulations: Taylor 2004 [see `roundtable_growing_bobs_v1_2026-12-27.md`]. Seeds thicker where animals go is ordinary ecology.
- A bird said to grow a garden around its bower by accident (spotted bowerbird): looked for, could not be confirmed; do not cite.
- Not found in two searches: a creature that LEARNS in its life, with nothing told, in such a land. "Not found" is not "new".
