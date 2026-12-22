# Frozen Study Protocol: curiosity v1.2 check (situations that split where predictions differ)

**Status:** FROZEN BEFORE DATA (`curiosity-v1-2-check-frozen`), 22 Dec 2026, on the creator's "yes go ahead freeze it".
**Branch:** `curiosity-v1-2` (from merged `master` `4d0ae5b7`: Candidate B + curiosity v1.1). **Design:**
`curiosity_v1_2_draft.md` (draft v2, the creator's "yes go ahead build it"); round 1 in
`roundtable_curiosity_v12_2026-12-22.md`. Any change goes into an amendment before the data it touches.

## Threshold, calibrated before freezing (as the design requires)
Pilot on separate seeds 300..303 (`portable/studies/curiosity_v12/pilot_split_k.py`, outputs in
`D:/mindlab/portable/output/curiosity_v12_pilot`), rule written before it ran: the smallest k of {2.0, 2.5, 3.0} for
which SHAM averages at most 1 split per seed over 5 lives. SHAM splits per seed: k 2.0 -> 1.75, k 2.5 -> 0.25,
k 3.0 -> 0.25 (REAL: 7.5, 6.5, 5.0). **Frozen: `lp_split_k = 2.5`**, with `lp_split_n = 40`, `lp_split_min = 15`,
`lp_max_situations = 16`.

## Arms (32 new paired seeds 400..431, 5 lives each, ButtonWorld as in Part A)
- **V12-REAL / V12-SHAM:** the merged brain with `lp_split = True`.
- **V11-REAL / V11-SHAM:** the same brain with `lp_split = False` (v1.1's situations).
Same agent seed, land seeds and SHAM shuffle per seed in all four. A record-only logger (no change to Bob) stores, for
every learning step: life, step, situation, button and its role, the lamp state before the press, whether the button is
the food-enabling switch, the action error, and the progress paid; and per life the splits and situations.

## Rules (all intervals: 10,000-draw percentile bootstrap over seeds, `default_rng(0)`, 95%: 2.5th-97.5th)
Presses of the **enabling switch** after step 1000, split by its lamp state before the press ("lamp on" / "lamp off").
1. **Told apart (P1):** per life with at least 10 presses in each state, the share of lamp-on presses that fall in a
   situation also used by lamp-off presses; per seed, the mean over its lives. Pass if V12's mean is below 0.5 **and**
   the CI of V12 - V11 is below 0.
2. **Found (P2):** lamp-on enabling-switch presses per 1,000 living steps, V12 - V11: CI above 0; **and** the mean action
   error on lamp-on presses in steps 2000-3000, V12 - V11: CI below 0 (seeds with such presses in both arms).
3. **Fade when learning levels off (P3, A4 with a fixed definition):** in V12-REAL, for every situation-button key with
   at least 160 visits in a life, consecutive 40-visit blocks; block i is labelled **levelled** if the mean action error
   of block i-1 is less than 10% below that of block i-2, else **falling** (labels use only earlier blocks); per seed,
   the mean progress paid per visit in levelled blocks and in falling blocks. Pass if mean(levelled) < 0.5 x
   mean(falling) **and** the CI of (levelled - falling) is below 0.
4. **Nothing broken (P4):**
   a. V12: progress per step REAL - SHAM, CI above 0;
   b. V12: mean progress per step in SHAM <= 0.15 x that in REAL;
   c. V12-SHAM: mean splits per seed over its 5 lives <= 1;
   d. survival (share of lives reaching 3000 steps), V12-REAL - V11-REAL: CI lower bound above -0.05;
   e. meals per life, V12-REAL relative to V11-REAL: CI lower bound of (V12 - V11) / mean(V11) above -0.10.
**Verdict:** v1.2 is adopted into the default brain only if P1, P2, P3 and all of P4 pass. Otherwise each failed rule is
reported as it is, and v1.2 stays off.

## Reported beside (no pass/fail)
Splits per life and when they happen; situations at the end; how often 16 is reached; visits per situation; keys that
complete blocks; the code distance between the lamp-on and lamp-off presses' mean codes against the spread within each
(separation vs fragmentation); P3 also for V11; progress by button role; buttons tried; first-split step.

## Compute
128 runs (4 arms x 32 seeds), about 5-7 minutes each, 7 at a time on this PC: about 2 hours.
