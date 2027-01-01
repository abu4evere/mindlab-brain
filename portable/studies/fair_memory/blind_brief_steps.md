# Blind second count of the steps in between
Count from the raw files only. Do not open `count_steps.py`, `design/steps_between_v1.md`, or any result text. Write your own script from scratch.

**Files:** `D:/mindlab/portable/output/steps_between/<level>/<arm>/<bob>.json`; levels none, quarter, half, three, all; arms today, wide, bank, told; bobs 71000216 to 71000239. 480 files: say if one is missing or odd.

**In a file:** `plan` (which rule holds in each part), `ends` (the step at which each part is over), `rules` (the good foods of rule 0 and rule 1), `bites` (step, part, 1 if the food was good at that time), `which` (the food eaten, one number for each bite, same order), `deaths` (step, part, length of the life, 1 if it ended by starving), `brains`.

**For every life-file**, only parts 1 and later (the first part, number 0, does not count):
- survive = 100 times (1 minus starved deaths / all deaths); if nobody died, 100.
- back = for every part whose rule was there in an earlier part: take the first 20 bites of that part (fewer if there are fewer), good bites minus bad bites, divided by 20, times 100; then the mean over those parts.
- bites for 1,000 steps (of parts 1 and later) of four kinds: good under both rules; good under one rule and eaten while it was good; good under one rule and eaten while it was not; good under no rule.

**Then**, over the 24 bobs, mean and a 99 percent interval by a percentile bootstrap over bobs (100,000 draws):
- D(level) = survive of bank minus survive of wide, in pairs, for every level.
- The slope of D over the levels 0, .25, .5, .75, 1 (least squares for each bob, then the mean). Is the interval above 0?
- D(all): above 0? Minus D(quarter): above 0?
- (D(all) minus D(three)) minus one third of (D(three) minus D(none)).

Write: a table of survive, back and brains for every level and arm; the table of bites; the lines above with yes or no; anything odd.
