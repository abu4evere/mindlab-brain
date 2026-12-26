# Blind second count of "who lives best when he goes away and comes home": what the counter gets
Written 26 Dec 2026, about 17:47. The first analysis has run; the counter is told nothing about it.

**Task.** From the raw files alone and the locked plan, count everything the plan decides, with your own code. Nobody tells you what the first analysis says, also not whether you agree with it.

**You may read:** this brief; `design/portable_brain/study_who_lives_best_frozen.md` (the locked plan); the raw files in `portable/output/half_test/` (`*.npz`, `trial/*.json`) and `portable/output/half_test_again/*.npz`; the two worlds `portable/worlds/snake.py` and `portable/worlds/buttons.py`, and `portable/body.py`.
**Do not open:** anything else in `portable/studies/half/` (above all `analyse_half.py`, `check_test.py`, any `*_out.txt`), `portable/output/half_test_result.txt`, `portable/output/half_test_sound.log`, `portable/output/half_test/counts.json`, `*.log`, `papers/`, `ABU_TODO.md`, other findings, looks or drafts, `D:\acl`, memory files, git history. If you see a result of this test somewhere, stop and say so. (The plan has a table with results of OLD Bobs and guesses; that is no result of this test.)
**Write only in** `portable/studies/half/blind/`: `blind.py`, `blind_out.txt`, `blind.md` (and a cache file there if you want, name it `cache*.npz`, delete it at the end). Change nothing else, commit nothing, use no network. At most 6 processes. Work alone, start no other agents. Print only ASCII or set PYTHONIOENCODING=utf-8.

## The files
`{arm}_{seed}.npz`, 4 arms x 720 Bobs (seeds 4336-5055) = 2,880 files. Arms: `here, new, today, random`.
- `lives`: one row per life, in the order lived: part, number of the life within its part (from 0), steps, how it ended, apples eaten.
  Parts: 0 school, 1 the exam after school; then for the rounds r = 0, 1, 2, 3: 10r+2 Button World, 10r+3 the exam after that trip, 10r+4 ten lives at home. Ends: 0 survived, 1 starved, 2 wall, 3 bit himself, 4 board full. In Button World a life ends 0 or 1, and the apples column is 0. `random` has only part 1 (22 lives) and part 4 (40 lives: the boards of all four homes together, lives numbered 0 to 39).
- `moves`: every action, one per step, all lives one after the other. Snake: 0 left, 1 straight on, 2 right.
- `need`: hunger before every move.
- `info`: a JSON text, among other things `seed`.
`trial/here_newborn_{seed}.json`, `trial/here_liar_{seed}.json`, seeds 4336-4383: 22 numbers, apples on each of the 22 exam boards.
`half_test_again/`: 24 Bobs who lived a second time, same format.

**What a move would have done is not stored.** You have to play the lives again: `SnakeWorld(size=10, n_apples=2, life=600)`, `ButtonWorld()`. The number given to `reset` for a board is: school `seed*100 + k`; the exam (parts 1 and 10r+3) `200_000_000 + seed*1000 + k`; Button World `100_000_000 + seed*1000 + k`; at home (parts 10r+4, and part 4 of `random`) `300_000_000 + seed*1000 + k`, where k is the number of the life as it stands in `lives`. Playing the moves again must give the same hunger before every move, the same end and the same apples; say so if it does not.

## What to count (the definitions are in the plan, section "Made exact at the lock")
1. The seven rules for HERE: every comparison with value, 95% interval, passed or not. Draw whole Bobs 10,000 times, the same Bobs in all arms; use your own random seed, not the plan's.
2. Who becomes Bob, by the plan.
3. "Told, whatever it says": right after a trip, HERE minus NEW: steps, walls, bites; where he is clearly worse.
4. Newborn and lying hunger: is something given to him, is the test void?
5. The numbers themselves, per arm with intervals: school lives 31-40, the exam after school, each exam after a trip, each home, all homes together (steps, apples, walls, bites), Button World; the share of his own school exam apples kept after the first trip.
6. An own check of the files: all there, rows and moves add up, every Bob at least 15,000 steps in each stay in Button World, the replay true, the 24 who lived twice the same.
7. Say where the plan was not clear to you and what you chose. Say anything that looks odd in the data, and anything a critic could say against the result.
Give values with one decimal more than you would tell people.
