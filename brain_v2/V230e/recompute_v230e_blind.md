# V2-30e blind recompute (18 Dec 2026)

By a fresh subagent with its own code, from the frozen plan, amendment A1 and the raw data only; its report was
returned as text and saved here in substance. Code `recompute_v230e_blind.py`, printed output
`recompute_v230e_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `questions.md`, `amendment.md`; all 128 tests and trainlogs (npz existence and shapes), jobs logs,
`pilot/choice.json`; V2-30d's WARY tests; definition lines of V2-30d's and V2-30c's plans (by grep). Not opened: any
analysis script or output, findings, other recomputes, roundtables, study code, checks, the worklog. No git, no network.

## Data checks: all pass
128/128 tests, trainlogs and brains; headers right (D 14 / 42, H 50, 50 lives, world MIX, blame and caution per arm);
lands 910001-050 in the same order everywhere (V2-30d's lands); 6,400 lives, 0 violations of every consistency check
(ordinary >= 0; took <= offered and <= bites; before + after first harm = bites; deaths by cause = deaths; rates =
1000 x count / t; first bad harm exactly 1 step and first poison harm exactly D steps after the first bite). The old
field `death_poison` means any harm death (= by poison + by bad). MEAN and WARY on Azure, HAZ and SURE on Google.

## Primary and guards
Primary, survival WARY - MEAN: **+0.289 [+0.239, +0.341], 16/16, p 0.000015 (D 14); +0.366 [+0.318, +0.414], 16/16,
p 0.000015 (D 42); Holm pass.**

| guard (WARY - HAZ) | per-life (the plan's) D 14 / D 42 | pooled D 14 / D 42 |
|---|---|---|
| 1 survival (lo > -0.03) | +0.229 (lo +0.188) / +0.341 (lo +0.299): pass | the same |
| 2 poison (hi < 0, cut >= 10%) | -11.11 (-70%) / -10.32 (-70%): pass | -6.93 (-87%) / -8.43 (-89%): pass |
| 3 bad food (hi < +10% of HAZ) | -9.33 / -9.22: pass | -8.21 / -9.53: pass |
| 4 all meals (lo > -20%) | -33.7 (-38%) / -33.1 (-39%): **fail** | -18.8 (-28%) / -21.2 (-30%): **fail** |
| 5 harmless food (lo > -20%) | -13.2 (-25%) / -13.6 (-25%): **fail** | -3.6 (-7%) / -3.3 (-7%): pass |

**Verdict: NO at both delays, in both readings** (guard 4 fails either way). Per-life rates weigh short lives heavily
and the arms differ greatly in short lives (lives under 500 steps: HAZ 239 / 266, MEAN 445 / 535, WARY 161 / 192 of
800). Pooled, about 81% of WARY's lower eating is harmful food; its ordinary food is up 5%; the real cost is the safe
new food (-46% pooled; taken when offered 0.16 vs HAZ 0.35).

## Secondaries (the recompute's)
- **Cross-blame, share on the true cause (by weight):** MEAN 0.90 / 0.88 (10-13% of poison harm blamed on harmless
  food); WARY 0.985 / 0.985; SURE 0.989 / 0.990. Mix-ups between the two harmful foods 0.3-2.9%.
- **Learning each harmful food** (rate per 1,000 before -> after its first harm): HAZ poison 28 -> 7, bad 29 -> 9
  (falls about 70% but stays high); MEAN, WARY and SURE fall to about 1-2. HAZ takes the bad food when offered 0.25 / 0.29,
  more often than the poison: **HAZ only partly learns even the fast harm** (against the plan's expectation).
- **Deaths (800 lives, D 14 / 42):** HAZ 408 / 526, MEAN 456 / 546 (95% before step 300), WARY 225 / 253, SURE 271 / 309.
  WARY's main killer is now the bad food (159 / 161 deaths, early). Against MEAN: poison deaths -160 / -238.
- **First bite:** WARY about twice as late (median about 105-125 vs 45-52); about a third of WARY lives never bite each
  harmful food.
- **Time to trust:** median 1 step for every arm and kind (64-98% of lives eat a neighbouring cell next step):
  uninformative. Gaps above 3 steps: WARY waits about the same long time (150-210 steps) for poison, bad and safe food:
  **one caution rule does not tell fast from slow harm.**
- **pi:** rises to about 0.46, ends 0.394 (0.32-0.46) / 0.407 (0.36-0.46); never vanished.
- **SURE** (diagnostic) survives 0.66 / 0.61, close to WARY (WARY - SURE +0.058 / +0.070, lower bounds +0.014 / +0.018).
- **MEAN survives worse than HAZ** at D 14 (-0.060, hi -0.028): blame on the map without caution hurts in MIX.
- WARY in MIX against V2-30d's WARY (same lands; descriptive): survival -0.205 / -0.249; safe taken when offered 0.16
  vs 0.29.

## Match with the frozen analysis
The primary, guards and verdicts equal the frozen analysis's (`findings_numbers.md`).
