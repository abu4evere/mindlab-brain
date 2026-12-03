# V2-8 analysis (frozen script analyse_v28.py)

| arm | R2 (planner alone) | fresh-land survival |
|---|---|---|
| BEST | 1.000 | 0.986 |
| BESTs | 1.000 | 0.986 |
| NOBUMP | 0.441 | 0.972 |
| RM | 0.278 | 0.859 |
| RMs | 0.278 | 0.858 |

- **Primary A** (detours kept) BEST − RM, R2 planner: +0.722 [+0.681, +0.760] (16+/0- of 16) -> PASS
- **Primary B** (meanings kept) BEST − RM, fresh-land survival: +0.128 [+0.090, +0.168] (16+/0- of 16) -> PASS (no loss)
- **Best parts (both): YES**
- Ablation BEST − NOBUMP (seeds 1-8): R2 +0.559 [+0.427, +0.701] (8+/0- of 8); fresh +0.018 [+0.003, +0.035] (4+/1- of 8)
- Surprise rule, fresh survival BESTs − BEST: +0.000 [+0.000, +0.000] (0+/0- of 16)

Levin profile BEST (body): map not level 2 (1/5); body not level 2 (1/3); needs not level 2 (0/3); hands not level 2 (0/1); beliefs provisional level 2 (one perturbation) (1/1)
Levin profile BEST (planner): map LEVEL 2 (3/5); body not level 2 (0/2); needs LEVEL 2 (2/3); hands not level 2 (0/1); beliefs not level 2 (0/1)
Levin profile BESTs (body): map not level 2 (1/5); body not level 2 (1/3); needs not level 2 (0/3); hands not level 2 (0/1); beliefs provisional level 2 (one perturbation) (1/1)
Levin profile BESTs (planner): map LEVEL 2 (3/5); body not level 2 (0/2); needs LEVEL 2 (2/3); hands not level 2 (0/1); beliefs not level 2 (0/1)
Levin profile NOBUMP (body): map not level 2 (1/5); body not level 2 (0/3); needs not level 2 (0/3); hands not level 2 (0/1); beliefs provisional level 2 (one perturbation) (1/1)
Levin profile NOBUMP (planner): map not level 2 (1/5); body not level 2 (0/2); needs LEVEL 2 (2/3); hands not level 2 (0/1); beliefs not level 2 (0/1)

| arm | R2 | R5d | M2 | M2E | G2_dense_body | A5s_bare | L2_lifespan_body | A2_conflict_planner | swap_body | stable_body |
|---|---|---|---|---|---|---|---|---|---|---|
| BEST | 1.000 | 0.688 | 1.000 | 0.458 | 0.964 | 0.824 | 2944 | 0.970 | 0.901 | 0.985 |
| BESTs | 1.000 | 0.688 | 1.000 | 0.458 | 0.962 | 0.821 | 2945 | 0.970 | 0.985 | 0.986 |
| NOBUMP | 0.441 | 0.078 | 0.995 | 0.450 | 0.912 | 0.708 | 2845 | 0.799 | 0.873 | 0.950 |
| RM | 0.278 | 0.133 | 0.824 | 0.474 | 0.620 | 0.274 | 2688 | 0.530 | 0.226 | 0.849 |
| RMs | 0.278 | 0.133 | 0.829 | 0.475 | 0.615 | 0.263 | 2696 | 0.530 | 0.851 | 0.848 |

Filter (can I enter here?): BEST open 0.994, walls 0.043, gap 0.951; NOBUMP open 0.753, walls 0.707, gap 0.046 (W3p's MBb gap: 0.970)

BEST − MBb (seeds 1-8, descriptive, different worlds): R2_planner +0.000 [+0.000, +0.000] (0+/0- of 8); BLOCK_planner -0.035 [-0.040, -0.028] (0+/8- of 8); DENSE_planner -0.220 [-0.270, -0.163] (0+/8- of 8)
