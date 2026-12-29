# What does Bob do when he stays full for a long time? (written 29 Dec 2026, 03:00, before the first life; a look, no test; done 06:36, see the end)

**Why.** `when_full_v1.md`: a full Bob lives almost like a hungry one, but after 15 steps he is on the way to hunger again, and his plans look ahead. Perhaps he is never free long enough. The creator, asked for a copy of the land where he stays full: "yes make the copy where Bob stays full".

**This is a copy.** The growing land keeps its laws, Bob is the first parent as always.

## The copy
16 new lands (800 to 815), 48 first ones each, dice 5,000,000 + 10,000 x land + name. For 2,000 steps everything is as in the growing land (checked: the same lives as there, and the same in all arms). Then comes **the turn**, and 3,000 steps more. No children are born after the turn, in any arm.
| arm | after the turn |
|---|---|
| **goes on** | nothing else changes. Winter comes; many die |
| **freed** | a step costs no hunger any more, and bad fruit does no harm. He still has to eat himself full once; then he stays full. His hunger is not simply set to 0, because he would take that for the work of his last move |
| **silent** | freed, and his curiosity is switched off as well. Neither pull is left; what remains is habit |
| **dice** | the freed bodies at the same places, moved by dice |
| **never** | the freed bodies at the same places, each with the brain of a newborn who never learns |

A Bob whose hunger lies makes no sense here: there is no hunger.

## What is read
The last 1,000 steps, only Bobs who are at hunger 0 through all of them; always the same Bob in two arms, then means over lands, 99 of 100.
Curiosity decides (asked every 5th step); different cells he stands on; steps in a small loop (the same places and headings again within 12 steps); pushes in vain; eats good; takes, buries, digs; others within 3 cells; goes straight on; comes back to his place (the 5 x 5 cells where he was most in the 1,000 steps before; how often he returns there from more than 3 cells away, minus the same for other places on his way).

## The words, before
- **"Free, he does more (or less) of it":** freed minus goes on is clear.
- **"His curiosity does it":** and freed minus silent is clear on the same side.
- **"Neither pull asks for it":** freed and silent are both clear against goes on, against dice and against never, all on the same side. Never said of curiosity, small loops and pushing in vain. This would be the first place to search for something of his own. It could still be only an old habit from his hungry time.
- **"He falls into empty loops":** more small loops than goes on, clear, and 20 or more of 100 steps.
- **Not readable** (and this time looked up first, in the 12 lands of the last look: of 48 about 22 live at step 2,000 and about 4 at step 5,000): fewer than 40 pairs with goes on, or fewer than 10 lands with a pair. Then only the comparison with his own last 1,000 steps before the turn is left, and it is a hint of a hint, because he is older after it.
- Known before: those who go on to the end are the strongest ones, so the pairs speak about strong Bobs.

## My guesses, before
| | |
|---|---|
| He falls into empty loops | 55% |
| Curiosity decides 25 or more of 100 steps when he is free for long (4 when just full) | 60% |
| Free, he stands on more different cells | 40% |
| He eats less when free | 60% |
| Free, he is more with others | 10% |
| He comes back to a place of his own more | 25% |
| "Neither pull asks for it" is said of any line | 12% |

To the creator I said: he mostly wanders.

Script: `portable/studies/reach/free.py`; output `portable/output/free/` (local).

## What came out (29 Dec, 06:36)
`portable/studies/reach/free_out.txt`; all 16 lands, 91 pairs with "goes on" in 16 lands: readable. Counted a second time with code written and committed before any result was read (`free_second.py`, ae17ec4a2): the same, and the same words.
Of 325 freed Bobs 324 were full through the whole last 1,000 steps (full for good after 62 steps, the middle one).

| Last 1,000 steps, of 100 steps | goes on | freed | silent | dice | never learns |
|---|---|---|---|---|---|
| curiosity decides | 4.0 | 6.3 | 0 | 0 | 0 |
| different cells (of 1,000 steps) | 387 | 295 | 291 | 384 | 46 |
| in a small loop | 28.6 | 40.5 | 41.1 | 26.5 | 91.3 |
| pushes in vain | 3.7 | 5.7 | 6.3 | 3.0 | 28.4 |
| eats good | 3.2 | 1.3 | 1.2 | 1.3 | 0.3 |
| takes / buries / digs | .36/.36/.26 | .34/.34/.26 | .26/.25/.20 | .53/.53/.37 | .02/.02/.01 |
| others within 3 cells | 2.8 | 12.8 | 14.2 | 13.0 | 27.3 |
| goes straight on | 24.2 | 26.4 | 27.7 | 25.1 | 33.8 |
| comes back to his place (more than to others) | -0.04 | 0.11 | -0.03 | 0.06 | -0.13 |

**The words**
- **"Free, he does more of it":** curiosity decides (+2.3 [+1.8, +2.8], of itself his curiosity's doing), small loops (+11.3 [+7.4, +15.5]), others near (+9.8 [+7.7, +11.7]). **"Free, he does less":** different cells (-89 [-121, -53]), eats good (-1.9 [-2.2, -1.6]), takes and buries (-0.08 each, just clear).
- **"Neither pull asks for it": said of nothing.**
- **"He falls into empty loops": yes** by the line as written (more than goes on, clear, and 20 or more of 100).

**Two of these words say less than they sound**
- *Others near:* where he goes on, most of the others die in the winter; where he is freed, all live on. Against dice in the same full land there is nothing (-0.2 [-1.9, +1.2]). So he does not seek them.
- *Loops:* I set the line at 20 without looking at what dice do, and dice alone reach 26. What is his own is the rest, 14 of 100 more than dice (+14.0 [+11.5, +16.4]).

**What he does, said plainly.** When he needs nothing he eats no more than dice do, seeks nobody, has no place of his own, moves about less than dice and goes round in small circles more. With his curiosity switched off as well he lives the same life but for a little less taking and digging. **When he needs nothing, he wants nothing.** That is the clearest thing yet about what is missing between Bob and a mind with aims of its own.

| My guesses, before | | |
|---|---|---|
| He falls into empty loops | 55% | yes, by a line set too low |
| Curiosity decides 25 or more of 100 | 60% | no, 6 |
| More different cells | 40% | no, fewer |
| Eats less | 60% | yes |
| More with others | 10% | yes by the word, but only because the others are still alive |
| Comes back to a place of his own more | 25% | no |
| "Neither pull asks for it" of any line | 12% | no |
To the creator I said "he mostly wanders". He wanders less than dice do.

**Asked afterwards, so it decides nothing** (`free_after_out.txt`): he does not sink into it slowly; the loops are the same in the first, second and last 1,000 steps (41, 40, 41). It is most Bobs, not a few stuck ones (the middle one 40, one in ten under 18, one in ten over 66). In all three stretches curiosity decides 5 to 6 of 100 steps.

**Limits.** One kind of Bob, one land, 3,000 steps. Those who live to be compared with "goes on" are the strong ones. Curiosity here means progress in learning; that it is quiet does not say there is nothing left to learn in this land, only that he feels no progress.

**What comes after** is for the creator: what should a mind have that makes it want something when it needs nothing? Nothing is changed in Bob before that is talked over.
