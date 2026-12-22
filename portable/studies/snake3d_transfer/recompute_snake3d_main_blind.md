# Blind recompute: 3D Snake transfer main study (22 Dec 2026)

By a fresh subagent with its own code, from the frozen plan and the raw seed files only; its report was returned as text
and is summarised here. Code `recompute_snake3d_main_blind.py`, output `recompute_snake3d_main_blind_out.txt`.

- Opened: the frozen plan, the 48 seed files and the merged file, `snake3d.py` for field meanings. Not opened: the
  analysis script and outputs, the runner, logs, worklog, roundtables, findings.
- Data checks: 48 seeds 600..647; 0 board mismatches; 120 lives per arm and board; ButtonWorld steps = 2D Snake steps
  in 48/48 seeds; every consistency check passed on 34,560 lives.
- Plan oddity: "32 seeds" in two sentences of the frozen text, a leftover of draft v1; 48 used as the design says.
- Primary (whole-curve reach, bootstrap 10,000, default_rng(0), one resampling matrix for all contrasts; exact
  sign-flip p): gain_same +2.205 [-3.125, +7.656] p 0.44 INCONCLUSIVE; gain_cross +2.378 [-1.997, +6.823] p 0.31;
  interaction +0.174 [-7.414, +7.604]; spec_same -1.406 [-6.875, +4.219]; spec_cross -5.000 [-8.750, -1.406] p 0.012
  (ButtonWorld better); buttons - fresh same +3.611 [-2.517, +9.670]; cross +7.378 [+3.663, +11.163] p 0.0005.
- Secondaries and robustness: as in `findings_snake3d_main.md` (the 2D habit not supported per opportunity; the
  positive gains rest on a few seeds; the 2D core reduces collapses on same-layer boards; ButtonWorld - fresh on cross
  boards survives dropping its 5 best seeds; spec_cross spans 0 after dropping 5).
- Every number of the primary equals the frozen analysis's.
