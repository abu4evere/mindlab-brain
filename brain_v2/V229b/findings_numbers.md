# V2-29b analysis (frozen script)

Reuse check: PASS (repro brains identical: 8/8; re-tested fields identical: True over 105600)

**D 14: NO**
- knowing (separation HAZ - MEM): +0.410 [+0.404, +0.417] -> pass
- poison share HAZF - HAZ: -0.0343 [-0.0486, -0.0222], p 0.0000 (seeds -/+ 15/1), Holm pass
- guards: poison/1000 +2.72 [+1.79, +3.66]; safe/1000 +2.46 (lo +1.81, margin -2.37); ordinary/1000 +4.93 (lo +3.57, margin -7.63); survival -0.596 [-0.634, -0.560] -> FAIL
- interaction (HAZF-HAZ)-(FELT-MEM): share -0.0298 [-0.0458, -0.0147], survival -0.491 [-0.550, -0.426]
- HAZF - MEM share -0.0509 (p 0.0000); HAZ - MEM share -0.0165 (p 0.0022)

**D 42: NO**
- knowing (separation HAZ - MEM): +0.551 [+0.545, +0.557] -> pass
- poison share HAZF - HAZ: -0.0903 [-0.1133, -0.0697], p 0.0000 (seeds -/+ 16/0), Holm pass
- guards: poison/1000 +2.73 [+1.82, +3.58]; safe/1000 +3.67 (lo +3.38, margin -2.37); ordinary/1000 +11.03 (lo +9.99, margin -7.53); survival -0.758 [-0.799, -0.710] -> FAIL
- interaction (HAZF-HAZ)-(FELT-MEM): share -0.0744 [-0.0973, -0.0521], survival -0.495 [-0.571, -0.417]
- HAZF - MEM share -0.0909 (p 0.0000); HAZ - MEM share -0.0007 (p 0.4211)

| arm | share | poison/1000 | safe/1000 | ordinary/1000 | survival | separation | liab P | liab S | liab O | gap found (median) | gap = D | home - V2-27 HURT |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MEM-S | 0.464 | 12.04 | 12.24 | 37.46 | 0.914 | +0.274 | 0.0 | 0.0 | 0.0 | nan | nan | -0.009 [-0.022, +0.003] |
| MEM-L | 0.487 | 11.88 | 11.95 | 37.29 | 0.919 | +0.125 | 0.0 | 0.0 | 0.0 | nan | nan | -0.004 [-0.015, +0.008] |
| FELT-S | 0.460 | 12.47 | 12.63 | 39.49 | 0.809 | +0.250 | 18.8 | 6.0 | 5.6 | nan | nan | -0.006 [-0.011, -0.001] |
| FELT-L | 0.472 | 12.76 | 13.04 | 39.90 | 0.656 | +0.108 | 13.4 | 7.0 | 7.1 | nan | nan | -0.004 [-0.015, +0.009] |
| HAZ-S | 0.448 | 10.84 | 11.86 | 38.13 | 0.925 | +0.684 | 0.0 | 0.0 | 0.0 | 14 | 1.00 | -0.009 [-0.015, -0.003] |
| HAZ-L | 0.487 | 11.89 | 11.84 | 37.65 | 0.920 | +0.676 | 0.0 | 0.0 | 0.0 | 42 | 1.00 | -0.001 [-0.010, +0.010] |
| HAZF-S | 0.413 | 13.56 | 14.31 | 43.06 | 0.329 | +0.569 | 36.2 | 9.0 | 5.5 | 14 | 1.00 | -0.014 [-0.023, -0.005] |
| HAZF-L | 0.396 | 14.62 | 15.51 | 48.69 | 0.163 | +0.448 | 30.9 | 9.9 | 6.3 | 42 | 1.00 | +0.004 [-0.005, +0.014] |
