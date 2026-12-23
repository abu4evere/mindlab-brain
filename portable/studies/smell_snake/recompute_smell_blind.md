# Blind recompute: Bob without eyes (22 Dec 2026)

A fresh subagent recomputed the study with its own code, from the frozen plan and the raw files only. Code:
`recompute_smell_blind.py`; output: `recompute_smell_blind_out.txt`. It opened the plan, the two world files and the 128
raw files; not the analysis script or its outputs, the runner, the log, findings or roundtables.

- **Data:** 128/128 files, 120 lives each (15,360 lives, 1,589,957 steps), no NaNs; length = 3 + apples in every life;
  turn counts within bounds; no two runs alike. No life reached 600 steps, so "survived" was never exercised.
- **Primary 1:** +0.0648 [-0.0457, +0.1777], exact sign-flip p 0.277, 19 up / 12 down / 1 tied: INCONCLUSIVE. Dropping the
  3 most extreme seeds on both sides: +0.0692 [-0.0014, +0.1423], the same reading.
- **Primary 2:** -0.3842 [-0.9616, +0.1807], p 0.211, 12 up / 20 down: INCONCLUSIVE; both sides dropped -0.3246 [-0.7007,
  +0.0507]. The per-life reading (-0.30 [-1.21, +0.57]) agrees.
- **Worm's way:** above 0 in both arms, everywhere; SMELL minus SHAM -0.005 [-0.017, +0.008] (not in the plan).
- **Every number of both primaries and the secondaries equals the frozen analysis's** where the same window was used.
- **Flagged and carried into the findings:** collisions by body length are approximate (only the final length is logged);
  the worm's way is equally present in the sham; primary 2 mixes the joint sense with length; NO-JOINT varies widely.
