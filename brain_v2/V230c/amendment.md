# V2-30c amendments (each written before the data it touches)

## A1: build notes (17 Dec 2026, before any brain data)
1. MEAN is blame mode 6 of fast/adult.cpp: SURE's weights (raw >= 0.5, `SURE_LINE`), then the blame step's gradient is
   set to 0 everywhere except the hurt channel's 9 weights (`HURT_CH = 5`, indices 45-53) in each of W0, Ws, Wf, Wc,
   before the clip; the same learning rate and clip.
2. The engine now records each blame step's change to every number (`ad_blame_delta`, for check 2) and can return one
   map's planner reward and value (`ad_plan_rv`, for the manipulation check). Neither changes any run.
3. **The planner's values (a manipulation check the plan names):** computed by `diag_values_v230c.py` on one fixed
   map rather than on the test lands' first maps, because a first map shows no hurt yet (the memory starts empty each
   life): a 15 x 15 map, all seen, no walls, food with hurt 0.95 (as HAZ marks the poison), 0.10 (safe) and 0
   (ordinary), body levels (0.3, 0.2, 0.5); for HAZ, SURE and MEAN brains, both delays, 16 seeds.
4. HAZ and SURE: V2-30b's test files and trainlogs are reused; SURE seeds 1-2 at both delays are rerun into
   output/repro and compared bit for bit.
5. Checks before data: `check_v230c.py`, 8/8 on Azure (`checks_v230c_mindlab-azure.log`), 20,000 steps per check.
