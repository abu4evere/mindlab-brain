# Blind second count of the bigger networks
Count from the raw files only. Do not open `count_big.py`, `count_plain.py`, `count_steps.py`, `count_mend.py`, `design/bigger_networks_v1.md`, `design/plain_learner_v1.md`, or any result text. Write your own script from scratch.

**Files:** `D:/mindlab/portable/output/bigger_networks/<level>/<arm>/<bob>.json`; levels none, quarter, half, three, all; arms one64, one256, one1024, bank64, bank256, bank1024, told64, told1024, onetold64, onetold1024; bobs 71000288 to 71000311. 1,200 files: say if one is missing or odd.

**In a file:** `plan` (which rule holds in each part), `ends` (the step at which each part is over), `bites` (step, part, 1 if the food was good at that time), `deaths` (step, part, length of the life, 1 if it ended by starving), `brains` (how many networks at the end), `switched` (the steps at which the bank changed its network), `rate`, `weights` (of one network).

**For every life-file**, only parts 1 and later (the first part, number 0, does not count):
- survive = 100 times (1 minus starved deaths / all deaths); if nobody died, 100.
- back = for every part whose rule was there in an earlier part: take the first 20 bites of that part (fewer if there are fewer), good bites minus bad bites, divided by 20, times 100; then the mean over those parts.

**Then**, over the 24 bobs, mean and a 99 percent interval by a percentile bootstrap over bobs (100,000 draws), always in pairs (the same bob in both arms). Levels count as 0, .25, .5, .75, 1. A slope is the least-squares slope over the five levels for each bob, then the mean.
1. slope of (bank1024 minus one1024) in survive: above 0?
2. at all: bank64 minus one1024: above 0?
3. at a quarter: one1024 minus bank1024: above 0?
4. at all: one1024 minus one64: above 0?
5. slope of (bank256 minus one1024): above 0?
6. at all: told1024 minus onetold1024: above 0?

Beside them, without a yes or no: the slope of (bank64 minus one64) and of (bank256 minus one256); (onetold1024 minus one1024) at all; for the three banks at every level: how many networks, switches in a life, and how many of them come within 300 steps after a change (`ends` without the last).

Write: a table of survive and one of back for every level and arm; the six lines with yes or no; rate and weights of every arm (one value each?); anything odd.
