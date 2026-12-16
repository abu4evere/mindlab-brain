# V2-28 findings: delayed poison — Bob knew, but did not act (final, 15 December 2026)

Plan `questions.md` (V228-frozen; the creator's idea and "yes go ahead"), round-table `roundtable_v228_2026-12-15.md`,
amendment A1 (pilot: D_short 14, D_long 42, H 30), frozen analysis `analyse_v228.py` (`findings_numbers.md`,
`analysis.json`). 96 jobs, 0 failures (Oracle seeds 1-11, Google 12-16). **Blind recompute** (`recompute_v228_blind.md`,
a fresh subagent blind to the analysis script): every number matches.

## Answer: NO at both delays. MEAL-MEMORY learned which food made Bob sick, but he did not eat it any less.

| poison bites per 1,000, MEM − NOW | mean [95%] | seeds lower | one-sided p |
|---|---|---|---|
| D_short = 14 | −0.153 [−0.454, +0.127] | 10 of 16 | 0.146 |
| D_long = 42 | +0.173 [+0.013, +0.326] | 4 of 16 | 0.983 (MEM slightly *more*) |

1. **He knew.** At the end of a life MEAL-MEMORY's table rated the poison as hurting far more than the safe food (poison −
   safe +0.280 at D 14, +0.141 at D 42; all 16 seeds at both delays). NOW's table blamed nothing (about 0.00-0.01 for both;
   the cell he stood on when sick was never the food). SHUF's gap was tiny (+0.03, +0.01). **The memory did its job.**
2. **He did not act.** Poison and safe food were eaten at the same rate in every arm (about 11.5-12.3 per 1,000 each);
   MEM − SHUF no difference. Survival 0.988-0.994 everywhere.
3. **Why (named in A1 before data):** the pilot's rule picked H = 30, exactly one meal: a poison bite gives +30 now and
   costs 30 later, so it costs Bob nothing overall. His reward gave him no reason to use what he knew. In V2-27 the poison
   gave no food and hurt at once, and the same "hurt" channel changed his behaviour completely.
4. **No self-testing:** after a sickness he passed up new food slightly *less* often than in a both-safe copy of the same
   lands (0.49-0.52 vs 0.53-0.56).
5. **Nothing lost at home:** home survival within 0.005 of V2-27's HURT brains in every arm.

## What it means
Knowing is not caring. A correct belief ("this food made me sick") changes behaviour only when acting on it pays.
Next steps this suggests: repeat with a poison that costs more than it gives (H above one meal), and read Bob's wanting
map (V2-21's reader) to see whether "hurts" enters his planning at all.

## Limits
H = 30 energy-neutral (the frozen pilot rule's pick); one poison, one safe food; Bob alone; the credit rule is written.

## From the inside (post-hoc read, the creator's request after the findings; `read_hurt.py`, `read_hurt_output.txt`)
How much "hurts" (map channel 6) pulls each brain's wanting (half-hungry Bob), against the food channel's pull (about +0.75):
V2-27's HURT brains −0.58 (16/16 below 0); V2-28 MEM −0.06 (D 14) and −0.03 (D 42) (15/16 below 0); SHUF −0.02, −0.01;
NOW +0.03, +0.00. **The meal-memory brains point the right way in almost every seed, but about ten to twenty times more
weakly than when harm was immediate and real**: with the poison's table value near 0.4, its push away (about −0.02) is
lost against the food pull (+0.75). This matches the reading above: with an energy-neutral poison, learning gave "hurts"
almost no weight.
