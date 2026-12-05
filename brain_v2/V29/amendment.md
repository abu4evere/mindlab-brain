# V2-9 amendment A1, recorded 2026-12-04 18:12 EST, after the pilot and before any study data

## The pilot (pilot brains: seeds 1-4, trained separately, never test brains; pilot lands 999001-020; Oracle)
H survival on the pilot lands, 500k steps (per seed 1-4): FROZEN 0.60 / 0.20 / 0.50 / 0.10 (mean 0.350); FREE 0.80 /
0.70 / 0.80 / 1.00 (mean 0.825). **FREE - FROZEN = +0.475 (every seed above 0): the gate (+0.08) passes at 1.5x;** H stays
at 1.5x. Learning slope: FREE at 250k 0.70 / 0.70 / 0.65 / 0.85 (mean 0.725), at 500k 0.825. FREE's home measures
(pilot walkers vs FROZEN, V2-7's BARE and R2): home 0.98/0.96/1.00/1.00 vs 1.00/0.98/0.98/1.00; A5s 0.82/0.82/0.86/0.86
vs 0.86/0.80/0.82/0.82; R2 1.00 everywhere. So in the pilot free learning gains a lot in H and loses little at home: the
study may show no wall (the plan's reading for that case applies). Pilot STRESS runs, only for the dose: STRESS-D doses
0.981 / 0.962 / 0.992 / 1.005, STRESS-S 0.968 / 0.969 / 0.968 / 0.952 (all inside 0.95-1.05). (Pilot STRESS H survival,
reported, decides nothing: STRESS-D 0.75 / 0.60 / 0.65 / 0.00, STRESS-S 0.45 / 0.65 / 0.60 / 0.35.)

## The dose rule (accepted change 4; fixed now)
If a gated run's realised dose (its mean multiplier) is outside 0.95-1.05, that run is repeated once from the start with
every multiplier multiplied by 1 / (its first dose); the repeat replaces it (the first is kept and reported). If the
repeat is still outside, it stands and is reported. A yoked SHAM always applies the sequence of the run that stands.

## Implementation notes (how the plan was built)
1. Stress S = the segment's mean one-step |TD error|, |r + 0.97 v(next) - v(now)|, v as the critic gave when acting (the
   segment's last next-value = the bootstrap value). Stress D = the segment's mean drive before each step.
2. g = this segment's stress / the mean of up to the last 100 PAST segments' (not itself); g = 1 when there is no past.
3. Yoking: SHAM seed s applies seed (s mod 16) + 1's STRESS multipliers in update order; if it makes more updates than
   that sequence has, it wraps to the start (reported). SHAM runs start only after their source's STRESS run is done.
4. Runs are not resumed mid-way: an interrupted run restarts from the start (it is deterministic).
5. Tests: H survival with the body's reflexes on (V2-3's life loop in H, no bump lessons); home, A5s and R2 by V2-7's
   battery code (R2, BARE) as V2-8 ran it; KL on 2,000 home states recorded from BEST (lands 85,500,000 + 1000 x seed + i).
6. The pilot's snapshot test failed by a file-name slip (pilot snapshots carry "_pilot"); it was run by hand for the
   slope above. Main runs have no such suffix.
7. Machines: STRESS and SHAM runs on Oracle (the SHAMs need their sources' files there), FREE and FROZEN on Google.

## A1 applied: the dose rule (recorded 2026-12-05 04:03 EST, after the main runs, before any findings)
Realised doses: STRESS-D all 16 inside 0.95-1.05; STRESS-S 9 runs below 0.95 (seeds 4 0.940, 5 0.943, 7 0.931, 9 0.950, 10 0.937, 11 0.932, 12 0.939, 13 0.941, 16 0.948). By the rule fixed before data, each is repeated once from the start with every multiplier times 1/(its first dose) (factors 1.053-1.074, `dose_redo.txt`; code: an environment value V29_SCALE read by train(), 1 otherwise), and the repeat replaces it. The yoked SHAM-S runs whose source changed (SHAM-S seeds 3, 4, 6, 8, 9, 10, 11, 12, 15) are repeated too with the new sequences. The first runs are kept in `output/first_run/` and reported. The frozen analysis was run once on the first runs (it was run to see the doses; its output is kept as `output/analysis_first.md`); the analysis of record is the one after the repeats.
