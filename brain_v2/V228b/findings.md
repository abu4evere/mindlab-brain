# V2-28b findings: delayed poison that truly costs (16 Dec 2026)

**Status: final. The blind recompute matches every number** (`recompute_v228b_blind.md`: a fresh session that read
only the frozen plans and the raw files, never the analysis script; every mean, interval and p identical; data checks
clean: 96 files, 50 lives each, lands 910001-050, D 14 / 42, H 50). Plan `questions.md` (tag V228b-frozen; the creator's
"yes go ahead with V2-28b"); notes `amendment.md` (A1: the pilot chose H = 50, so a poison bite is +30 now and −50
later, a net loss of 20). Numbers `findings_numbers.md` (the frozen `analyse_v228b.py`, committed before data). Runs:
Oracle seeds 1-11 (66 jobs), Google 12-16 (30), 0 failures.

## Answer: no, again. A poison that truly costs did not make Bob eat it less, at either delay.

| primary (16 seeds) | MEM − NOW, poison bites per 1,000 | seeds −/+ | p | after Holm |
|---|---|---|---|---|
| D_short = 14 | −0.465 [−1.200, +0.184] | 8 / 8 | 0.093 | no |
| D_long = 42 | +0.193 [−0.705, +1.072] | 8 / 8 | 0.661 | no |
Guards hold (safe bites MEM − NOW −0.17 and −0.16, far inside −2.4). Expected before data: MEM fewer at D_short 55%,
at D_long 40%; every arm eats less poison than in V2-28 75% (no: all six V2-28b − V2-28 intervals include 0).

| arm | poison /1000 | safe /1000 | survival | hurt(poison) | hurt(safe) | home |
|---|---|---|---|---|---|---|
| NOW-S | 11.89 | 12.20 | 0.936 | 0.002 | 0.010 | 0.983 |
| MEM-S | 11.43 | 12.03 | 0.939 | 0.444 | 0.126 | 0.989 |
| SHUF-S | 11.46 | 11.73 | 0.939 | 0.219 | 0.174 | 0.984 |
| NOW-L | 12.31 | 12.17 | 0.905 | 0.005 | 0.012 | 0.989 |
| MEM-L | 12.51 | 12.01 | 0.897 | 0.319 | 0.157 | 0.975 |
| SHUF-L | 12.12 | 12.04 | 0.909 | 0.208 | 0.188 | 0.981 |

1. **The cost was real:** survival fell from about 0.99 in V2-28 to 0.90-0.94.
2. **Knowing, again:** the meal memory blames the right food in all 16 seeds (poison − safe hurt +0.32 at D 14, +0.16
   at D 42); the shuffled control barely (+0.05 / +0.02); "hurt now" not at all.
3. **But not caring:** every arm eats the poison as often as the safe food (about 11.4-12.5 per 1,000 each).
4. **No self-testing:** pass-up after a sickness (0.55-0.57) is lower than in the both-safe copy (0.63-0.64).
5. **Home skills kept:** no loss against V2-27's HURT brains in any arm (MEM-L the closest, −0.015).

## Post hoc (after the data; labelled as such): it is the brain, not the reflex, that takes the poison
`posthoc_reflex.py` (seeds 1-4, the first 10 test lands): of about 1,050-1,210 poison bites per arm, the hunger reflex
took 0-2; the brain chose the rest. The assistant had suspected the reflex (it walks to any remembered food); that guess
was wrong. The brain itself walks to the poison while its map shows the poison's hurt.

## What it means (the assistant's reading)
- With V2-28 this makes two clean negatives: a correct, learned "this food hurts" signal, shown to the planner as its
  own map channel, does not change what Bob eats, whether the poison is cost-free (V2-28) or costly (V2-28b).
- In V2-27 the same channel worked when the harm came **at once**. So the wall is in the delay: actor-critic learning
  with discount 0.97 does not connect "walked onto the hurt-coloured food" with a loss 14-42 steps later strongly
  enough to turn the channel's weight negative. Knowing is in the table; caring would have to come from the reward
  learning, and the delay starves it.
- The creator's note fits ("main factor ... the mistake's cost effect"), with a twist: the cost must also be **felt
  close to the act**. Candidates for later (nothing chosen): make the predicted hurt felt now, as V2-17 did for hunger
  (a forecast of sickness that hurts when Bob approaches the blamed colour); or a hurt reflex that the table drives
  (V2-27's adaptive body).

## Limits
One poison, one safe food; Bob alone; D fixed within a world; 1M adult steps; the credit rules are written, not
learned; the post-hoc count covers 4 seeds and 10 lands.
