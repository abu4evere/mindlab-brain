# Brains that can grow from parent to child (v1, 27 Dec 2026)

**Status: the way of passing on is built and tested; look 71 is done (result near the end).** A look is a hint, no test.

## The first parent
The creator's yes, 27 Dec, about 23:36: "yes make him the first parent". It is "told small" (`one_bob_looks_v1.md`): the main Bob plus the rule for his ears. He did not pass the check for "the one Bob" (a little hungrier in Button World, a few more bad bites); the creator knew that. **The main Bob stays HERE, nothing in him changes.**

## What a child gets
Only how the parent's brain is **built**, four numbers (`portable/studies/growing/build.py`):

| | first parent | |
|---|---|---|
| cells | 24 | how many numbers his picture of the moment has; more cells, more wires (6,777 in the shared core with 24) |
| memory | 5,000 | how many moments he can keep |
| speed | 1 | how far one mistake moves him |
| curious | 1 | how strongly learning progress pulls him |

Each is moved a little by dice, as often up as down. **What the parent knows is not passed on**, no smell, no place, no habit. Every child is born knowing nothing. None of the four numbers is about food, places or others.

**What we write in, said plainly:** that these four can change and no others; the dice; the price of a brain. Everything else in him is the same for all.

## What a brain costs
By the creator's words, "Larger brains should also cost energy." We do not pick one price: several stand side by side, zero among them. The first parent always costs what a step costs now, so the land stays as hard as it was. At price 0.2 a brain twice as big makes him hungry 20% faster, one half as big 10% slower. Size is half wires, half memory. That half and half is our choice, not nature's.

## Look 71: does it matter at all how he is built? (written 27 Dec, 23:40, before its first Bob)
**Why first:** brains can grow over generations only if a Bob with a better brain has more children *here*. If it makes no difference, brains would still get bigger or smaller, by luck alone, and we could fool ourselves with it. Hundreds of generations take days, this look takes less than an hour.

**How:** the land of look 70 (62 x 62 cells, 48 first ones). Every first one is built differently by dice, all four numbers at once, two of three between 0.6 and 1.6 times the first parent's. 24 new lands (100-123), 8,000 steps, each at price 0 and at price 0.2 with the same first ones. Children are born as always and share the food, but **only the first ones are counted**: 1,152 at each price, and none is another's child.

`slope.py run 6 100 124 8000`, `slope.py show 100 124`.

**Counted:** how many steps he lived (8,000 for who is still alive) against his four numbers together, every land with a middle of its own; what a doubling does, 99 of 100 intervals over lands. Beside it the number of children.
**"It matters"** only if the interval for the steps lived leaves out zero. **Beside it a fifth number that nobody ever reads:** if that one is clear, the count is broken and nothing holds.

**Guesses, price 0:** more cells, longer life: 15% (shorter: 10%). Longer memory, longer life: 15% (shorter: 10%; most starve before they have 5,000 moments, so much memory cannot help them). Faster learning, longer life: 45% (shorter: 10%), because most first ones starve before they know which smell is good. More curious: longer 20%, shorter 25%. At least one of cells and memory clear upwards: 25%. The fifth number clear: 1%. At price 0.2, cells or memory clearly *down*: 35%.

**What comes after:**
- **Cells or memory pay:** the long look, children with small changes for many generations, prices side by side, and beside it lands where a child gets the build of somebody taken by lot (there only luck is left). At the end late Bobs and first parents are put as newborns into the same new lands.
- **Only speed or curiosity matter:** the same long look, but then we do not call it a growing brain.
- **Nothing matters:** then this land does not ask for a better brain, and no number of generations would change that. It would be the land that has to ask more of him, and that is talked over with the creator first. The brain is not changed to get another answer.

**Order of the next steps** (the creator, 27 Dec, about 23:52: "ok i like your way"; nothing above is changed by it): size first; if size matters, then also which part is connected to which may change from parent to child; a sound that means nothing comes later, when a people survives.

## Look 71, the result (written 28 Dec 2026, 01:06)
24 lands, 1,152 first ones at each price, all done, none left out. Output: `look71_out.txt`. Counted a second time with separate code (`recount71.py`): the same slopes. That code also asks how often dice alone would do as much, by shuffling the lives inside each land.

| what a doubling does to the steps lived | price 0 | by dice alone | price 0.2 | by dice alone |
|---|---|---|---|---|
| cells | **+201 [16, 373]** | 2 in 100 | **-289 [-514, -103]** | under 1 in 1,000 |
| memory | +153 [-28, 354] | 8 in 100 | **-427 [-565, -293]** | under 1 in 1,000 |
| speed | **+183 [11, 357]** | 4 in 100 | **+472 [205, 736]** | under 1 in 1,000 |
| curious | -122 [-317, 92] | 16 in 100 | -105 [-304, 80] | 21 in 100 |
| nothing (nobody reads it) | +36 [-134, 183] | 68 in 100 | -143 [-358, 77] | 9 in 100 |

They lived 2,242 steps on average without a price and 2,115 with it (half of them under 1,222 and 1,128). 9% had a child at either price.

- **By the rule written before, it matters:** the fifth number is not clear at either price, and cells are clear at price 0. So the branch "cells or memory pay" is the one the plan names.
- **But only just.** The lower end is 16 steps from nothing, four numbers were looked at, and the second way of asking gives 2 in 100, not under 1. I would not lean on it.
- **More children: not seen.** Cells +0.03 [-0.02, 0.08], memory +0.04 [-0.01, 0.08] for a doubling at price 0. Brains grow over generations through children, not through steps lived. At price 0.2 more memory means *fewer* children (-0.06 [-0.10, -0.02]).
- **The price decides at 0.2.** There a bigger brain shortens his life, both cells and memory. That is partly how we built it: the price makes him hungry faster.
- **Faster learning lengthens his life at both prices,** but at price 0 he has fewer children with it (-0.06 [-0.16, -0.00]), not at 0.2 (+0.03 [-0.01, 0.07]). I have no explanation.
- **Guesses:** cells up at price 0 (I gave 15%), at least one of cells and memory clear upwards (25%): came, against my guess. Speed up (45%): came. The fifth number clear (1%): no. Cells or memory down at 0.2 (35%): came, both.

**What may be said:** "In this land a Bob with more cells may live a little longer if they cost nothing. If they cost something, smaller Bobs live longer." **Not:** "brains will grow here."
**Next by the plan:** the long look over many generations, with children built by lot beside it. It takes the PC for long, so it waits until it is settled whether the paper's test goes first. *(28 Dec, 14:03: the creator wants this now. Plan: `long_look_v1.md`.)*

## Prior work
Nothing here is claimed as new. Networks that change size over generations, with and without a price: Heesom-Green, Shock & Nitschke 2025. Learning speed and other settings passed on and changed by dice are old in evolutionary computing. The control by lot is the idea of Yaeger, Griffith & Sporns 2008 (selection switched off). How much of each was read: `growing_bobs_sketch_v1.md`.
