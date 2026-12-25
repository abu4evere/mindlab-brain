# Is it Bob's own work? (25 Dec 2026)

**Why:** the creator, 25 Dec, before the next test: "first double check all brain works so far make sure we have not give anything make sure its pure brain Bob's own work not ours make sure results are not scripted".
The audit before this one: `AUDIT_meanings_2026-12-18.md` (the old worm Bob; it found a scripted parent, reflexes that knew where food was, and more; none of that code is in today's Bob).

**Scope:** the Bob in use since 19 Dec (`portable/`): his brain, the engine in C++, all the changes made to it for the looks of 24 and 25 Dec, the worlds, the exams. The program of the check: `portable/studies/own_work/own_work.py`; what would count as "given" was written into it before the first run (f067089b, 11:41).

## 1. What was read in the code
- **What crosses from the world into his brain:** a row of numbers without names (senses), his hunger, and how many moves he has. No word for food, wall, house, apple, button or lamp stands in the brain's code (searched by program and by eye). The exam looks at which food he bit only to count points; that never goes back to him.
- **Who picks his moves:** in every world and look only his own imagination: he tries each move in his head, three steps deep, and takes the one he expects to feel best. No reflex, no teacher, no forced move. (Exception, on purpose: the "shown life" looks of 23 Dec, where he had to go through a written-down life. They are named so.)
- **Which food is good** changes from Bob to Bob (half of them X, half Y), and so do the walls.
- **The exam** is taken by a copy of him that cannot learn, in rooms he has never been in, each room twice with the two foods exchanged. Always going to one side or to the nearest food gives 0.

## 2. The whole list of what IS built in
**Body and world (ours):** hunger rises with time; a good bite lowers it, a bad one raises it; a crash in Snake shows as hunger at its worst. His eyes hand him walls, food X and food Y on separate wires: he need not learn to tell them apart, only what they mean.
**Every Bob (ours):** less hunger feels good; curiosity (a pull to what he is getting better at); how a connection learns; a memory of 5,000 moments, in which moments that touched his hunger are relived more often; imagination three steps deep; 200 fly's cells wired by dice; the sizes of all this. His first connections are thrown by dice.
**Only the newest Bob, looks 22 to 28 ("separate", "alone", "alone, clear"):** a hand-made part that keeps his rules apart. WE wrote:
- when a rule that once worked has been wrong four times more often than right (two times in a place where it never held), set a second one beside it;
- a place is what the view looks like on average, and a view further than 1.2 away is a new place;
- take the rule that was right in at least three of five of the last bites in this place;
- when the second rule is born, his senses stop learning; when another rule takes over, his head is emptied.
About ten numbers in it were set by us, on other old Bobs, in this one little world.

## 3. The trials
**A. Bob on trial** (3,000 steps at home, then the exam at home; 100 = always the good food first, 0 = chance)

| | the newest Bob | today's Bob |
|---|---|---|
| normal life (24 old Bobs) | 80 [75, 85] | 81 [76, 85] |
| his 32 senses and 3 moves shuffled by dice | 75 [68, 81] | 75 [68, 82] |
| shuffled minus normal | -5 [-13, 4], not clear | -6 [-14, 2], not clear |
| **lying hunger**: how a bite feels is thrown by dice | 9 [-0, 19] | 8 [-2, 20] |
| newborn, before any life | -8 [-13, -2] | the same |
| random moves | -1 [-8, 6] | |

Lying hunger and newborn passed the rule and still were not clean (9 and -8 with 24 Bobs). So, planned before it ran (8f9e5229), the same with other old Bobs: **lying hunger 0.5 [-4.1, 5.2] (96 Bobs), newborn 1.5 [-0.7, 3.7] (264 Bobs).** Both are chance. The first two numbers were luck of a small group.

So: at birth he knows nothing about the foods; when his own hunger lies to him he learns nothing, although everything we built is there; and nothing in the code knows which wire is food or which move is ahead.
- He is as good when X is the good food (79) as when Y is (81), the same 20,000 steps later (49 and 51).
- The scorer is told that nothing comes after death. In all these lives that never said more than his own hunger did (0 steps of 0.4 million).

**B. Lived again, with a walled-off brain.** 55 lives of looks 22 to 28b, drawn by lot (28 of looks 22 to 24, 10 of look 25, 9 of look 26 with Snake and Button World, 8 of looks 28 and 28b; not look 27 and not the smell and hearing looks; `own_work_out.txt`). His brain got a body of which it can read only three numbers (how many senses, needs and moves), and every door through which we can reach into his brain was walled up. **All 55 came out the same, every number in the file.** So he never looked anything up, and nobody told him anything. The alarms were tried first: they ring. (Only the Bobs who are "told" on purpose kept that one door.)
The first run of this part stopped at the last two lives because of a mistake in the check itself, and had saved nothing; it was repaired and all 55 were lived anew.

**C. The standing tests of the brain** (168, among them: the core never loads a world; a Bob who does not learn does not change): all passed (12:08).

**D. The gaps, filled the same afternoon** (12:36 to 12:41, `portable/studies/own_work/gaps.py`, what counts as given written before the first run: a5992277; counted a second time with separate code, the same)
- *Smell and hearing:* 26 lives, two of every way, lived again with a walled-off brain: **all 26 the same, every number.**
- *Snake on trial*, 24 practice Bobs, apples a life in the exam:

| | today's Bob | the newest Bob |
|---|---|---|
| as he is, after 40 lives of school | 5.2 [3.7, 6.7] | 5.0 [3.6, 6.5] |
| his 24 senses and 3 moves shuffled by dice | 4.6 [3.2, 6.2] | 4.6 [3.1, 6.3] |
| **lying hunger** (an apple feels good or bad by dice, a crash feels like nothing) | 0.2 [0.1, 0.3] | 0.2 [0.1, 0.3] |
| newborn | 0.2 [0.2, 0.3] | the same |
| random moves | 0.3 [0.3, 0.4] | |

  With a lying hunger he eats as little as on the day he was born, and less than random moves. So in Snake too all he can do comes from his own hunger. Shuffled minus normal is -0.6 [-2.4, 1.1]: not clearly worse, but 24 Bobs differ so much in Snake that a loss of up to 2 apples could hide in it.
- *Button World:* no trial possible. Random presses survive every life there, so no score can tell who learned; and the buttons are dealt anew in every life.

## 4. What this means
- **Not scripted.** What he knows (which food is good, in which place, what his senses and moves mean) comes from his own hunger and his own life. Without them the score is 0.
- **Not everything is his.** The part that notices "this rule fails", makes a second rule and picks a rule by the look of the place was written by us, with numbers set by us. The two Bobs differ in nothing else, so without this part the newest Bob would have 1 and not 50 after 20,000 steps away (measured by what is left in the wires, look 28c: 13 and not 61; with an empty head, look 28d: 12 and not 55). The content of the rules is his; keeping them apart is ours. In a brain made by evolution such a part would be inborn, but Bob did not grow it.
- So the right words are: "nobody tells him that he moved". Not: "he found out by himself how to keep two rules". This also holds for the words "by himself" and "on his own" in `design/portable_brain/wrong_rule_looks_v1.md`.
- The brain's first design (`design/portable_brain/design.md`, principle 3) says only two things are built in: the feelings of the body and curiosity. For the newest Bob that is no longer true. If he is ever taken as the main Bob, that list must grow, on the website too. (Nothing about him is on the website yet.)
- His eyes do some of the work: they hand him X and Y on separate wires.
- The old worm Bob had real help (scripted parent, reflexes that knew the food). His results do not count as Bob's own; Paper 1 names this as a limit, the website tells it.

**Not covered:** Button World (see D). The big forgetting test on Azure is checked on its own when it ends.
