# The cure for forgetting: how the test was built and checked (23 Dec 2026)

Plan: `design/portable_brain/study_forgetting_cure_frozen.md` (locked in 6052c19b, before this code). The runner and the analysis were committed in d8552e05. **No test Bob (3000-3959) has been born.** The long run waits for the creator's yes.

## The pieces
| file | what it does |
|---|---|
| `core.cpp` | copy of today's engine with four switches: bigger predictor and scorer, own predictor and scorer per body, even reliving, refreshed inner states |
| `brain.py` | the five versions of Bob; `python brain.py` builds the engine |
| `run_cure.py` | one Bob, one arm; saves every move; can be stopped and started again |
| `analyse_cure.py` | first "is the record sound?", then the six rules, who becomes Bob, what we may say |
| `check_build.py`, `check_analysis.py` | the checks below; what they printed is in the `*_out.txt` files |

The practice runs used several scripts stacked on each other. This is one clean version, so it had to prove that it is the same thing.

## Checks of the build (`check_build_out.txt`: all ok)
1. **Same as the practice runs:** 3 practice Bobs (1900-1902), five versions: both exams and Button World give the very same numbers.
2. **Same as a slow Python brain written apart:** the same moves through all five parts of the test, for every version (short plan, small memory).
3. **TODAY is today's Bob:** the same moves and the same last weights as the real engine, bit for bit.
4. **The exam leaves no trace:** without exams he lives the same lives and ends with the same weights.
5. What lived before in the same program does not matter. 6. A file cut off by a crash is not taken for a finished run. 7. Played again from the saved moves alone, every life is the same.

## Checks of the analysis (`check_analysis_out.txt`: all ok)
- 13 made-up worlds with known answers: every ending of the table, and each of the six rules failing alone. All decided as the plan says.
  In the first try one of the 13 said "wrong". The answer I had set was wrong, not the analysis: with made-up Bobs who all behave alike the interval was so narrow that 76% kept did clear the 75% line. The case now sits closer to the line.
- 1,500 draws counted a second way, one Bob at a time, give the same numbers.

## The rehearsal (`check_rehearsal_out.txt`: all ok)
8 practice Bobs (1900-1907) went the whole way: run, two of them live again, "is the record sound?", analysis. Then six spoiled copies of the record (one move, one need, one apple, other last weights, a wrong school, a missing run). All six were refused.

## Time
- First measure: 14.8 hours. The runner let other programs go first, and on this PC that alone made every run almost twice as slow (measured side by side: 5.5 and 5.9 s against 11.4 and 11.8 s). That line is taken out; 16 runs repeated without it gave the same moves and the same last weights.
- **Now: about 30 seconds per Bob with 6 workers, so about eight hours for 960 Bobs,** if the PC does nothing else heavy and does not slow down from heat. About 0.1 GB on the disk.

## The order when the yes comes
Windows memory test -> `python run_cure.py run 6` -> `python run_cure.py again 6` (24 Bobs live twice, about 12 minutes) -> `python analyse_cure.py sound 6` -> `python analyse_cure.py` -> a blind recompute -> findings.

## 24 Dec 2026, 02:20: could the cloud machine do it?
Point 8 of the locked plan: a rented machine may help if it first gives the same moves as this PC. Tried on the Azure machine (`check_cloud.py`): three practice Bobs, all eight arms, 24 runs, 559,182 steps.
- 23 of 24 runs: every life, move, need and fate the same. The last weights differ a little everywhere (in one run looked at closely: by less than 0.000000001), because the two processors round differently.
- **One run (BIG, Bob 1901) took another move at step 16,731** and went another way from there.
- So it does **not** give the same moves, and by the plan the big test may not run there. It was switched off again. No test Bob was born. The PC today still gives its own practice life of 23 Dec, bit for bit.
- What stays: the Windows memory test, then the PC. Or the creator changes point 8 before any test Bob is born: other rounding is not a mistake, only another equally good life, as long as all arms of a Bob run on one machine.

## The run stood still for four hours (24 Dec 2026)

The test began on the rented machine at 10:43 (New York time). After 160 runs, at 10:58, it stood still, and nobody noticed until 14:49, because the watcher only asked whether the program was alive.

- **Why:** `run_cure.py` lets every worker retire after 40 runs. In Python 3.12 the pool can then forget to hire new ones and wait for ever. 4 workers x 40 = 160. The trial had only 24 runs, so it never got there. A pool of the same kind with trivial work stops in the same way on that machine (4 workers x 5 = 20 of 60); without the retirement it ends.
- **What was changed:** the pool only. `run_cloud.py` calls the same functions of the unchanged `run_cure.py`, with workers that stay. The locked plan, the brains, the worlds, the seeds and the analysis are as they were.
- **Check:** all eight lives of Bob 3000 were lived again with `run_cloud.py` in another folder; every move, need, fate and last weight is the same.
- The 160 runs that were done are kept: they are 20 whole Bobs, all eight arms. The test went on from there at 14:51. No result was looked at.
- The 24 Bobs drawn by lot live again with `run_cloud.py` too.
