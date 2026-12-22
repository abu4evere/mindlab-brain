# Frozen Study Protocol: 3D Snake transfer, main study (`2D -> 3D`)

**Status:** FROZEN BEFORE DATA (`snake3d-transfer-main-frozen`), 22 Dec 2026, on the creator's "go ahead" (draft v2).
**Branch / Base:** `pilot/snake-3d-transfer` (Candidate B core, `master` `4d0ae5b7` untouched). History: draft v1
(`study_snake3d_transfer_main_draft_v1.md`) -> round 1 (ChatGPT, DeepSeek; Gemini did not answer;
`roundtable_snake3d_main_2026-12-22.md`) -> v2 (this text). Any change goes into an amendment before the data it touches.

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
- **Seeds:** 48 seeds `600..647` (new; the pilot's `500..515` are not reused).
- **Arms (three, matched per seed):** 2D-Snake-trained, **ButtonWorld-trained** (a control for a generic warm start: the
  same shared core pretrained in ButtonWorld for as many steps as that seed's 2D Snake pretraining), and fresh.
- **2D pretraining:** as the pilot (80 lives, `life = 600`, `size = 10`, 2 apples, life seeds `s * 100 + k`).
- **Pairing:** as the pilot (for all three arms) (`make_paired_3d_agents`: only the 6,777 shared weights carried; everything else cleared and
  matched; `body_init_seed = s * 10 + 1`, `run_seed = s * 10 + 2`).
- **3D:** `Snake3DWorld` `10 x 10 x 3`, 2 apples, `life = 600`; `cross_layer` and `same_layer` boards as the pilot,
  **120 lives each** (life seeds `s * 1000 + k`), each from a fresh copy of the pre-3D checkpoint.
- **Board validation:** 0 shortest-legal-move mismatches across all `32 x 120` paired initial boards.
- **New, a record only (no change to Bob):** each life logs the number of layer changes, the vertical moves followed by
  another move (opportunities), and whether it ended in a **neck reversal** (a vertical move straight after the opposite
  one, always fatal); and each arm's cumulative 3D steps.

## Primary (per board, paired by seed; 10,000-draw percentile bootstrap over 32 seeds, `default_rng(0)`)
**Whole-curve reach:** the share of all 120 lives that reach either initial apple (the area under the learning curve).
- **headline, declared before data:** `gain_same` = 2D-Snake-trained - fresh on `same_layer` boards;
- `gain_cross` = 2D-trained - fresh on `cross_layer` boards;
- `interaction` = `gain_cross - gain_same`.
Reading rules as the pilot: 95% CI above 0 = evidence of transfer (for `gain_cross`: transfer to a task that needs
height; for `interaction`: transfer beyond flat Snake skill); spanning 0 = INCONCLUSIVE; below 0 = interference.
Holm over the three primary tests is not applied (as the pilot: three separate questions, each read from its CI). A
same-layer gain with an inconclusive cross gain does not show the boards differ; only the interaction does.
**Snake-specific or a warm start:** `spec_same` and `spec_cross` = 2D-Snake-trained - ButtonWorld-trained on each board;
a gain over fresh that is not also above the ButtonWorld arm is read as a generic warm start. All arms and boards are
bootstrapped together by seed.

## Secondaries
- **The curve in thirds** (lives 1-40, 41-80, 81-120): gains per third, per board (early help, late convergence).
- **Neck reversal per opportunity** (reversals / vertical moves followed by another move), per arm, per third, beside
  layer changes per life; the habit reading predicts a higher early rate in the 2D-trained brain, similar vertical use in
  both, the gap closing with experience, and cross-layer reach recovering with it.
- Lives 81-120 as the late measure (called an asymptote only if the curve has levelled off); cumulative 3D steps.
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

## Limits
Apples on other layers are seen only through the up/down rays, so cross-layer boards are harder to see as well as to
reach; matched distance is not matched visibility.

## Compute
48 seeds x (80 2D Snake lives + matched ButtonWorld steps + 720 3D lives), on this PC, 6 seeds at a time: about 7-9
hours (the pilot: about 7-8 minutes per seed for 160 3D lives with 2 at a time).
