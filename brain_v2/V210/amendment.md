# V2-10 implementation notes (A1), recorded 2026-12-05 20:52 EST, before any study data

1. **Code:** `v210_bank.py` (main Python: the home banks), `v210.py` (Crafter venv: the four arms, evals, KL),
   `v210_home.py` (main Python: CX3's own retention battery and Bob Profile code, pointed at this study's brains),
   `analyse_v210.py` (uses CX3's frozen scoring and bootstrap functions), `checks_v210.py`.
2. **The home banks** were built on the creator's PC (Windows) before any Crafter data: 21,000 decisions per seed
   (7 whole lives; seed 7: 21,270, 8 lives); `output/bank_home_{s}.json` lists lands and lifespans. They are fixed
   inputs, copied to the cloud machines unchanged.
3. **Check 1** compares FREE's learner with CX3's side by side in one process (both brains fed the same Crafter lives,
   identical after every life), because Crafter is not exactly repeatable between processes (CX3 A1.3): two fresh
   CX3 runs here split at life 8 and a CX3 vs V2-10 pair at life 3. Checks: 8/8 PASS (`checks_v210.log`).
4. **BEST's Crafter baseline** is evaluated once per seed (`eval_BEST_{s}_0`, the same brain as every arm's 0k), so the
   evals are 8 BEST + 4 arms × 3 checkpoints × 8 = 104 (the plan's "128" counted the 0k brain per arm).
5. The actor head of this brain is `lb` and `bo` (MoveVIN); CRITIC-REPLAY gives them no gradient (check 3).
6. `analyse_v210.py` was smoke-tested on stand-in files made from CX3's outputs (it reproduces CX3's numbers).
