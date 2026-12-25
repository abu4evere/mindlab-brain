# Blind second count of "the cure for forgetting": what the counter gets
Written 25 Dec 2026, about 15:20, before anybody has looked at a result.

**Task.** From the raw files alone and the locked plan, count everything the plan decides, with your own code. Nobody tells you what the first analysis says, also not whether you agree with it.

**You may read:** this brief; `design/portable_brain/study_forgetting_cure_frozen.md` (the locked plan); the raw files in `portable/output/forgetting_cure/*.npz`.
**Do not open:** `analyse_cure.py`, `check_analysis.py`, any `*_out.txt`, `sound.json`, `papers/`, `ABU_TODO.md`, other findings or drafts, git history. If you see a result of this test somewhere, stop and say so.
**Write only in** `portable/studies/forgetting_cure/blind/`: `blind.py`, `blind_out.txt`, `blind.md`. Change nothing else, commit nothing, use no network. At most 4 processes.

## The files
`{arm}_{seed}.npz`, 8 arms x 960 Bobs (seeds 3000-3959) = 7,680 files. Arms: `today, new, big, small, own, newborn_new, newborn_big, random`.
- `lives`: one row per life, in the order lived: part, number of the life within its part (from 0), steps, how it ended, apples eaten.
  Parts: 0 school, 1 exam after school, 2 Button World, 3 exam after Button World, 4 the ten lives at home. Ends: 0 survived, 1 starved, 2 wall, 3 bit himself, 4 board full. In Button World a life ends 0 or 1, and the apples column is 0. Newborns have only part 2; `random` has no part 0.
- `moves`: every action, one per step, all lives one after the other. Snake: 0 left, 1 straight on, 2 right.
- `fate`: one row per step, what each of the three Snake actions would have done at that moment: 0 nothing bad, 1 wall, 2 his own body; 9 in Button World.
- `need`: hunger before every move.
- `info`: a JSON text, among other things `seed`.

## What to count (the definitions are in the plan, section "Made exact at the lock")
1. The six rules, for NEW against TODAY and BIG against TODAY: value, 95% interval, passed or not. Draw whole Bobs 10,000 times, the same Bobs in both arms; use your own random seed, not the plan's.
2. Who becomes Bob, by the plan's table.
3. Each sentence of "What we may say": allowed or not, with the interval it hangs on.
4. The numbers themselves, per arm with intervals: apples per life after school and after the trip, share kept, wall and bite crashes per 1,000 chances in the second exam, lives survived in Button World.
5. An own check of the files: all there, rows and moves add up, every Bob at least 15,000 steps in Button World, NEW and SMALL the same in school and first exam.
6. Say where the plan was not clear to you and what you chose. Say anything that looks odd in the data.
Give values with one decimal more than you would tell people.
