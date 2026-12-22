# 3D Snake transfer pilot: read-only diagnosis (22 Dec 2026)

After the frozen pilot (`findings_snake3d_pilot.md`, inconclusive), the creator asked first to find out why the move
between layers did not transfer. Everything here is read from the pilot's saved per-life records
(`D:/mindlab/portable/output/snake3d_pilot/seed_5*.json`); nothing was rerun, and no frozen result changes. Labelled as
after the data; not tested.

## 1. Forty lives is too short: both brains were still learning at the end
Share of lives reaching an initial apple, by blocks of 10 lives (16 seeds, 160 lives per cell):

| board, arm | L1-10 | L11-20 | L21-30 | L31-40 |
|---|---|---|---|---|
| cross_layer, 2D-trained | 0.10 | 0.26 | 0.41 | 0.34 |
| cross_layer, fresh | 0.09 | 0.23 | 0.34 | 0.41 |
| same_layer, 2D-trained | 0.11 | 0.34 | 0.49 | 0.51 |
| same_layer, fresh | 0.14 | 0.17 | 0.48 | 0.34 |

Both arms rise from about 0.1 to 0.35-0.5 and have not levelled off; blocks of 160 lives still swing by 0.1-0.15. The
pilot measured the middle of learning, where noise is large and the fresh brain is catching up.

## 2. Both brains learn to change layers
Layer changes per life rise from about 1.2 to about 5 in every arm (per step: 2D-trained 0.038-0.040, fresh 0.032-0.034).
Cross-layer apples were reached in 179 (2D-trained) and 172 (fresh) lives. So the vertical moves are learned, by both,
at about the same speed: the 2D brain brings no head start for height, as expected (nothing about height existed in 2D).

## 3. A 2D habit that hurts in 3D: quick self-collisions after a layer change
Self-deaths within 5 steps of birth: cross_layer 2D-trained 40 vs fresh 18; same_layer 19 vs 14. **Every one of them came
after at least one layer change.** In 2D, Snake's three turns can never point back into the neck; in 3D, "down" right
after "up" (or the reverse) does. A likely reading (an inference: the records hold no move-by-move log): the 2D-trained
brain carries a 2D habit, "any move is safe from the neck", that the new vertical moves break, and it unlearns it
slowly (cross_layer L31-40: 7% of 2D-trained lives vs 1% of fresh end this way).

## 4. Where the 2D carry-over shows
Paired per seed, the same_layer gain is about +7 to +9 points in both halves (L1-20 +0.069, 9/16 seeds up; L21-40 +0.091,
9/16 up): a horizontal-Snake skill that carries over but is noisy across seeds. The cross_layer gain is near zero in
both halves (+0.019 and +0.003; 7/16 seeds up each): what helps on the flat is cancelled by the layer-change errors.

## What this suggests for the bigger run (step 2)
1. **Longer 3D training** (well past the point where the curves level off; about 120 lives), with the score taken over
   the whole curve (early, middle, late), not just a 40-life average.
2. **More seeds** (the per-seed spread is large: 9/16 and 7/16 seeds up).
3. **A move-by-move log** (only a record, no change to Bob) to confirm or reject the neck-reversal reading.
4. Keep `same_layer` and `cross_layer` boards both, so flat skill and height can be told apart.
