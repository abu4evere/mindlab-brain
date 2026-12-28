# Against the strongest rival, with more worlds and a small memory (v3, 28 Dec 2026)

**Status: written before the nets 0 to 15 lived. A look, no test.** One practice net (900) was lived before. The second look (`memory_outside_v2.md`) passed its own line, but its rivals were weak. Here three things that could break it:
1. **The strongest rival, swap:** a whole net kept for each situation (the known road: RCD, OWL, MBCD, Continuous Evolution Pool, and our own look 22 in Bob). It gets the same sign for "the world has changed" as catch, puts the net of 50 to 100 steps ago away unspoiled, and takes out the one that gets most of the last 40 moments right. **both** = swap and the 100 extra lessons.
2. **Many worlds:** home, A, B, home, C, A, B, C, home, A. In A, B and C five digits have each other's names, every time other five.
3. **A small memory:** room for 1,000 old moments instead of all (12,000 to 20,000). When it is full, dice say what goes. Days that become thin are joined with their neighbours when they say the same (added after the practice net: without it, thin days could not be asked any more).

Program: `portable/studies/outside/rivals.py`. With endless memory in the old world, its catch net 0 lives the life of `days.py` letter for letter (checked; a first version did not, because it looked at all of several equally near pictures instead of the first).

**First of all, over the whole time after the first change, and in the steps 10 to 100 after coming back to a known world, in both worlds:**
- **"One net and its memories are as good as a whole net for each situation"** only if catch is not clearly worse than swap in any of the four numbers.
- **"It works with a small memory"** only if catch1k is clearly better than all1k in all four.
- **What costs what** is said beside it: here a net is 9,610 numbers, 1,000 pictures are 64,000. For nets of today's size it is the other way round, but that is not tested here.

## Guesses (16:13; seen before, practice net, back in a known world: turned catch 89, swap 86, catch1k 83, swap1k 90; many 77, 72, 71, 76)
As good as a net for each: 70% (endless memory). With the small memory swap1k better than catch1k when back: 75%. "It works with a small memory": 65%, weakest in many, back in a known world. both better than catch when back: 75%.

## What came out (16:22)
`portable/studies/outside/rivals_out.txt`; 224 nets on Azure; the numbers of the table counted a second time with separate code: the same. Right of 100 pictures never learned from:

| | all+ | **catch** | swap | both | all1k | **catch1k** | swap1k |
|---|---|---|---|---|---|---|---|
| turned, whole time after the first change | 88.3 | **94.0** | 93.5 | 93.8 | 88.6 | 93.2 | 93.0 |
| turned, back in a known world, steps 10 to 100 | 80.1 | 87.0 | 87.3 | 87.2 | 68.1 | 82.4 | 84.6 |
| many, whole time | 84.2 | **92.4** | 91.1 | 91.7 | 85.7 | 91.5 | 90.9 |
| many, back in a known world | 72.8 | **77.0** | 70.9 | 73.2 | 55.3 | 70.6 | 71.4 |

- **"One net and its memories are as good as a whole net for each situation": yes, by the line written before.** Catch minus swap: turned +0.4 [0.1, 0.8] and -0.4 [-1.8, 1.5]; many +1.2 [1.0, 1.5] and +6.1 [4.4, 8.2]. In many worlds the rival suffers when a change goes unnoticed (about 2 of 9 on average, by the count of signs): then a kept net is spoiled.
- **"It works with a small memory": yes.** Catch1k minus all1k: +4.6, +14.3, +5.8, +15.3, all clear. The small memory costs catch 0.8 to 0.9 over the whole time and 4.6 to 6.4 when back.
- **The rival is built by me** and hangs on the same sign for "the world has changed". A rival made by its own authors may be better.
- **Guesses:** as good as a net for each 70%: came. swap1k better than catch1k when back 75%: **wrong**, not clear in either world (-2.2 [-5.0, 0.9], -0.7 [-3.8, 1.8]). Small memory 65%: came. both better than catch when back 75%: **wrong**, in many it is worse (-3.8).
- **The weak place:** changes it does not notice (many: 6.9 signs for 9 changes; with the small memory 9.7).

## Next, on Azure: how much hangs on the numbers I chose? (`settings.py`, written before it ran)
One number changed at a time (length of a day, moments asked, the share that speaks against a day, lessons), eight new nets (100 to 107), both worlds, beside swap and all+ as they were. It chooses nothing; it says how fragile the recipe is.
*Guess:* over the whole time every setting stays above all+ in both worlds: 85%. Above swap too: 45%.

## What the settings check said (16:35)
`settings_out.txt`; nets 100 to 107, 152 lives; counted a second time with separate code: the same. (Started again once: the first start used too many cores at once; nothing of it was read.)

| Whole time after the first change | catch, over all nine settings | as chosen | swap | all+ |
|---|---|---|---|---|
| turned | 93.3 to 94.1 | 93.8 | 93.6 | 88.1 |
| many | 92.0 to 92.9 | 92.5 | 91.2 | 84.9 |

- **It does not hang on my numbers:** every setting stays 5 points and more above all+ in both worlds (guess 85%: right). Above swap: in many always, in turned not always (93.3 with 25 lessons; guess 45%: did not come).
- Back in a known world the numbers matter more: 82.5 to 90.3 in turned, 72.3 to 82.8 in many (all+ 79.5 and 73.6). Best with the last 20 moments asked, because the sign comes sooner; the price is more false signs (13 for 9 changes). Worst with the last 80, in many even below all+. **How quickly he notices is what counts.** My number stays as it was; it is not changed after looking.
