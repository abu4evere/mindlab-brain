# Blind recompute: curiosity v1.2 check (22 Dec 2026)

A fresh subagent recomputed the check with its own code, from the frozen plan and the raw seed files only. Its report
came back as text and is summarised here. Code: `recompute_check_blind.py`. Output: `recompute_check_blind_out.txt`.

## What it opened
- **Opened:**
  - the frozen plan;
  - the 128 seed files;
  - `worlds/buttons.py`;
  - the survival lines of `checks.py`.
- **Not opened:** the analysis script and its outputs, the runner, the run log, findings, roundtables, the worklog.

## Data checks
- 128/128 files, 5 lives each.
- Rows per life equal its steps, and `t` runs in order.
- The progress sums match.
- No NaNs.
- The four arms have the same land per seed.
- `survived` agrees with `steps == 3000` in every life.

## Results (n = 32 seeds; fresh `default_rng(0)` per interval; REAL arms unless stated)
- **P1: FAIL.** V12 0.9904, V11 0.9923. Difference -0.0019 [-0.0125, +0.0094]. Two other readings also fail.
- **P2a: FAIL.** -1.43 [-15.74, +12.99] per living step after step 1000. With the frozen script's denominator (all
  living steps): -0.35 [-9.59, +8.75], the same as the analysis.
- **P2b: FAIL.** +0.00162 [-0.00596, +0.01108].
- **P3: PASS.** Levelled 0.05807, falling 0.16885, difference -0.11078 [-0.14033, -0.07994]. V11 passes almost
  identically: -0.11158 [-0.13870, -0.08642].
- **P4a: PASS.** +0.15450 [+0.13506, +0.17479].
- **P4b: PASS.** 0.0564.
- **P4c: PASS.** 0.625 splits per seed.
- **P4d: PASS.** +0.0437 [-0.0437, +0.1312].
- **P4e: FAIL.**
  - Per-seed differences over the V11 mean (the frozen script's reading): -0.1080 to +0.1755, the same as the
    analysis.
  - The ratio recomputed in each draw: lower bound -0.1006.
  - With 20 other bootstrap seeds the lower bound runs from -0.1033 to -0.0963, and is above -0.10 in 15 of 20.
- **Verdict: v1.2 stays off.** The same as the analysis.

## Flagged
- About one life in six has two enabling switches (by ButtonWorld's random lamp draw).
- SHAM choices are identical in V11 and V12.
- P1 sits near 1 in both arms.
- P3 does not tell v1.2 from v1.1.
- P4e misses by 0.0006, within bootstrap noise. The frozen rule fails as written.

All are carried into `findings_check.md`. Every number of every rule equals the frozen analysis's wherever the same
reading was used.
