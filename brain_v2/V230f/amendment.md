# V2-30f amendment (before any study data)

A1 (written 18 Dec 2026, 12:45 EST, by the next session: the session that made the change ran out of usage before writing
it; the code change itself was made before any study job ran).

**The learned window's rule changed: from "the 95th percentile of the last 100 recorded gaps, plus 1" to "the longest gap
recorded at least 5 times in the last 100, plus 1, at most 200" (200 until 20 gaps are recorded; none recorded 5 times:
200).**

Why: a pilot before the study (seed 17, not a study seed, on brain 1's home copy; `pilot/`) showed the frozen rule could
not work. The recorded "largest blamed gap" of a life is often a spurious long gap (HAZ blaming a food eaten long before
a sickness), so the 95th percentile sat near those outliers: w = 116 (delay 14) and 90 (delay 42) at 100k steps, far
above the true delays and on course for the plan's own failure line (w above 150 = NO). The true delay recurs in many
lives; spurious gaps scatter. Counting how often a gap recurs and taking the longest one that recurs (>= 5 of 100) keeps
the plan's intent (a safe upper bound on how long harm takes, adapted to the world; the slowest real harm wins) while
ignoring one-off blames. The check now shows the window settling at 43 at delay 42 (`checks_v230f_Isroil.log`, check 3:
gaps seen include 36-116, window 43).

Nothing else changes: the question, arms, primary, guards, the failure line (mean w above 150 = NO) and the analysis.

Also fixed before data:
- **Jobs:** 64 new (TRUSTX-S/L, TRUST-S/L x 16), 8 reruns (`repro`: WARYX-S/L and WARY-S/L, seeds 1-2) and 64 retests
  (`retest`: the reused WARY brains of V2-30e (MIX) and V2-30d (one-poison) tested on this build, needed for the new
  measures of guard 6 and the n_c = 0 diagnostics). Run on the Azure VM (4 at once) after the checks pass there.
- **Analysis:** `analyse_v230f.py`, committed before data. Rates pooled per brain (the plan's "Rates: pooled"); HAZ-MIX
  for guard 5 taken from V2-30e's tests (its pooled safe food only).
- Checks before data: `check_v230f.py`, 6/6 on the PC with the A1 rule (20,000 steps; `checks_v230f_Isroil.log`).
