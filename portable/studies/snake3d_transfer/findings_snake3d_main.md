# Findings: 3D Snake transfer, main study (`2D -> 3D`, 48 seeds, three arms)

**Frozen protocol:** `design/portable_brain/study_snake3d_transfer_main_frozen.md` (`snake3d-transfer-main-frozen`).
**Runs:** 48 seeds `600..647` on this PC, 22 Dec 2026; 0 board mismatches; ButtonWorld pretraining steps equal to 2D
Snake's in 48/48 seeds. Analysis: the frozen `analyse_snake3d_main.py` (`analysis_out.txt` in the output folder).
**Blind recompute** (`recompute_snake3d_main_blind.md`, code and output beside it): every number of the primary
matches; it also gives exact sign-flip p values.

**Note on the frozen text (A1, after the data):** the Primary heading says "bootstrap over 32 seeds" and the Design says
"32 x 120 boards", leftovers from draft v1; the Design's seeds line (48 seeds, `600..647`) and the compute section say
48. The analysis used 48, as the design states. Found by the blind recompute; no number depends on it.

## Primary: whole-curve reach (share of 120 lives reaching an initial apple)
| | 2D Snake | ButtonWorld | fresh |
|---|---|---|---|
| same_layer | 0.540 | 0.554 | 0.518 |
| cross_layer | 0.444 | 0.494 | 0.420 |

| contrast | mean (points) | 95% CI | sign-flip p | reading |
|---|---|---|---|---|
| **gain_same (headline)**: 2D Snake - fresh, same layer | +2.2 | [-3.1, +7.7] | 0.44 | INCONCLUSIVE |
| gain_cross: 2D Snake - fresh, cross layer | +2.4 | [-2.0, +6.8] | 0.31 | INCONCLUSIVE |
| interaction (cross - same) | +0.2 | [-7.4, +7.6] | 0.97 | INCONCLUSIVE |
| spec_same: 2D Snake - ButtonWorld | -1.4 | [-6.9, +4.2] | 0.63 | INCONCLUSIVE |
| spec_cross: 2D Snake - ButtonWorld | **-5.0** | [-8.8, -1.4] | 0.012 | ButtonWorld better |
| ButtonWorld - fresh, same layer | +3.6 | [-2.5, +9.7] | 0.26 | INCONCLUSIVE |
| ButtonWorld - fresh, cross layer | **+7.4** | [+3.7, +11.2] | 0.0005 | generic warm start helps |

**Answer:** no evidence that 2D Snake practice helps in 3D, on either board type; the pilot's +8-point same-layer
carry-over did not repeat (lives 1-40 now: -0.9 points). **Practice in an unrelated world (ButtonWorld) helped on the
boards that need height** (+7.4 points over fresh, robust to dropping its 5 best seeds) and beat 2D Snake there. By the
plan's rule, what carries over is a generic warm start, not Snake knowledge.

## Secondaries
- **Thirds** (snake - fresh): no early help in lives 1-40 (-0.9 / -0.2 points); later thirds +1 to +6 points, all
  inconclusive. ButtonWorld - fresh on cross boards grows: +3.6, +8.3, +10.2 points (the last two clear of 0).
- **The "2D habit" does not hold up per opportunity:** neck reversals per vertical move in lives 1-40 on cross boards:
  2D Snake 4.1%, ButtonWorld 3.2%, fresh 3.5% (snake - fresh +0.6 points, CI spans 0); on same boards the 2D brain's
  rate is lower than fresh's. The pilot's 40 vs 18 deaths was mostly chance and exposure.
- **What the 2D Snake core did give:** fewer collapses on same-layer boards: per-seed spread of reach SD 0.106 vs 0.168
  for fresh; no seed below 0.25 (fresh 4, ButtonWorld 3). The positive mean gains rest on a few seeds where fresh
  collapsed (dropping the top 3 seeds makes gain_same -0.5).
- The 2D Snake arm's same-layer curve was still rising at life 120; the other curves had levelled.
- ButtonWorld brains changed layers more (8.7 vs 6.3 per life on cross boards), reached the first apple sooner and ate
  more there. Gains did not track how much pretraining a seed got (|r| <= 0.16).

## Reading (after the data; not tested)
A shared core that has lived anywhere before seems to make the new body's start steadier, and on the harder boards
ButtonWorld practice helped most. One guess worth testing, not a finding: ButtonWorld has 5 actions like 3D Snake
(2D Snake has 3), so its core may have learned to use a wider spread of actions; nothing about Snake's flat geometry
carried over measurably. For the portable brain this means: "it ran in another world first" helps a little in general,
but specific skills did not transfer in this test.
