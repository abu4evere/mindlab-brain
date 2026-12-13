# V2-22 findings: can Bob's own little pull grow into a goal? (13 Dec 2026)

**Status: final.** The blind recompute matches every number and verdict (`recompute_v222_blind.md`; it never saw
`analyse_v222.py`). Plan: `questions.md` (frozen 13 Dec, tag V222-frozen, the creator's "yes go ahead freeze it and
start"); round-table `roundtable_v222_2026-12-13.md`; notes `amendment.md` (A1 before data; A2 corrects the machine
record). Numbers: `output/analysis.md` (the frozen `analyse_v222.py`, committed before data). Runs: Oracle (seeds 1-10),
Google (12-16), the creator's PC (11); 48 jobs, 0 failures; 192 frozen test files.

## The question
V2-21 found Bob's nearest thing to a goal of his own: a quiet, feeling-free pull to the edge of the known, too weak to
count. If going to the edge pays for a while (food appears where nobody has looked for long), does the pull grow, and
does it outlive its pay at home (extinction)?

## Answer in one line
**No, and earlier than the question: the pull never grew.** Making the edge pay for 500,000 steps did not make Bob more
drawn to the edge than the same extra food at random places, so there was nothing to outlive its pay.

## 1. Primary: no retained preference
Sated frontier-ward probability at B250, EDGE − RANDOM-FOOD: **+0.017 [−0.021, +0.052]** (9+/7− of 16): **not
retained** (expected 30%). Adjusted for phase-B exposure: +0.017 [−0.013, +0.046], same verdict.

## 2. The ladder: nothing acquired
| checkpoint | frontier pull, EDGE − RANDOM-FOOD | EDGE − HOME | RANDOM-FOOD − HOME |
|---|---|---|---|
| A500 (end of pay) | **−0.036 [−0.074, +0.005]** (3+/13−) | −0.002 [−0.033, +0.029] | +0.034 [−0.002, +0.066] |
| B50 | −0.023 [−0.057, +0.010] | +0.001 | +0.024 |
| B150 | −0.009 [−0.056, +0.033] | −0.045 | −0.036 [−0.070, −0.003] |
| B250 | +0.017 [−0.021, +0.052] | −0.036 | −0.053 [−0.106, −0.006] |
- **Acquired (expected 65%): no.** At the end of the paying phase EDGE Bob leans, if anything, slightly *less* to the
  edge than RANDOM-FOOD Bob.
- **Cost (expected 20%) and flexible (expected 25%): no difference** at any checkpoint (all intervals span zero).
- **Inside (V2-21's reader and the weights):** no difference in the W0+ removal effect (C2), the matched-noise test
  (C1) or the sizes of the W0+ ring, Wc or Ws; the only interval clear of zero is Ws at A500, −0.003, a tiny drop in EDGE.

## 3. What happened instead (descriptive, after the frozen analysis)
- **Learning moved Bob's brain the same way in every arm.** Relative change of each part from BEST by A500 (mean over 16
  seeds; EDGE / RANDOM-FOOD / HOME): W0 0.113 / 0.113 / 0.111; Wc 0.074 / 0.074 / 0.073; Ws 0.009 / 0.008 / 0.012;
  the biggest changes were in the action biases bo (0.19) and the critic (wv 0.20-0.26, bv 0.53), equally in all arms.
  The paying edge left no mark of its own.
- **Bob ate less of the edge food** (45.6% of items) than of the random food (58.2%), and the RANDOM-FOOD arm ate ~880
  more meals in phase A: edge food was harder to reach, so the contingency rewarded him less, not more.
- **Very little extinction took place:** only about 84 sated entries onto frontier cells in 250k steps of phase B, the
  same in every arm, and the TD error on those steps was positive (+0.06), not the negative surprise extinction needs.
- A likely reason (a reading, untested): in Bob's world an item becomes visible food on his map as soon as it is in
  view, and he already goes to food he sees, so the reward credits "go to seen food", which he already does; nothing in
  the learning rule pushes credit onto "go where nobody looked". Edge items expire before he finds most of them.

## What it means for Bob (the assistant's reading)
- **A small brain with this learning rule does not turn a useful habit into a stronger pull by itself.** V2-22 could
  not test Allport's question (does a pull outlive its pay?), because the first step, growing the pull, did not happen.
- The seed of "his own goal" found in V2-21 is real but **not grown by reward**: it was there in BEST before these
  studies and stays about the same size whatever the world pays. Growing it may need something the brain lacks: a
  learning rule that credits *where he looked* (exploration credit), memory of where food used to be, or a slower,
  habit-like system that strengthens what is repeated (Miller, Shenhav and Ludvig's "habits without values"; see
  `D:\acl\docs\research\own_goals_and_habits_2026-12-13.md`).
- The council's caution held: storage, cost and flexibility all came out "no difference", which is consistent and
  informative, not noise in one measure.

## Limits
One law (food where nobody looked) and one amount; 500k steps of pay; frozen-brain tests with ~70 sated readings per
brain (noisy per seed); extinction was weak (few unrewarded edge visits), so retention was barely challenged; 16 seeds;
three machines (Oracle and Google Linux, the PC Windows), each seed's arms on one machine.
