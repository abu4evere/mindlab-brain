# Keep every day, ask whole days, catch up (v2, 28 Dec 2026)

**Status: written before the nets 0 to 15 lived. A look, no test. One practice net (900) was lived before, to see that the program runs; what it showed is said below. Nothing about Bob or the paper's plan is changed.** The creator, 28 Dec, 15:54: "ok use azure for this memory work".

## Why
The first look (`memory_outside_v1.md`) said three things: keeping an old memory beats deleting it when the old world returns; choosing among memories alone cannot win much more; the big loss is in the first 100 steps after every change, for everybody. So:
1. **Ask whole days, not single moments.** Whether one old moment is wrong can be seen only when something like it happens again. But moments of one day belong together: if a quarter of what a day says about the present is contradicted, the whole day does not fit now, also what nobody has asked about yet.
2. **Catch up.** When most old days change their verdict, the world has changed. Then stop for 100 extra lessons from the days that fit now. The old skill need not stay in the net: it is kept in the memories and is brought back from there in a moment.

## What others have (search summaries only, 28 Dec)
**Known, part by part.** *RCD* (Gonçalves & Barros 2013, 10.1016/j.patrec.2013.02.005): for every situation a sorter and a sample of its data; a test with near neighbours says which old sample is like the present, and its sorter is taken back. A survey of such learners: Suárez-Cetrulo et al. 2022. *Continuous Evolution Pool* (2506.14790), *MBCD* (Alegre et al. 2021), *OWL*: one part for each situation. Learning again from stored examples right before use: Sprechmann et al. 2018 (1802.10542), de Masson d'Autume et al. 2019 (1906.01076). *Relearning is quicker than learning* (savings) in language nets: 2610.22381. What we did not find in four searches: one single net that brings an old skill back out of its kept memories, chosen day by day by whether the present contradicts them. A small step if it holds, and no proof that nobody did it.

## The look (`portable/studies/outside/days.py`)
Net, pictures and counting as in the first look, but the changes come after 800 to 1,200 steps, and there is a third world: **noisy**, like turned, and one of ten answers is wrong by chance (real life; it could fool the asking). Ways: recent, all, ask (as before), **days**, **catch**, and the fair twins **recent+, all+, ask+**, which take the same 100 extra lessons at the same steps as the catch net of the same number, each from its own memories. told+ is a mark. 16 nets of each kind on Azure.
Settings from the first writing, one changed after the practice net (a verdict needs five old days, not two: with noise he caught up 16 times too often in his first 1,000 steps): days of 100 moments, last 40 moments asked, a quarter, every 10 steps, more than half, 100 lessons.

**First of all: catch against recent+, all+ and ask+, over the whole time after the first change, and in the first 100 steps home again.**
- **"A useful recipe"** only if in *turned* and in *noisy* catch is clearly better than all three in both, and in *looks* not more than 1 point worse than all+ in either.
- Said beside it in any case: in *looks* the last 200 were the best over the whole time in the first look, and catch cannot change that.
- Else it is said as it is.

## Guesses (16:03; the practice net was seen: turned, whole time, catch 95.4, all+ 89.5, told+ 94.1)
Turned, whole time, catch minus: all+ about +5, recent+ +3, ask+ +2. Home again, first 100 steps: catch about 88, all+ 85, ask+ 82, recent+ 68. Noisy: about 1 to 2 less of everything. "A useful recipe": 60%; the weakest place is home again against all+ (70%). Catch better than told+: 60% (he notices faster than the 20 steps I gave told+).

## What came out (16:12)
`portable/studies/outside/days_out.txt`; 432 nets on Azure; the main numbers counted a second time with separate code: the same. Right of 100 pictures never learned from:

| | recent+ | all+ | ask+ | days | **catch** | told+ |
|---|---|---|---|---|---|---|
| turned, whole time after the first change | 91.9 | 88.3 | 91.4 | 92.7 | **94.0** | 93.4 |
| turned, home again, first 100 steps | 70.0 | 82.6 | 75.1 | 75.1 | **87.2** | 85.8 |
| noisy, whole time | 90.8 | 88.7 | 90.8 | 91.8 | **93.5** | 92.6 |
| noisy, home again, first 100 steps | 65.7 | 81.1 | 71.4 | 69.6 | **85.0** | 84.5 |
| looks, whole time | **88.5** | 86.7 | 86.7 | 86.7 | 86.7 | 87.4 |
| looks, home again, first 100 steps | 86.4 | 95.7 | 95.7 | 95.7 | 95.7 | 96.0 |

- **"A useful recipe": yes, by the line written before.** In turned and in noisy, catch is clearly better than all three twins in both numbers (smallest: +3.9 [1.4, 5.9], noisy, home again, against all+). In looks it is the same as all+.
- **It is the right memories, not only more lessons:** the twins took as many lessons at the same steps.
- **He notices by himself** in the middle 15 steps (30 pictures) after a change, 10 with noise; with noise he also caught up when nothing had changed (11.6 times a life, 5 changes).
- **In looks it does nothing at all** (0 catch-ups), and the last 200 stay 1.8 [1.5, 2.2] better over the whole time, and 9.3 worse in the first 100 steps home again.
- **At the door of home nobody is good** (48 of 100 where rules turned): the skill is not kept in the net, it is brought back.
- **Guesses:** all+ +5 (came +5.7), recent+ +3 (+2.0), ask+ +2 (+2.5); home again 88 / 85 / 82 / 68 (came 87 / 83 / 75 / 70); useful recipe 60%: came; better than told+ 60%: came.

**What is still missing before anybody should believe it:** the strongest rival (a whole net kept for each situation), a memory that is not endless, more than two situations, a harder and more usual set of pictures, and later something that is not pictures.
