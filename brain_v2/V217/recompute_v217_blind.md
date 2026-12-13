# V2-17 blind recompute (12 Dec 2026)

A fresh subagent ran the prompt in `recompute_prompt.md` unchanged (written before the main data existed). It never
opened `analyse_v217.py`, `output/analysis.*` or any findings or recompute file, and worked from the frozen plan and the
raw files with its own script (`recompute_v217_blind.py`, output `recompute_v217_blind_output.txt`; bootstrap seed
91720261212, one shared resample matrix, 10,000 resamples). 304 files read; every one had 50 lands, none repeated.

| measure | frozen analysis | blind recompute | match |
|---|---|---|---|
| ANTIC2 P1 vs FROZEN | +26.9 [+23.7, +30.2] (16+/0-) | +26.94 [+23.62, +30.12] (16/0) | yes |
| ANTIC2 P2 vs ANTIC2-U | +0.012 [-0.009, +0.033] (10+/6-) | +0.0123 [-0.0090, +0.0339] (10/6) | yes |
| ANTIC2 P3 vs FROZEN | +0.356 [+0.301, +0.414] | +0.3563 [+0.3000, +0.4125] | yes |
| ANTIC2 P4 vs FREE | +15.7 [+14.0, +17.3] | +15.70 [+13.98, +17.32] | yes |
| ANTIC2R P1 / P2 / P3 / P4 | +28.6 / +0.094 / +0.387 / +17.4 | +28.61 / +0.0935 / +0.3875 / +17.37 | yes |
| ANTIC2R P2 interval | [+0.078, +0.111] | [+0.0774, +0.1108] | yes |
| probes AO / WO / AO-WO, ANTIC2 | +27.3 / +10.4 / +16.9 | +27.31 / +10.42 / +16.89 | yes |
| probes AO / WO / AO-WO, ANTIC2R | +27.9 / +11.2 / +16.7 | +27.92 / +11.21 / +16.71 | yes |
| 1M - 750k, ANTIC2 / ANTIC2R | -2.4 / +0.4 | -2.35 / +0.39 | yes |
| home vs FROZEN, ANTIC2 / ANTIC2R | -0.007 / -0.001 | -0.0075 / -0.0013 | yes |
| A5s vs FROZEN, ANTIC2 / ANTIC2R | -0.095 / -0.098 | -0.0950 / -0.0975 | yes |
| h late - calm (W); W late - U late | +0.186; +0.213 / +0.214 | +0.1859; +0.2127 / +0.2142 | yes |
| memory weight on a, a~ (W); U | +11.57, +93.23; -20.44, -22.71 (ANTIC2) | +11.567, +93.229; -20.435, -22.712 | yes |
| deaths outside winter vs FROZEN (amendment A1) | +0.306 / +0.367 | +0.3063 / +0.3675 | yes |
| ANTIC2R - ANTIC2, P1 / P3 | +1.7 [-0.0, +3.5] / +0.031 | +1.67 [-0.06, +3.44] / +0.0312 | yes |

Every mean agrees; the intervals differ only in the last digits (a different bootstrap seed). Verdicts agree:
**ANTIC2R YES (all four primaries); ANTIC2 no (P2 only)**; anticipation by probes in both; the A5s no-loss gate fails vs
FROZEN in both. The subagent also checked the V2-17 `died_outside_winter` field against the amendment's rule on every W
life (0 mismatches). **The findings are final.**
