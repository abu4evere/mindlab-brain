# V2-31 blind recompute (19 Dec 2026)

By a fresh subagent with its own code, following `recompute_prompt.md` (the frozen plan, the amendments and the raw
files only); its report was returned as text and saved here in substance. Code `recompute_v231_blind.py`, printed output
`recompute_v231_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `recompute_prompt.md`, `questions.md`, `amendment.md`; all 96 test files and 32 retests; trainlogs (pi_final
only); repro npz and trainlogs; V2-30d's WARY npz and trainlogs. Not opened: `analyse_v231.py`, `analysis.json`,
`findings_numbers.md`, findings, roundtable, council, checks, `check_v231.py`, `v231.py`, the pilot, logs, other
recomputes, the worklog, git. No network.

## Data checks: all pass
128/128 files, 50 lives each, headers right, the same lands (910001-050) in every arm; 0 violations in 6,400 lives of
each consistency check; the gate field agrees with the first-cry and first-sickness fields in all 6,400 lives.

## Numbers (match the frozen analysis)
| test | D | WATCH - NOWATCH | 95% CI | - / + | exact p | Holm |
|---|---|---|---|---|---|---|
| P1 avoid | 14 | -0.485 | [-0.573, -0.394] | 16/0 | 1.5e-5 | pass |
| P1 avoid | 42 | -0.410 | [-0.504, -0.316] | 16/0 | 1.5e-5 | pass |
| P2 trust | 14 | +0.008 | [-0.396, +0.408] | 9/7 | 0.485 | fail |
| P2 trust | 42 | -0.071 | [-0.366, +0.247] | 10/6 | 0.665 | fail |

SHAM condition (WATCH - SHAM on P1, upper bound < 0): -0.626 (bound -0.526), -0.598 (bound -0.496): holds.
Guards: survival +0.015 (lo +0.001) / +0.005 (lo -0.010); poison W - 1.25 N -0.700 (hi -0.560) / -0.535 (hi -0.414);
meals -0.775 (lo -1.649 vs -5.07) / -0.684 (lo -1.291 vs -5.06): all hold. Gate 0.586 / 0.608: testable.
**Verdicts: avoid YES at both delays; trust NO at both.** Reuse check: the 4 reruns are bit-identical to V2-30d's
brains (and pi_final equal).

Ambiguities noted (none changes a verdict): the bootstrap seed (other seeds move bounds by <= 0.003); guard 1 on home
survival instead of test survival also passes; guards 2-3 on per-life rates also pass; the gate's looser reading (a seen
poison bite, cry or not) gives 0.84 / 0.87; P1 is the engine's `poison_before_sick` (only its bounds could be checked).
Its notes for the findings: SHAM is worse than NOWATCH (scrambled colours hurt Bob), so the SHAM margin is partly harm
from wrong information; WATCH still beats NOWATCH 16/16. WATCH lives reach a first sickness less often (547 vs 790 of
800 at D14) and sooner (median 70 vs 115): the competing risk the plan named; lives with no sickness count all their
poison bites, so it does not explain the P1 result away.
