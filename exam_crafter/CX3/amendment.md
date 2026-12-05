# CX3 implementation notes (A1), recorded 2026-12-05 12:35 EST, before any study data

1. **Environment.** Crafter runs in `exam_crafter/.venv` (crafter 1.8.3, numpy 2.5.5); the Mind Lab side
   (`cx3_home.py`) in the main Python (numpy 2.5.3), as V2-8/V2-9. `brain_mv.py` and `brains3.py` in exam_crafter
   are identical to Mind Lab's (checked); CX2's `mbb_seed1.npz` = W3p's MBb_CS_1 (checked).
2. **CX2's first life no longer repeats as recorded** on today's environment (CX2's own code now gives a different
   first life than its 25 Nov record). Not a CX3 change: CX2's code and CX3's MBB path give the same life in fresh
   processes (check 1). This is why CX3 reruns MBB rather than citing CX2's numbers.
3. **Crafter is not exactly repeatable** (CX2 amendment 2): two fresh ADAPT runs matched for their first 8 lives, then
   drifted (Crafter keeps creatures in Python sets ordered by memory address). No comparison depends on exact replay;
   every result is statistical over many lives. Checks: 6/7 PASS (`checks_cx3.log`); the in-process determinism check
   is the expected failure.
4. **The retention battery** (`cx3_home.py battery`) reproduced V2-8's R2 and BARE for BEST seed 1 exactly (both
   columns) on the laptop.
5. **The Bob Profile for MBb** runs in W3r's battery (worlds of changing colours), as for every other brain here; MBb
   was raised in W3n's world, so its profile here is "MBb in today's home", a named limit.
6. **ADAPT**: the final brain is also saved (`adapt_{s}_final.npz`); the retention tests use the 250k checkpoint.
7. Analysis `analyse_cx3.py` written and smoke-tested on synthetic files before any data.
