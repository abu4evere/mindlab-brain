# V2-21 draft: the mind reader — seeing Bob's goals from the inside (DRAFT, not frozen)

**Status:** draft, 12 Dec 2026, for the council and the creator. Nothing built, no data. The creator (12 Dec): "i feel
like its hard to tell if something is his own goal by looking from outside so we gotta find a way to see inside too".

## Why
- Every study so far judged Bob from the outside (where he walks, what he eats, whether he survives). Outside behaviour
  cannot tell "a goal of his own" from "a clever way to serve the hunger we gave him" (V2-17's winter preparation is
  the second kind, as far as the outside shows).
- Bob is small enough to read completely. His planner (MoveVINA) builds, every step, a **wanting map** (the reward map
  r over his 15 x 15 remembered land) and from it a **value map** v (30 rounds of value iteration), then picks a move.
- **The wanting map splits exactly, not approximately, into one piece per feeling** (`v215.MoveVINA.plan`):
  r = **W0·x** (a base pull, switched on by no feeling) + **s·Ws·x** (hunger) + **f·Wf·x** (tiredness) + **c·Wc·x**
  (curiosity) + **a·Wa·x** (season sense) + br, where x is the 3 x 3 neighbourhood of the 5 map channels (wall,
  unseen, food, shelter, staleness) at each cell, and each W is 45 learned numbers. In V2-17's arms, hunger s is
  replaced by the felt hunger s_eff = max(s, h) (h from the slow memory).
- So "a pull that no feeling we gave him explains" has a precise inside address: **the W0 piece**. Everything the
  feelings add is the rest.
- An old idea in psychology fits: Allport's "functional autonomy of motives" (1937; known, not reread for this draft):
  a habit that began by serving a drive can become a motive of its own, kept even when the drive is satisfied. That
  gives a testable inside signature for an own goal, one step beyond V2-17.

## Two questions
**Q1 (does the reader work? V2-17 checked from inside).** When ANTIC2R prepares for winter, is it the felt-hunger
piece of his wanting map that pulls him to food in autumn, as we believe from outside?
**Q2 (is anything his own?).** Is there a pull in his wanting map that (a) no feeling switches on, (b) persists
across lands and moments, (c) actually moves him, and (d) stays when the need it once served is fully met?

## Brains and worlds (all saved; read only: **no training, no new brains**)
- Brains: FROZEN (BEST), FREE (V2-15 plain learning), ANTIC2 and ANTIC2R (V2-17), seeds 1-16, as saved.
- Lives: V2-15's world W (warned winters) and home (V2-8's world, reflexes on), 50 new lives per brain and world, new
  land seeds; the reader records, at every step, the five pieces of the wanting map, the value map, the move, the body
  levels and s_eff. Nothing in the reader feeds back into the brain (checked: recorded and unrecorded lives identical).

## Measures (proposed)
**Q1, the reader's check on V2-17:**
- Q1a (share): the **hunger share of the pull at food cells** = mean over food cells in view of s_eff·Ws·x divided by
  the sum of the absolute pieces, in late autumn vs mid summer; ANTIC2R − FROZEN, paired by seed, bootstrap over 16
  seeds. Prediction: higher in autumn for ANTIC2R only.
- Q1b (cause): **planner-only ablation**: replay ANTIC2R's autumn steps with s_eff replaced by s in the planner input
  (the memory unplugged, everything else identical) and count how often the chosen move changes towards food → away.
  Control: the same size of change applied to a feeling chosen at random (Wf or Wc), so "any change changes moves"
  is ruled out. Prediction: the memory-unplugged planner walks to food less often in autumn, the control does not.

**Q2, the own-goal search (criteria fixed now; all four needed for an "own-goal candidate"):**
- (a) **No feeling switches it on:** the W0 piece's share of the wanting map (|W0·x| / sum of |pieces|, mean over
  cells and steps) is above the median share of the feeling pieces.
- (b) **It persists:** the W0 piece's peak cells, compared step to step and land to land, keep the same *kind* of
  cell (the same map pattern, e.g. "next to water"): pattern similarity of the top cells above a random-cell baseline.
- (c) **It moves him:** zeroing W0 in the planner (only) changes the chosen move in more steps than zeroing a random
  45-number filter of the same size (the control).
- (d) **It outlives the need:** in **sated** moments (energy above the set point, hunger 0, not tired), the W0 pull
  still points somewhere specific, and Bob still walks towards that kind of cell more than a matched random walk.
- Reported for every brain; the comparison of interest is the learners (FREE, ANTIC2, ANTIC2R) vs FROZEN: did
  learning grow an own pull, or only sharpen the feeling pieces?

**Q3 (secondary): does the inside predict better?** Predict the next move from (i) the outside only (position, view,
body levels) and (ii) the outside plus the five wanting pieces, by a small held-out logistic model; report the gain.

## Expected (the assistant, before data)
Q1a yes 70%; Q1b yes 65%. Q2: W0 exists and moves him (c) 80% (it encodes walls and known places), but an own-goal
candidate on all four criteria 15%: most likely W0 is "food and shelter are good" learned from hunger, which vanishes
when sated (fails d). Even a "no" is useful: it tells us what an own goal would look like inside, and that we have not
grown one yet.

## Limits (named now)
A linear decomposition of the wanting map is exact, but the value map after 30 rounds of max is not; Q1b and Q2(c) use
ablation for cause. "Own goal" here is a working definition (four criteria), not a philosophical one. A W0 pull may be
an inherited habit rather than a goal. Read-only study: it says what is inside these brains, not how to grow a goal.

## Cost
No training. 4 brains x 16 seeds x 2 worlds x 50 lives, recorded, plus replays for the ablations: hours on the PC (the
clouds end about 19-20 Dec).

## Questions for the council
1. Are the four own-goal criteria (no feeling, persists, moves him, outlives the need) a fair working definition?
   What would you add or remove?
2. Is the W0 piece the right inside address, or can a "feeling-free" pull also hide inside the feeling pieces or the
   value iteration?
3. Are the ablation controls (a random feeling, a random filter of the same size) enough to show cause?
4. Is anything here circular, or likely to fool us?
