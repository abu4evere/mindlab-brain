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
