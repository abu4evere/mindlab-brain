# V2-30b amendments (each written before the data it touches)

## A1: build notes (17 Dec 2026, before any brain data)
1. SURE and SURE-RAND are blame modes 4 and 5 of fast/adult.cpp (`SURE_LINE = 0.5`); SURE-RAND is named SRAND in
   files (arm names may not contain a dash).
2. SURE: raw weights below 0.5 are set to 0 before the scaling (divide by the sum only if it is above 1). SURE-RAND:
   the weights SURE would keep, in their order, are given to as many candidates drawn without replacement (a partial
   Fisher-Yates shuffle on the SHUF stream); all other candidates get 0; when SURE keeps nothing, nothing is blamed.
3. New training measures: sicknesses after the first of their life, and blame steps among those (`sick_later`,
   `blame_later`).
4. The build also carries the bit-identical plan reuse (fast/SPEED_NOTES.md); V2-30's modes are unchanged (check 4).
5. HAZ is re-tested on this build into output/test (the analysis compares every field with V2-30's HAZ tests); BLAME's
   tests are V2-30's; BLAME seeds 1-2 at both delays are rerun into output/repro and compared bit for bit.
6. Checks before data: `check_v230b.py`, 10/10 on Azure (`checks_v230b_mindlab-azure.log`), 20,000 steps per check.
