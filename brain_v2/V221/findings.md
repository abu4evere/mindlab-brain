# V2-21 findings: the mind reader — seeing Bob's goals from the inside (13 Dec 2026)

**Status: final, 13 Dec 2026. The blind recompute matches** (`recompute_v221_blind.md`: a fresh session that never saw `analyse_v221.py`; every number and verdict the same, interval ends within 0.005 under two bootstrap seeds). Plan: `questions.md` (frozen 12 Dec
2026, tag V221-frozen, the creator's "yes go ahead freeze it and start"); round-table `roundtable_v221_2026-12-12.md`;
notes `amendment.md` (A1). Numbers: `output/analysis.md` (the frozen `analyse_v221.py`, committed before data).
Runs: the creator's PC (seeds 1-4, Windows) and Oracle (seeds 5-16, Linux); 128 jobs, 0 failures; 6,400 lives, 1.5
million readings (`output/read.tar.gz`).

## The question
The creator: "it's hard to tell if something is his own goal by looking from outside, so we gotta find a way to see
inside too". Bob's wanting map splits exactly into a base pull no feeling switches on (W0, split by sign into
attraction W0+ and constraint W0-) and one piece per feeling. V2-21 read it while saved brains lived, and re-ran the
planner with one change at a time to see what moves him.

## Answer in one line
**The reader works, and it confirms V2-17 from the inside: when Bob prepares for winter, it is the felt hunger from his
slow memory that pulls him to food. No own-goal candidate was found**: Bob's feeling-free pull is a gentle,
frontier-chasing attraction that survives when he is full, but it does not move him more than random noise of the same
size, and in the V2-17 learners it looks like stored curiosity.

## 1. The reader works (positive control)
Zeroing the hunger piece when Bob is hungry lowers his chance of stepping towards food, in every brain: FROZEN +0.432
[+0.331, +0.527] (n 15), FREE +0.600 [+0.539, +0.659], ANTIC2 +0.528 [+0.473, +0.587], ANTIC2R +0.468 [+0.417, +0.516].
**PASS** (expected 95%).

## 2. V2-17 seen from the inside (Q1)
- **Q1a, the hunger share of the pull at food cells, late autumn minus calm:** ANTIC2R − FROZEN **+0.357 [+0.335,
  +0.379]** (16 seeds): **YES** (expected 70%). ANTIC2R's own rise +0.370, ANTIC2 +0.359; FROZEN +0.013 [−0.001,
  +0.027] and FREE −0.015: in the brains without the memory, hunger's share does not rise in autumn.
- **Q1b, the cause:** on autumn steps where his body is not yet hungry (s = 0) but the memory is (h > 0), unplugging the
  memory in the planner lowers his food-ward probability by **0.122 [0.116, 0.128]**, and by **+0.092 [+0.087, +0.096]
  more than an equal-sized random change** to his wanting map (about 4,000-5,800 such steps per seed): **YES** (expected
  60%). Switching every feeling off lowers it by 0.083.
- Reading: the winter preparation found from outside in V2-17 is carried, inside, by exactly the piece we believed:
  the remembered, felt hunger, before the body is hungry.

## 3. Is anything his own? (Q2) — no own-goal candidate
| brain | C1 moves him (vs random) | C2 outlives the need | need share | curious share | cos(W0+, Wc+) | C2, c = 0 | C2, c = 1 | label |
|---|---|---|---|---|---|---|---|---|
| FROZEN | −0.361 [−0.546, −0.211] | **+0.127 [+0.035, +0.237]** | 0.097 | 0.947 | 0.333 | +0.195 | +0.131 | not a candidate |
| FREE | −0.275 [−0.306, −0.242] | **+0.180 [+0.080, +0.288]** | 0.071 | 0.946 | 0.475 | +0.346 | +0.163 | not a candidate |
| ANTIC2 | −0.181 [−0.212, −0.147] | +0.083 [−0.054, +0.223] | 0.087 | 0.939 | 0.504 | +0.180 | +0.073 (n.s.) | cached curiosity prior |
| ANTIC2R | −0.175 [−0.210, −0.139] | +0.052 [−0.081, +0.187] | 0.085 | 0.938 | 0.503 | +0.273 | +0.040 (n.s.) | cached curiosity prior |

(16 seeds each; worlds W and HOME pooled; 1,200-2,500 sated readings per brain and world.)
- **C3 (not a need site) passes everywhere:** under 10% of the pull's targets are food, shelter or next to them. Bob
  has no hidden "food is good" habit in his base pull.
- **The pull is curiosity-like:** about 94% of its targets are next to unseen cells or among the stalest places, and it
  works through the ring weights (secondary: removing the ring part when sated lowers target-ward moves by 0.19-0.25 in
  every brain; the centre part does nothing or the opposite).
- **In the untrained brain and plain learning (FROZEN, FREE) the pull outlives the need (C2 passes)**, and it is not
  just the curiosity feeling: it holds with curiosity clamped off and full (c = 0 and c = 1), and its filter is not
  aligned with curiosity's (cos 0.33 and 0.48, below 0.5). These two pass C2, C3 and C4.
- **But C1 fails in every brain:** removing this pull changes his choices *less* than an equally sized random change
  to his wanting map (KL difference −0.18 to −0.36). By the frozen criteria, a pull that moves him less than noise of
  its size is not a goal.
- **In the V2-17 learners (ANTIC2, ANTIC2R) the pull is weaker and closer to curiosity** (cos 0.50; C2 not significant,
  and not significant with curiosity full): labelled **cached curiosity prior**.
- Expected before data: C1 70% (no), C2 55% (yes in two brains), an own-goal candidate in any brain 15% (no).

## What it means for Bob (the assistant's reading)
- **Looking inside works**, and it can check a claim made from the outside: V2-17's "Bob prepares for tomorrow" is
  carried by the felt memory of hunger, not by something else that happened to correlate.
- **The nearest thing to "his own" is a quiet pull to the edge of the known**, present since before any of these
  learners (it is in BEST), surviving when every need is met and not explained by his curiosity feeling. It is real
  and it steers him a little, but it is too gentle to count as a goal, and learning to prepare for winter made it
  weaker and more like curiosity. In GPT's three levels: structural independence yes (in FROZEN and FREE), causal
  independence only partly (C2 yes, C1 no), functional autonomy untested.
- **What would grow an own goal?** Not more of the same learning: here learning with the hunger memory shrank the
  feeling-free pull. A test of the creator's question ("a habit that began serving a drive becomes his own") needs a
  world where a pull can grow strong and then be tested at a cost or after it stops paying (outcome devaluation, the
  later study the council named).

## Limits
C1's control (an L2-matched random change, spatially permuted over open cells) is a strict bar: a smooth, spread-out
pull can lose to a concentrated random change of the same size (named, not changed after seeing the data; the smoke
run on pilot lands had shown the same sign, A1.2). The detour secondary was undefined in every brain (the "straight
move blocked" condition never occurred under the walking-distance definition). Read-only frozen brains; 16 seeds; the
PC (Windows) and Oracle (Linux) split by seed.

## Blind recompute (appended)
`recompute_v221_blind.md` agrees on every number and verdict (positive control pass in all four brains; Q1a +0.357;
Q1b +0.092; C1 fails everywhere; C2 passes in FROZEN and FREE only; labels identical). Its notes, added here:
(1) FROZEN's positive control rests on 15 seeds and only 71 readings, because hunger above 0.5 is rare for the
untrained brain at the sampled steps; (2) the ANTIC brains' cosines (0.504, 0.503) sit just above the 0.5 line; no
verdict depends on it (C1, C2 and the clamp-to-1 test fail anyway), it could only change their label text to "not a
candidate"; (3) FROZEN's C2 lower end (+0.035) is the closest margin. Findings final.
