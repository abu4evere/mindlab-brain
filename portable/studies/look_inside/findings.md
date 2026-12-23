# Findings: does Bob's own brain come to mark a wall as bad? (a look inside, 22 Dec 2026)

**Plan, probe and analysis:** `plan.md`, `look_inside.py`, `analyse_look.py`, committed before any run (`7c3dba1d`).
**The missing control:** `control.md`, `control.py`, committed before its runs (`2cd6bfba`), after the first results.
**Runs:** 32 exact reruns (16 with eyes, 16 without) on this PC, twice: 19:55-20:07 and 20:13-20:25 EST; 32 of 32 equal
the saved runs step for step both times. Read-only. Not a frozen study. *After the data* = not planned.
**Blind check:** `recompute_blind.py`, `recompute_control_blind.py` by a fresh subagent with its own code: every number matches, and its own probe
matches the raw files to rounding in 12 of 12 looks.

## Answer: yes, on his own, in both bodies. Nobody told him walls are bad, and he has no pain sense
**The first version of this result had a hole.** `plan.md` asked "does going into the wall look worse than turning?" but
never asked the same with the wall far away. The blind check found it. Part of the first gap was a dislike of going
straight in general, mostly in the Bobs without eyes. The numbers that count are the **wall part**: the gap at the wall
minus the same gap with the wall far.

| the same made-up wall, shown to every Bob | with eyes (after 40 lives) | without eyes (after 60 lives) |
|---|---|---|
| gap at the wall (the first result) | +8.6 [+7.8, +9.4] | +5.5 [+4.0, +6.9] |
| the same gap, wall far (the control) | +0.4 [-0.2, +1.2] | +1.7 [+0.3, +3.2] |
| **the act, wall part** | **+8.2 [+7.3, +9.0]** | **+3.8 [+2.8, +4.9]** |
| growth of the wall part since birth | +8.0 [+7.0, +9.0] | +3.9 [+3.0, +5.0] |
| **the place:** how much worse 1 cell from the wall looks than far away | **+1.08 [+0.80, +1.36]** | **+0.90 [+0.64, +1.16]** |
| growth of the place since birth | +1.10 [+0.82, +1.40] | +0.89 [+0.61, +1.15] |
| his planner goes straight: at the wall / wall far (last look) | 0% / 41% | 0% / 25% |
| the same at birth | 33% / 30% | 44% / 47% |
| reading by the rules | the wall itself | the wall itself |

For scale: a full hunger jump is worth about 10 on the same scale; a real crash here costs hunger +0.67, and he now
guesses +0.76 (eyes) and +0.59 (no eyes). At birth he guessed about 0.

- **The place result always had its control** and is unchanged. It is strongest next to the wall and fades with distance
  (eyes: 1.08, 0.42, 0.19 at 1, 2, 3 cells).
- **Without eyes, this is what "heat" came to mean.** In that walk the heat is the only sense that changes. The far case
  is not "no wall near": heat reports the nearest wall in any direction, 3-4 cells away there. So the wall part without
  eyes means "heat at its highest" against "medium heat". There he also expects harm from a safe straight step (hunger
  +0.22 [+0.14, +0.32], true +0.005).
- **With the wall far he shows no preference for straight:** 41% and 25% are both compatible with picking one move in three.

## After the data
- **How fast.** The wall part is first above 2 after a median of 3 lives and 2 wall crashes with eyes, 4 lives and 3.5
  crashes without. All 32 Bobs get there.
  **But it wobbles without eyes:** 10 of 16 are at 2 or less again at some later look (4 at the last), against 3 of 16 with
  eyes. So "learned after 3-4 crashes" is not a fair summary for that body: it comes, and in many Bobs it partly goes. One
  Bob with eyes (203) passed 2 before any wall crash; what drove that was not looked into. (The first version said 1.5 crashes for both; that was without the control.)
- **It shows in what he does, with eyes:** wall crashes per 1,000 steps fall from 6.6 (lives 1-5) to 1.9 (last 20 lives).
- **Without eyes he knows but can hardly use it:** 7.8 to 5.9. Heat says "near a wall", never which side.
- **Does it last?** The wall part is larger at the last look than after life 5 in both bodies: +4.4 [+3.1, +5.7] and +1.3
  [+0.0, +2.7] (only just).
- **The same wall means different things to different Bobs:** the wall part runs from 5.2 to 10.4 with eyes and from 1.0
  to 9.5 without. It is above 0 in all 32. **The number of crashes does not explain it** (rank correlation +0.20, p 0.46;
  -0.46, p 0.07; ties averaged, from the blind check). What does is not known: other parts of their pasts, or where their brains started.

## Against the guesses
First look: act, eyes 80% (yes); act, no eyes 35% (yes: too low); place, eyes 55% (yes); place, no eyes 45% (yes).
Control: wall part, eyes 85% (yes), no eyes 75% (yes); far gap clearly above 0, eyes 60% (no), no eyes 75% (yes).

## What it means for the "bad memory" idea
Its first question, "can he learn danger by himself, fast?", is answered for walls: he already does, in a few crashes, in
two bodies. Still open: does it last through long good times, does it move to a new body, and does he learn it for rarer
or slower dangers (his own body, slow poison)? A bad memory needs a problem it would solve, and walls are not it.

## Limits
A made-up walk with no apples, one hunger level, curiosity left out; one kind of danger; 16 Bobs per body. He still
crashes in real play (15.6 wall deaths in 40 lives with eyes, 40.1 in 60 without): the made-up walk is not the situation
that kills him. "Looks bad" means a lower number in his brain. It says nothing about whether he feels it.
