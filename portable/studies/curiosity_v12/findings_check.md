# Findings: curiosity v1.2 check (situations that split where predictions differ)

**Frozen protocol:** `design/portable_brain/study_curiosity_v12_check_frozen.md` (`curiosity-v1-2-check-frozen`).
**Runs:** 128 (V12/V11 x REAL/SHAM, seeds 400..431, 5 lives each, ButtonWorld) on this PC, 22 Dec 2026, finished 16:45
EST, no errors. Analysis: the frozen `analyse_check.py`, checked line by line against the frozen text before it ran
(output `analysis_check.json` / `analysis_out.txt` in `D:/mindlab/portable/output/curiosity_v12_check`).
**Blind recompute** (`recompute_check_blind.md`, code and output beside it): every rule's outcome and the verdict
match; every number matches where the same reading was used.

## Verdict: v1.2 stays off (P1, P2 and P4e fail; P3 passes, but equally for v1.1)

| rule | V12 | V11 | V12 - V11 (95% CI) | result |
|---|---|---|---|---|
| **P1 told apart**: lamp-on enabling presses sharing a situation with lamp-off ones | 0.990 | 0.992 | -0.002 [-0.013, +0.009] | **FAIL** (needs V12 < 0.5 and CI < 0) |
| **P2a found**: lamp-on enabling presses per 1,000 living steps | 59.4 | 59.8 | -0.35 [-9.59, +8.75] | **FAIL** (needs CI > 0) |
| **P2b**: action error on lamp-on presses, steps 2000-3000 | 0.0387 | 0.0371 | +0.0016 [-0.0060, +0.0111] | **FAIL** (needs CI < 0) |
| **P3 fade** (V12-REAL): progress per visit, levelled vs falling blocks | 0.058 vs 0.169 | (0.058 vs 0.170) | levelled - falling -0.111 [-0.140, -0.080] | PASS |
| **P4a** progress per step, REAL - SHAM | | | +0.155 [+0.135, +0.175] | PASS |
| **P4b** SHAM / REAL progress | 0.056 | | (needs <= 0.15) | PASS |
| **P4c** V12-SHAM splits per seed | 0.625 | | (needs <= 1) | PASS |
| **P4d** survival, V12-REAL - V11-REAL | 83.8% | 79.4% | +4.4 points [-4.4, +13.1] | PASS (needs lower > -5) |
| **P4e** meals per life, relative | 190.0 | 182.5 | +4.1% [-10.8%, +17.6%] | **FAIL** (needs lower > -10%) |

**In plain words:**
- **Main goal not met.** v1.2 did split Bob's situations: 6.1 splits per seed in REAL against 0.6 in SHAM, so the
  splits follow real structure, not noise. But the splits did not separate the food switch's "lamp on" presses from
  its "lamp off" presses. 99% of lamp-on presses still shared a situation with lamp-off presses, the same as v1.1's
  fixed situations. So Bob did not find the useful state any sooner, and he did not predict it better.
- **P3 does not count for v1.2.** With the fixed definition, v1.1 passes it just as well (levelled blocks pay about
  0.34x what falling blocks pay, in both versions). The clearer reading of Part A's A4: curiosity already fades when
  learning levels off. A4's fail came from its mastery rule, as the read-only diagnosis suspected. Part A's frozen
  fail stands unchanged.
- **P4e is a narrow fail of the frozen rule, not shown harm.** The mean is +4.1% meals. The lower bound misses -10%
  by 0.0006 with the frozen bootstrap seed. The blind recompute found it would pass with 15 of 20 other bootstrap
  seeds. The rule as frozen fails, and it is reported so.

## Notes on how the frozen script reads the text
- **P2a.** Presses are counted after step 1000 (the plan's preamble for these rules), divided by all living steps, in
  both arms. The blind recompute's other readings fail too:
  - per living step after step 1000: -1.43 [-15.7, +13.0];
  - presses at any step: +1.87 [-9.8, +14.4].
- **"V12" / "V11".** In P1, P2 and P4d-e these mean the REAL arms.

## Reported beside
- **Situations.** V12-REAL ends with 7.1 situations on average (none at the ceiling of 16), against v1.1's 8.
- **First split.** Median step 981 of the run (range 81 to 8,481).
- **Enabling presses** use about 5.2 situations per life in both versions.
- **All five buttons tried:** V12 95.6% of lives, V11 97.5%.
- **Progress per step:** V12 0.164, V11 0.206.
- **Progress by role (V12-REAL):** feeder 0.199, switch 0.158, noise 0.013, nothing 0.170.
- **Not computed:** the code-distance item (separation vs fragmentation). The logger stored no codes. If wanted, it
  needs a record-only rerun.
- **Two data facts from the blind recompute:**
  - In about one life in six (26 of 160 per arm), two switches carry the enabling lamp. In ButtonWorld the second
    switch's lamp is drawn at random. Both count as enabling presses, as the logger marks them.
  - V12-SHAM and V11-SHAM made identical button choices in all 32 seeds. Under SHAM the curiosity signal is too small
    to change any decision.

## Reading (after the data; not tested)
The pre-check found that Bob's slow code tells the lamp states apart (92% on held-out data). So the information is
there, but the cut search did not use it. The cut search takes a median cut along one dimension of the slow code,
scored on within-action residual errors. Two guesses, to diagnose before any new version:
- The lamp-on/off difference in the switch's action error may be small next to other differences, so other cuts win
  first.
- The difference may not lie along any single code dimension, so median cuts along one dimension miss it.

A read-only look at which dimensions the 6 splits used, and how the lamp states fall on them, would tell the two
apart.
