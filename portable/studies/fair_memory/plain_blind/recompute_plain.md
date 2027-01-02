# Blind second count of the plain learner

Every number below was printed by `recount.py` from the raw files. Files read: 1200 of 1200. Bootstrap: percentile, over the 48 bobs, 100,000 draws, numpy default_rng, seed 20270101 (started again for every line, so all lines use the same draws); 99 percent interval = the 0.5 and 99.5 percentiles.

## Survive, back, brains (mean over 48 bobs)

| level | arm | survive | back | brains |
|---|---|---|---|---|
| none | single | 95.26 | 85.36 | 1.00 |
| none | wide | 95.24 | 84.22 | 1.00 |
| none | wide_store | 94.52 | 86.82 | 1.00 |
| none | bank | 95.28 | 85.36 | 1.23 |
| none | told | 79.96 | 80.05 | 2.00 |
| quarter | single | 85.29 | 68.91 | 1.00 |
| quarter | wide | 87.31 | 71.09 | 1.00 |
| quarter | wide_store | 86.02 | 72.50 | 1.00 |
| quarter | bank | 74.39 | 58.12 | 2.27 |
| quarter | told | 80.10 | 81.09 | 2.00 |
| half | single | 62.62 | 51.61 | 1.00 |
| half | wide | 65.99 | 50.00 | 1.00 |
| half | wide_store | 63.20 | 52.40 | 1.00 |
| half | bank | 67.18 | 42.34 | 2.69 |
| half | told | 83.09 | 79.95 | 2.00 |
| three | single | 30.37 | 22.76 | 1.00 |
| three | wide | 32.72 | 24.01 | 1.00 |
| three | wide_store | 33.07 | 25.05 | 1.00 |
| three | bank | 60.05 | 40.94 | 2.92 |
| three | told | 81.17 | 80.89 | 2.00 |
| all | single | 5.02 | -17.03 | 1.00 |
| all | wide | 5.66 | -17.55 | 1.00 |
| all | wide_store | 4.62 | -17.45 | 1.00 |
| all | bank | 52.05 | 30.73 | 3.35 |
| all | told | 83.01 | 80.99 | 2.00 |

The same with 99 percent intervals:

| level | arm | survive | back |
|---|---|---|---|
| none | single | 95.26 [93.00, 97.32] | 85.36 [82.40, 87.97] |
| none | wide | 95.24 [93.02, 97.11] | 84.22 [81.72, 86.56] |
| none | wide_store | 94.52 [92.34, 96.51] | 86.82 [84.32, 89.22] |
| none | bank | 95.28 [93.18, 97.21] | 85.36 [82.19, 88.18] |
| none | told | 79.96 [76.07, 83.73] | 80.05 [77.40, 82.71] |
| quarter | single | 85.29 [81.39, 88.88] | 68.91 [65.16, 72.50] |
| quarter | wide | 87.31 [83.63, 90.56] | 71.09 [67.24, 74.74] |
| quarter | wide_store | 86.02 [82.49, 89.29] | 72.50 [69.84, 75.16] |
| quarter | bank | 74.39 [70.12, 78.44] | 58.12 [53.44, 62.86] |
| quarter | told | 80.10 [76.41, 83.66] | 81.09 [78.07, 83.80] |
| half | single | 62.62 [58.73, 66.37] | 51.61 [47.14, 55.94] |
| half | wide | 65.99 [62.18, 69.92] | 50.00 [45.47, 54.32] |
| half | wide_store | 63.20 [58.73, 67.52] | 52.40 [48.96, 55.99] |
| half | bank | 67.18 [61.49, 72.71] | 42.34 [38.23, 46.35] |
| half | told | 83.09 [79.74, 86.52] | 79.95 [76.98, 82.81] |
| three | single | 30.37 [26.90, 34.03] | 22.76 [18.28, 27.29] |
| three | wide | 32.72 [28.79, 36.78] | 24.01 [19.43, 28.65] |
| three | wide_store | 33.07 [29.67, 36.74] | 25.05 [20.68, 29.48] |
| three | bank | 60.05 [52.92, 66.80] | 40.94 [35.16, 46.09] |
| three | told | 81.17 [77.30, 84.99] | 80.89 [77.92, 83.70] |
| all | single | 5.02 [3.98, 6.08] | -17.03 [-21.82, -12.24] |
| all | wide | 5.66 [4.53, 6.88] | -17.55 [-22.29, -12.92] |
| all | wide_store | 4.62 [3.54, 5.81] | -17.45 [-20.62, -14.27] |
| all | bank | 52.05 [44.08, 59.79] | 30.73 [20.42, 39.84] |
| all | told | 83.01 [79.38, 86.63] | 80.99 [78.28, 83.39] |

## Bites for 1,000 steps (parts 1 and later)

| level | arm | good under both | one rule, while good | one rule, while not | under no rule | all |
|---|---|---|---|---|---|---|
| none | single | 84.90 | 0.00 | 0.00 | 6.69 | 91.59 |
| none | wide | 88.09 | 0.00 | 0.00 | 6.60 | 94.69 |
| none | wide_store | 86.66 | 0.00 | 0.00 | 6.23 | 92.88 |
| none | bank | 85.70 | 0.00 | 0.00 | 6.64 | 92.34 |
| none | told | 69.24 | 0.00 | 0.00 | 7.80 | 77.04 |
| quarter | single | 60.33 | 5.34 | 6.65 | 4.74 | 77.07 |
| quarter | wide | 63.76 | 5.42 | 6.78 | 4.76 | 80.72 |
| quarter | wide_store | 63.16 | 5.15 | 6.83 | 4.75 | 79.89 |
| quarter | bank | 53.26 | 8.90 | 4.99 | 5.55 | 72.70 |
| quarter | told | 51.27 | 17.47 | 1.91 | 5.57 | 76.23 |
| half | single | 39.43 | 11.38 | 13.23 | 3.08 | 67.12 |
| half | wide | 43.24 | 11.04 | 13.45 | 3.30 | 71.03 |
| half | wide_store | 42.48 | 11.13 | 13.83 | 3.20 | 70.64 |
| half | bank | 32.45 | 27.83 | 6.34 | 3.94 | 70.55 |
| half | told | 33.83 | 35.13 | 3.82 | 3.63 | 76.41 |
| three | single | 21.03 | 17.04 | 20.03 | 1.54 | 59.64 |
| three | wide | 22.11 | 18.06 | 20.53 | 1.62 | 62.32 |
| three | wide_store | 22.40 | 18.28 | 21.32 | 1.49 | 63.49 |
| three | bank | 16.18 | 42.91 | 8.41 | 2.02 | 69.52 |
| three | told | 17.36 | 51.73 | 5.65 | 1.84 | 76.59 |
| all | single | 0.00 | 24.99 | 29.12 | 0.00 | 54.11 |
| all | wide | 0.00 | 26.86 | 29.10 | 0.00 | 55.96 |
| all | wide_store | 0.00 | 27.16 | 30.46 | 0.00 | 57.63 |
| all | bank | 0.00 | 55.89 | 11.90 | 0.00 | 67.78 |
| all | told | 0.00 | 68.69 | 7.67 | 0.00 | 76.36 |

## The lines

| line | mean | 99 percent interval | above 0? |
|---|---|---|---|
| D(none) = survive, bank minus wide | 0.03 | [-2.47, 2.51] | no |
| D(quarter) = survive, bank minus wide | -12.92 | [-18.94, -6.83] | no (whole interval below 0) |
| D(half) = survive, bank minus wide | 1.19 | [-4.77, 7.04] | no |
| D(three) = survive, bank minus wide | 27.32 | [18.22, 36.05] | yes |
| D(all) = survive, bank minus wide | 46.39 | [38.60, 54.02] | yes |
| slope of D over the levels | 53.19 | [45.46, 60.66] | yes |
| D(all) minus D(quarter) | 59.31 | [50.22, 68.04] | yes |
| slope of (told minus wide), survive | 96.37 | [90.55, 101.80] | yes |
| slope of (bank minus wide_store), survive | 52.78 | [45.02, 60.35] | yes |

Not asked, for reading the slopes: the same differences at each level.

| line | mean | 99 percent interval | above 0? |
|---|---|---|---|
| told minus wide, none | -15.29 | [-19.63, -10.99] | no (whole interval below 0) |
| told minus wide, quarter | -7.20 | [-12.12, -2.23] | no (whole interval below 0) |
| told minus wide, half | 17.10 | [10.94, 23.25] | yes |
| told minus wide, three | 48.45 | [42.58, 54.19] | yes |
| told minus wide, all | 77.35 | [73.78, 81.00] | yes |
| bank minus wide_store, none | 0.76 | [-1.94, 3.50] | no |
| bank minus wide_store, quarter | -11.63 | [-17.80, -5.58] | no (whole interval below 0) |
| bank minus wide_store, half | 3.98 | [-1.56, 9.87] | no |
| bank minus wide_store, three | 26.97 | [18.31, 35.34] | yes |
| bank minus wide_store, all | 47.43 | [39.46, 55.28] | yes |

## Switches of the bank

| level | switches a life, all parts | of them in parts 1 and later | within 300 steps after a change | share of all | total switches | total within 300 |
|---|---|---|---|---|---|---|
| none | 0.27 | 0.08 | 0.04 | 15.4% | 13 | 2 |
| quarter | 3.52 | 3.33 | 1.81 | 51.5% | 169 | 87 |
| half | 5.48 | 5.29 | 4.27 | 77.9% | 263 | 205 |
| three | 5.52 | 5.33 | 4.67 | 84.5% | 265 | 224 |
| all | 5.46 | 5.27 | 4.50 | 82.4% | 262 | 216 |

Counting 300 itself in or out changes 1 switches. Steps from the last change to a switch, all levels: {'first part': 45, 'over 1000': 85, '101-300': 197, '301-1000': 108, '0-100': 537}.

## Checks

- Missing or wrongly named files, wrong lengths: none.
- bites not in order of steps: 0
- bites whose part does not fit ends: 0
- bites whose good mark does not fit the rule: 0
- bites of an unknown food: 0
- deaths whose part does not fit ends: 0
- deaths whose length does not fit the last death: 0
- deaths with a strange mark: 0
- bank files with more brains than switches + 1: 0
- Same plan and ends for one bob in all 25 files: True; different worlds among the 48 bobs: 48.
- Shortest part 1501 steps, longest 2498.
- plan: {'[0, 1, 0, 1, 0, 1]': 1200}
- size kinds each seen: {'(10, 8, 1, False)': 1200}
- foods shared by the two rules, none: {4: 240}
- foods under no rule, none: {4: 240}
- longest starved life: {'max': 600}
- length of lives not ended by starving: {600: 17526}
- brains, single: {1: 240}
- brains, wide: {1: 240}
- brains, wide_store: {1: 240}
- brains, bank: {2: 96, 1: 37, 4: 33, 3: 67, 5: 6, 6: 1}
- brains, told: {2: 240}
- foods shared by the two rules, quarter: {3: 240}
- foods under no rule, quarter: {3: 240}
- foods shared by the two rules, half: {2: 240}
- foods under no rule, half: {2: 240}
- foods shared by the two rules, three: {1: 240}
- foods under no rule, three: {1: 240}
- foods shared by the two rules, all: {0: 240}
- foods under no rule, all: {0: 240}
- Groups of files with the very same bites and deaths: 37. By folders: {'none/bank = none/single': 37}.
- First part (bites) the same at all 5 levels, number of bobs of 48: {'single': 48, 'wide': 48, 'wide_store': 48, 'bank': 48, 'told': 48}.
- Switches written in arms other than bank: none.
- Files where nobody died in parts 1 and later: 0.
- Returning parts with fewer than 20 bites: 0; by folder {}; the fewest: [].
- Longest stretch without a bite (steps, from step, file): [(620, 2069, 'three/bank/71000255'), (517, 1413, 'three/bank/71000241'), (517, 1413, 'quarter/bank/71000241'), (517, 1413, 'none/bank/71000241'), (517, 1413, 'half/bank/71000241'), (517, 1413, 'all/bank/71000241'), (482, 4762, 'half/bank/71000242'), (443, 2228, 'all/told/71000278')]. Files with a stretch over 500 steps: 6, by arm {'bank': 6}; over 1,000: 0.
- Starved deaths / all deaths in parts 1 and later, summed over bobs: none single 39/819, wide 40/825, wide_store 47/828, bank 39/820, told 186/903; quarter single 131/867, wide 115/866, wide_store 126/867, bank 246/933, told 185/897; half single 390/1019, wide 347/996, wide_store 385/1017, bank 348/1005, told 154/888; three single 1068/1506, wide 957/1397, wide_store 944/1391, bank 464/1079, told 173/888; all single 2805/2947, wide 2600/2750, wide_store 2728/2854, bank 665/1238, told 156/884.
- Parts that enter "back" in one file: {4.0: 1200}.
- If at level none part 1 is also taken as a rule that was there before (the two rules have the same foods), back at none is: single 82.92, wide 84.00, wide_store 86.08, bank 82.71, told 68.96. Other levels change by at most 0.00.
- Lives marked as starved at exactly 600 steps, the full length: 7 (counted as starved).
- Slope of D worked out a second way (numpy polyfit): largest difference for one bob 1.4e-14. Its interval with another seed (20270102, 50,000 draws): [45.48, 60.55].

## How unclear points in the brief were read

- A death belongs to the part written in the file, which is the part where the life ended, even if the life began in the part before. The life still going at the end of the file is not a death and is not counted.
- "The rule was there in an earlier part" is read by the number of the rule in `plan`, so parts 2 to 5 count, at every level. At none the two rules are the same foods; the other reading is given under Checks.
- Back is always divided by 20. No returning part had fewer than 20 bites, so this changed nothing.
- Bites for 1,000 steps: divided by the steps of parts 1 and later (last of `ends` minus first of `ends`), for each bob, then the mean over bobs.
- The slope is survive points for a full step of the level from 0 to 1.
- Switches a life are given for the whole file and for parts 1 and later. "Within 300 steps after a change" means 0 to 300 steps after one of `ends` without the last, both counted.
- "Above 0: yes" means the lower end of the 99 percent interval is above 0. No correction for the number of lines.
