# V2-30c findings: blame the meaning, not the move

**Answer: NO at both delays, on survival alone.** Blaming the poison's meaning on the map (the hurt channel's 36
weights) instead of the bite move **ended the general "don't bite"**: Bob ate as much as before (all meals 60.9 / 59.5
vs HAZ 60.8 / 61.4), took safe food next to him far more than with SURE, and on his map the poison's reward went below
zero while safe food kept its value. Poison fell 38% / 54% (per-life rates; 81-82% pooled), and when the poison was next
to him he took it 3-4% of the time. Guards 1-6 all passed. **But survival fell 10 / 12.5 points** (0.825 / 0.795 vs
0.925 / 0.920), so the verdict is NO.

Plan: `questions.md` (tag `V230c-frozen`); `amendment.md` (A1 build notes, the fixed-map value check). Checks 8/8 on
Azure and Google (each blame step changes only the 36 hurt weights). Runs: 36 jobs on Google, 17 Dec 2026, none failed.
Numbers: the frozen `analyse_v230c.py` -> `findings_numbers.md`; `diag_values_v230c.py` -> `diag_values.md`.
**Blind recompute** (`recompute_v230c_blind.md`): the same verdicts; its numbers equal the frozen analysis's under the
frozen definitions (per-life rates, pooled taken / offered); no pass or fail differs under the other reading. Reuse:
SURE reruns bit-identical.

## Primary and guards (MEAN - HAZ unless named)
| | delay 14 | delay 42 |
|---|---|---|
| poison per 1,000 (primary) | -4.08 [-5.59, -2.50], 14/16, p 0.0002: pass | -6.43 [-7.30, -5.59], 16/16, p 0.00002: pass |
| 1 safe / 2 ordinary / 3 all meals | -0.31 / +4.48 / +0.10: all pass | -0.70 / +5.25 / -1.89: all pass |
| 4 poison taken when offered | -0.20: pass | -0.27: pass |
| 5 safe taken when offered, MEAN - SURE | +0.056 (lower +0.040): pass | +0.072 (lower +0.055): pass |
| 6 keeps half of SURE's poison cut | 4.08 vs 3.45: pass | 6.43 vs 4.22: pass |
| 7 survival | **-0.100 (lower -0.126): fail** | **-0.125 (lower -0.154): fail** |

## The map (manipulation check, `diag_values.md`; reward / value at a cell, poison - safe)
HAZ -0.05 / -0.66 and +0.01 / +0.07; SURE -0.54 / -3.7 and -0.53 / -3.3 (with safe food's own reward lowered, 0.77 ->
0.64 / 0.56); **MEAN -1.08 / -4.8 and -1.10 / -4.8, the poison's reward below zero (-0.35) while safe food's stays near
HAZ's (0.72 / 0.74).** The meaning changed, and only the poison's.

## Why Bob died more (the recompute's analysis and Claude's look after the data; not tested)
MEAN died 2.3-2.6 times as often as HAZ (140 / 164 of 800 lives vs 60 / 64). **The lives that end early (median about
220 steps, few meals) carry very high poison rates (21-32 per 1,000); in the lives MEAN survives, poison is 1.4-1.5 per
1,000 against HAZ's 9-11.** So MEAN avoids the poison very well once its memory knows it, but early in a life, before
the memory knows (each life starts with an empty memory, and the first sickness is never blamed), it eats the new foods
freely, gets sick at a moment it cannot afford, and dies. MEAN also eats more ordinary food (+4.5 to +5.3 per 1,000):
its ordinary learning, freed from the general "don't bite", made it a keener eater overall. The keen eater pays for its
first, uninformed bites of a new food.

## Reading (after the data, labelled as such; not tested)
Taste aversion now works as animals have it: the taste becomes bad, eating does not. What is missing is what animals
add before the first bad meal: **caution with new food** (neophobia: rats and children eat only a little of a food they
have never had, and more once nothing bad follows). Next candidates (the creator decides): a written or learned caution
toward colours whose memory is still empty, fading as safe experience accumulates; or the blame as a reward at the bite,
TVT's way (`D:/mindlab/PRIOR_WORK.md`), which may also temper the early bites.
