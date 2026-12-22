# Study plan: 3D Snake transfer, main study (`2D -> 3D`), DRAFT v1

**Draft v1, 22 Dec 2026**, after the creator's order "1, 2, then 4, then 3" (1 = diagnose the pilot, done:
`portable/studies/snake3d_transfer/diagnosis_snake3d_pilot.md`; 2 = this bigger run). Not frozen: next the council,
then the creator's yes, then freeze (tag `snake3d-transfer-main-frozen`).

## Why
The 16-seed pilot (`findings_snake3d_pilot.md`) was inconclusive. The read-only diagnosis found: (1) both brains were
still learning at life 40 (reach rate 0.1 -> 0.35-0.5, not level), so the pilot measured the noisy middle of learning;
(2) both learned to change layers at the same speed; (3) the 2D-trained brain died more often by a quick self-collision
right after a layer change (40 vs 18 lives on cross-layer boards); a likely reading is a 2D habit (in 2D no move points
back into the neck; in 3D "down" right after "up" does); (4) a flat-Snake carry-over of about +7 to +9 points on
same-layer boards, about 0 on cross-layer boards.

## Question
Over a full 3D learning curve, does living in 2D first help Bob (a) on flat 3D tasks, (b) on tasks that need height,
and (c) does a 2D habit cost him at first and fade later?

## Design (the pilot's, longer and wider; nothing in Bob or the worlds changes)
- **Seeds:** 32 paired seeds `600..631` (new; the pilot's `500..515` are not reused).
- **2D pretraining:** as the pilot (80 lives, `life = 600`, `size = 10`, 2 apples, life seeds `s * 100 + k`).
- **Pairing:** as the pilot (`make_paired_3d_agents`: only the 6,777 shared weights carried; everything else cleared and
  matched; `body_init_seed = s * 10 + 1`, `run_seed = s * 10 + 2`).
- **3D:** `Snake3DWorld` `10 x 10 x 3`, 2 apples, `life = 600`; `cross_layer` and `same_layer` boards as the pilot,
  **120 lives each** (life seeds `s * 1000 + k`), each from a fresh copy of the pre-3D checkpoint.
- **Board validation:** 0 shortest-legal-move mismatches across all `32 x 120` paired initial boards.
- **New, a record only (no change to Bob):** each life logs its moves' summary: the number of layer changes, and whether
  a self-death came on a vertical move straight after the opposite vertical move (**neck reversal**).

## Primary (per board, paired by seed; 10,000-draw percentile bootstrap over 32 seeds, `default_rng(0)`)
**Whole-curve reach:** the share of all 120 lives that reach either initial apple (the area under the learning curve).
- `gain_same` = 2D-trained - fresh on `same_layer` boards;
- `gain_cross` = 2D-trained - fresh on `cross_layer` boards;
- `interaction` = `gain_cross - gain_same`.
Reading rules as the pilot: 95% CI above 0 = evidence of transfer (for `gain_cross`: transfer to a task that needs
height; for `interaction`: transfer beyond flat Snake skill); spanning 0 = INCONCLUSIVE; below 0 = interference.
Holm over the three primary tests is not applied (as the pilot: three separate questions, each read from its CI).

## Secondaries
- **The curve in thirds** (lives 1-40, 41-80, 81-120): gains per third, per board (early help, late convergence).
- **Neck reversal:** share of lives ending in a neck reversal, per arm, per third (does the 2D-trained brain start worse
  and catch up?).
- Layer changes per life; time to first apple (censored at 600); apples per life; steps per life; deaths by cause.
- The pilot's window (lives 1-40) for comparison with the pilot.

## Expected before data (the creator fills in; Claude's guesses)
`gain_same` CI above 0: 55%. `gain_cross` CI above 0: 25%. Neck reversals higher in the 2D-trained brain in lives 1-40
and equal by lives 81-120: 65%.

## Prior work
- **Transfer between tasks in reinforcement learning:** Taylor & Stone 2009, *Transfer learning for reinforcement learning
  domains: a survey*, JMLR 10 (no DOI): the usual measures are jumpstart (early help), asymptotic gain and area under the
  curve, which this plan's thirds and whole-curve primary follow; negative transfer is a known risk when the new task's
  actions change.
- **Old habits slowing new learning** in animals and people (proactive interference; to check before citing).
- Our own: the pilot and its diagnosis; Candidate B (the death-value fix) is in both arms.

## Compute
32 seeds x (80 2D + 480 3D lives), on this PC, 4 seeds at a time: about 3-4 hours (the pilot: about 7-8 minutes per seed
for 160 3D lives with 2 at a time).

## Questions for the council (round 1)
1. Whole-curve reach as the primary, or a late window (lives 81-120) for the asymptote?
2. 32 seeds and 120 lives: enough? (The pilot's per-seed spread was large: 9/16 and 7/16 seeds up.)
3. Is the neck-reversal record a fair test of the "2D habit" reading, and what else would show it?
4. Anything that would make a positive result misleading?
