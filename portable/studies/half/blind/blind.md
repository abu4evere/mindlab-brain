# Blind second count: who lives best when he goes away and comes home
Counted 26 Dec 2026 from the raw files, the locked plan and the two worlds, with own code (`blind.py`), own random seed 881726. The full print is `blind_out.txt`. I opened no analysis, no result file, no log, and I met no result of this test. My session shows me the index of the memory folder by itself; it has old-Bob remarks and says that this test runs, no result.

**In one line: all seven rules PASSED (15 of 15 comparisons), the test is not void, so by the plan HERE becomes Bob. Right after a trip he is clearly worse than NEW in steps and in bites, not clearly in walls.**

## 1. The seven rules
Difference = HERE minus the other, middle 95% of 10,000 draws of whole Bobs.

| rule | where | what | HERE | against | difference | needed | |
|---|---|---|---|---|---|---|---|
| 1 | home | steps a life | 164.4 | TODAY 122.1 | +42.3 [+36.1, +48.4] | above 0 | passed |
| 1 | home | steps a life | 164.4 | NEW 117.5 | +46.9 [+41.6, +52.4] | above 0 | passed |
| 2 | home | apples a life | 5.165 | TODAY 3.417 | +1.748 [+1.520, +1.984] | above 0 | passed |
| 2 | home | apples a life | 5.165 | NEW 3.191 | +1.974 [+1.764, +2.189] | above 0 | passed |
| 3 | home | walls per 1,000 chances | 23.98 | TODAY 41.69 | -17.71 [-20.99, -14.69] | 0 or less, upper end under 14 | passed |
| 3 | home | walls | 23.98 | NEW 37.44 | -13.47 [-15.46, -11.38] | same | passed |
| 3 | home | bites | 48.88 | TODAY 78.89 | -30.00 [-36.56, -24.04] | same | passed |
| 3 | home | bites | 48.88 | NEW 92.30 | -43.42 [-48.39, -38.47] | same | passed |
| 4 | after a trip | walls | 31.47 | TODAY 48.64 | -17.17 [-22.32, -12.08] | same | passed |
| 4 | after a trip | bites | 82.72 | TODAY 108.40 | -25.69 [-36.48, -15.75] | same | passed |
| 5 | after a trip | apples a life | 2.544 | TODAY 1.503 | +1.042 [+0.928, +1.155] | above 0 | passed |
| 5 | after a trip | apples a life | 2.544 | NEW 2.382 | +0.162 [+0.048, +0.275] | lower end above -0.5 | passed |
| 6 | school 31-40 | apples a life | 5.335 | NEW 3.318 | +2.017 [+1.732, +2.317] | above 0 | passed |
| 7 | Button World | survived, % | 94.27 | TODAY 92.73 | +1.54 [+0.98, +2.08] | lower end above -5 | passed |
| 7 | Button World | survived, % | 94.27 | NEW 94.57 | -0.30 [-0.83, +0.23] | lower end above -5 | passed |

None is close to its limit. For steps and apples at home and for apples, walls and bites after a trip I also looked at each half of the Bobs alone (360 and 360): against TODAY and NEW each half points the same way as the whole. I did not split rules 6 and 7 or the danger at home.

## 2. Who becomes Bob
HERE. (Nothing goes into the core without the creator's yes; that is the plan's own sentence.)

## 3. Told, whatever it says: right after a trip, HERE minus NEW
| | HERE | NEW | difference | |
|---|---|---|---|---|
| steps a life | 122.4 | 138.1 | -15.7 [-19.6, -11.8] | CLEARLY WORSE |
| walls per 1,000 chances | 31.47 | 28.91 | +2.56 [-1.07, +6.27] | not clear |
| bites per 1,000 chances | 82.72 | 72.82 | +9.90 [+3.05, +16.90] | CLEARLY WORSE |

After each single trip his lives are clearly shorter (-20.4, -14.0, -15.2, -13.3); the bites are clear alone only after the first trip (+17.10 [+3.64, +31.26]).
At home he is ahead of NEW from the very first life on (131.4 against 109.4 steps, +22.1 [+16.1, +28.1]).

## 4. Newborn and lying hunger (48 Bobs, 20 boards, apples a life)
Newborn 0.165 [0.118, 0.217], lying hunger 0.161 [0.101, 0.235], random moves 0.312 [0.279, 0.347].
Newborn minus random -0.148 [-0.205, -0.086]; liar minus random -0.151 [-0.218, -0.075]; newborn minus liar +0.003 [-0.085, +0.084]. The same 48 after school: 4.122.
Neither eats more than random moves; both eat clearly LESS. **Not void.** The plan expected "about as well as random moves" for the newborn: he does about half as well.

## 5. The numbers per arm
Steps / apples a life / walls / bites per 1,000 chances; all intervals, and each exam and each home, are in `blind_out.txt`.

| | HERE | NEW | TODAY | random |
|---|---|---|---|---|
| school 31-40 | 167.7 / 5.335 / 23.14 / 45.87 | 109.9 / 3.318 / 35.22 / 105.69 | 142.8 / 4.617 / 28.46 / 59.85 | - |
| exam after school | 185.9 / 4.389 / 19.95 / 37.95 | 169.8 / 3.342 / 14.62 / 57.46 | 166.2 / 4.047 / 22.70 / 50.82 | 20.0 / 0.336 / 348.50 / 330.37 |
| exam, trip 1 | 112.8 / 2.315 / 32.76 / 97.45 | 133.3 / 2.192 / 28.42 / 80.35 | 101.0 / 1.134 / 56.00 / 107.51 | - |
| exam, trip 2 | 123.3 / 2.435 / 29.78 / 83.91 | 137.3 / 2.242 / 30.43 / 73.86 | 111.5 / 1.509 / 49.22 / 94.83 | - |
| exam, trip 3 | 126.0 / 2.722 / 32.35 / 75.81 | 141.2 / 2.512 / 30.22 / 66.74 | 110.6 / 1.601 / 48.10 / 112.88 | - |
| exam, trip 4 | 127.6 / 2.705 / 30.93 / 77.86 | 140.8 / 2.583 / 26.89 / 72.62 | 111.7 / 1.766 / 42.21 / 119.31 | - |
| four exams | 122.4 / 2.544 / 31.47 / 82.72 | 138.1 / 2.382 / 28.91 / 72.82 | 108.7 / 1.503 / 48.64 / 108.40 | - |
| home 1 | 155.4 / 4.883 / 25.78 / 50.68 | 113.3 / 3.115 / 38.24 / 98.55 | 121.4 / 3.405 / 42.24 / 70.80 | 20.0 / 0.329 / 347.62 / 325.68 |
| home 2 | 166.9 / 5.252 / 23.58 / 47.00 | 116.9 / 3.118 / 37.27 / 93.37 | 124.1 / 3.504 / 40.66 / 74.68 | 20.0 / 0.331 / 350.68 / 337.84 |
| home 3 | 169.4 / 5.296 / 23.26 / 49.35 | 117.9 / 3.197 / 38.49 / 90.55 | 119.5 / 3.412 / 41.30 / 86.48 | 19.8 / 0.339 / 351.99 / 328.03 |
| home 4 | 165.8 / 5.229 / 23.33 / 48.66 | 121.8 / 3.332 / 35.81 / 87.68 | 123.5 / 3.347 / 42.63 / 85.53 | 20.0 / 0.334 / 347.48 / 328.43 |
| all homes | 164.4 / 5.165 / 23.98 / 48.88 | 117.5 / 3.191 / 37.44 / 92.30 | 122.1 / 3.417 / 41.69 / 78.89 | 20.0 / 0.333 / 349.43 / 329.88 |
| Button World, survived % (stays 1-4) | 94.27 (88.86, 95.26, 96.33, 97.09) | 94.57 (88.29, 96.03, 97.09, 97.48) | 92.73 (86.41, 94.07, 95.16, 95.92) | not in the test |

Share of his own school exam apples left after the first trip (all Bobs together): HERE 52.74% [48.70, 57.21], NEW 65.60% [60.57, 70.98], TODAY 28.03% [25.64, 30.58]. HERE minus NEW -12.86 points [-19.60, -6.02] (clearly less), HERE minus TODAY +24.72 [+19.90, +29.78].

## 6. The files
- 2,880 files, 184,665,006 steps, all played again: every hunger value, end and apple count agrees. 0 problems. In every single Snake step my picture of what the move would do (wall, bite, nothing) agreed with what the world then did.
- All parts, lives and life numbers are there; rows and moves add up; every stay in Button World has at least 15,000 steps, and nobody stayed a life longer than needed.
- 24 Bobs lived twice in 4 arms: 96 of 96 files the same (lives, moves, hunger, fingerprint of the last weights); they are the Bobs of `default_rng(3).choice(720, 24)`.
- 2,160 different last weights for 2,160 learning Bobs. File times run from 06:16:37 to 16:55:47, after the lock at 06:16:23, and fit the seconds written in the files (63.8 hours of work on 6 workers).
- Not checkable from the files: that learning was off in the exam, that each exam starts from the school-day state, that each arm really follows its rule, that nobody looked.

## 7. Where the plan was not clear, and what I chose
1. "Newborn and lying hunger": the void rule needs one of them clearly above random AND above the other. If both were equally above random, it would not fire. It did not matter here.
2. "Share kept" is not defined. I took all apples after the trip divided by all apples in the school exam. The mean of each Bob's own share is useless (103.4% for HERE), because Bobs who ate almost nothing in the school exam blow it up.
3. Rule 3 and 4: I tested walls and bites, and each other Bob, separately; all must hold.
4. The first two exam boards are left out for steps, walls and bites too, also for random moves, newborn and liar. With them in, rule 5 gives the same (+1.038, +0.161).
5. "The same boards and the same dice in every arm": true for Snake. In Button World the boards are numbered on, and Bobs who die there need more lives, so from the second trip on 573 of 720 Bobs meet partly other boards in the different arms. The dice are the same only until the arms first choose differently (the middle Bob: move 16 or 17 of his life).

## 8. What a critic could say
1. **Rule 7 is weak.** I let random presses play Button World (1,000 lives, my own extra): they survive 100.0%, mean hunger 0.040. HERE survives 94.27%, and 88.86% on the first trip. So "he can live there" means only "no worse than the other two Bobs"; all three do worse than pressing blindly, and the test had no random arm there.
2. **Danger right after a trip looks better per chance than per life.** Per 1,000 steps lived HERE crashes as often as TODAY (6.11 against 6.17, -0.06 [-0.38, +0.26]) and more often than NEW (4.90, +1.21 [+0.97, +1.46]). More of his exam lives end in a crash: 74.79% against 67.05% (TODAY) and 67.64% (NEW). He starves less (24.79% against 32.77% and 31.93%) and gets into more chances. At home the crash rate per step is clearly lowest for HERE (5.67 against 7.66 and 8.02).
3. **He keeps a smaller share than NEW**, although he ends with a little more apples, because he had learned more. "Forgets less" may be said only against TODAY.
4. **After school he already hits more walls than NEW** in the exam: +5.33 [+1.92, +8.66]. The plan does not ask for it.
5. **At home he is learning.** Longer lives give him more practice (6,575 steps at home against 4,698 and 4,885), so the lead at home is living and learning together, not only what he kept.
6. **Deaths with no way out are not counted as danger**: 3.64% of HERE's lives at home, 0.94% of NEW's, 2.14% of TODAY's. With them in, HERE is still best at home (point 2).
7. **A longer snake has other chances to bite himself.** At the same mix of lengths the result stays: at home -27.05 [-33.12, -21.50] against TODAY, -34.74 [-39.83, -29.85] against NEW; after a trip +11.12 [+5.06, +17.36] against NEW.
8. **It is an average.** At home 71.9% (steps) and 75.1% (apples) of the Bobs do better as HERE than as TODAY; about a quarter do not.
9. **He gets back to his school level, he does not grow much beyond it**: home is 96.8% [92.8, 101.2] of his last ten school lives (NEW 96.1%, TODAY 74.0%); fourth home minus first +0.346 apples [+0.119, +0.578].
10. Two small worlds in one order, one choice of 15,000 steps, a rule made by us and not by Bob: as the plan says itself.

`blind.py replay` makes the cache again (11 minutes); it was deleted after the count.
