# Build report: two houses, step 1 (23 Dec 2026)

Plan: `design/portable_brain/study_two_houses_frozen.md`. Written before any of the 48 Bobs was born.

| file | what |
|---|---|
| `portable/worlds/two_houses.py` | the world (new file, nothing old changed) |
| `run_houses.py` | one Bob, one arm. Uses today's Bob and NEW from `studies/forgetting_cure/brain.py`, unchanged |
| `analyse_houses.py` | the frozen rules, then what is only described |
| `check_build.py` | the checks, on throwaway Bobs 1180-1183 |

**Checks:** all fine (`check_build_out.txt`, 5,000 steps per house). The first round at full length (15,000 steps, `check_build_out_full_length.txt`) had one "no": my made-up group "some better, some worse" was made wrongly. By the frozen rule the right answer for it was "it fades a little", which is what the analysis said. I made a new group; the analysis was not touched.
**My claim holds:** with one body, NEW and SMALL are the same Bob, every move and the last weights.

**How the exam is taken.** A second Bob gets the first one's weights, inner state and dice of that day, learning off. The first one is not touched: with and without exams he makes the same moves. Before each of the 40 rooms the copy gets the inner state and dice of that day again.
**A small slip in the paper sums of the twin rooms** (`tiny_cradle_sums_twins.py`): there an eaten food came back as the other kind. It does not touch the first bite, the only thing those sums count. In the real world file the same kind comes back.
**Time:** 28 full-length runs in 148 s with 6 workers, so about 30 minutes for the 48 Bobs. The limit was two hours.
Nobody has looked at how well the throwaway Bobs did; the check throws those words away.

Order: `run_houses.py run 6 1`, `run_houses.py again 6 1`, `analyse_houses.py sound 1`, `analyse_houses.py 1`, blind recompute, findings.
