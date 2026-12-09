# V2-13: learning progress that can't be farmed (V2-12 with the record fix) — FROZEN PLAN

**Frozen** 9 Dec 2026 (tag V213-frozen) with **the creator's sign-off** in chat: "ok" (to "Should I write up the fixed
version, freeze it, and launch? I'd keep everything else from V2-12 the same, so the only change is the fix."), after
the round-table `../next_after_V212/roundtable_next_2026-12-09.md` (GPT, Gemini, DeepSeek: unanimous "fix the
learning-progress signal first"). Details not fixed here go into `amendment.md` before the data they touch.

## Why
V2-12 (`../V212/findings.md`): learning-progress curiosity made Bob learn colours faster but survive far worse (0.21-0.25
vs 0.59). Inside view: its signal (fast vs slow running averages) kept paying for repeating already-learned events, so
Bob poked known obstacles and ate below break-even. The council's fix: **pay only for a new record**.

## The one change: the record ("watermark") learning-progress signal
Per (channel, colour[, consequence]) key, per life: the smoothed error = the mean of the last 3 errors of that key
(errors as in V2-12: |outcome − prediction before the update|). At the key's 3rd event its **record** is set to the
smoothed error (no reward). At every later event: reward = max(0, record − smoothed error − 0.05), then record =
min(record, smoothed error). The record never rises, so repeating a known event pays nothing once its record is set,
and each key's total reward in a life is capped by its first record.

## Everything else as V2-12 (`../V212/questions.md`)
Same PN world (hungry home, 6 puzzle + 6 noise tiles), BEST seeds 1-16, 1M steps of adult learning, the same test
lands, measures, margins, bootstrap (seed 20261208 for every interval) and checks, with:
- **New arms:** LP-R (record LP), BOTH-R (half staleness + half record LP), SHAM-R (LP-R's term yoked from seed s+1).
- **Calibration:** k_T and k_F recomputed for the record signal by V2-12's rule (each channel's mean = half of STALE's
  mean on the same 20 calibration lives), written in `amendment.md` before any run.
- **Reference arms reused from V2-12 (same code, seeds and machine, so the same results):** STALE, ERROR, FROZEN.
  The new arms run on **Google**, the machine that ran those, so every comparison is within one machine.
- Primaries as V2-12 with LP-R and BOTH-R in place of LP and BOTH: (1) noise tries, minus ERROR, upper end < 0;
  (2) steps to know every learnable colour, minus STALE, upper end < 0; (3) PN survival, minus STALE, lower end > 0.
  No loss at home vs FROZEN as V2-12. LP-R − SHAM-R on primaries 2 and 3. Also, descriptive: LP-R − LP (V2-12's).

## Checks before data (fixed now)
1. On simulated fixed outcomes (always blocked), the record signal pays once and then 0 forever, however long it runs.
2. On simulated 50/50 events, its total over 1,000 events per key stays below the first record (capped).
3. With the record signal's weight 0, LP-R equals STALE with its weight 0 (as V2-12's check 2).
4. Determinism; the yoked SHAM-R applies the recorded sequence.

## Expected (the assistant, before data)
LP-R pokes known obstacles about as rarely as STALE: 70%. LP-R survives at least as well as STALE (no worse than −0.03):
45%; better (primary 3): 20%. BOTH-R better than STALE: 25%. LP-R still learns colours faster than STALE: 60%.
ERROR touches noise more than LP-R (primary 1): 60%.

## Limits (named now)
As V2-12; the reused reference arms ran a day earlier with identical code (checked by file hashes in `amendment.md`).
