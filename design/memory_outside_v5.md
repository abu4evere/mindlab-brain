# The recipe on photos, CIFAR-10 (v5, 28 Dec 2026)

**Status: written before the nets 0 to 7 lived. A look, no test.** One practice net (900) was lived before, in several ways; what it showed is said below. The creator, 28 Dec, 16:32: "ok go ahead with CIFAR-10 after MNIST".

## What is different from MNIST (`portable/studies/outside/cifar.py`)
1. **Nearness is taken in what a seeing part sees.** Two photos of a cat are not alike dot by dot. A small seeing part (three layers of filters, 256 numbers a photo) goes to school on 25,000 photos **with their true names**, and then stays as it is. The life is lived with the other 25,000. The net that learns the names (256 - 128 - 10) begins with nothing. A gift, said openly: good eyes from the start. A new school for every net.
2. **The bar begins at what is usual.** Here near photos often have different names even within one day (a cat looks like a dog). So every day, when it is over, is asked how often a moment of it disagrees with the one most like it on the same day; the middle of all days is *usual*. A day speaks against now when more than usual + a quarter of the rest disagree. When usual is 0 this is the old rule.
3. **recent+** is in the race again (only the last 200 moments, same extra lessons): it is what is mostly done, and was the hardest to beat in the first look.
4. **quick:** the fault in the sign found on MNIST, mended: the world has changed when more than two of the last five days fitted before and do not fit any more. Its fair twin **allq** takes its lessons at the same steps. The old sign (catch) stays in the race, unchanged.

All else as before: worlds turned and many, lengths, days of 100, last 40, a quarter, 100 lessons, room for 1,000. 8 nets of each kind.

## The lines (whole time after the first change; steps 10 to 100 back in a known world; both worlds)
- **"It holds on photos"** only if catch is clearly better than all+ and than recent+ in all four numbers.
- **"One net and its memories are as good as a whole net for each situation"** only if catch is not clearly worse than swap in any of the four.
- **"It works with a small memory"** only if catch1k is clearly better than all1k in all four.
- **"The quicker sign is better"** only if quick is clearly better than catch back in a known world in many, and not clearly worse in the other three numbers.

## Guesses (17:00; practice net, whole time and back: turned catch 76.8 and 71.5, all+ 73.4 and 68.2, recent+ 75.0 and 58.6, swap 76.8 and 71.3, catch1k 75.6 and 65.8, quick 76.9 and 71.6; many catch 75.7 and 66.4, quick 75.9 and 67.9)
The seeing part of the practice net names 78.6 of 100 unseen photos right, so about 78 is the ceiling. Holds on photos: 65% (weakest: many, back, against all+). As good as a net for each: 75%. Small memory: 65%. Quicker sign better: 55%.

## What came out (18:27)
`portable/studies/outside/cifar_out.txt`; 8 schools (78.2 to 79.0 of 100 unseen photos named right, so about 78 is the ceiling) and 144 lives on Azure; all numbers below counted a second time with separate code: the same. (After the run the table program stumbled over a kind of net that is not in this race; mended, no number touched.)

| Right of 100 photos never learned from | recent+ | all+ | **catch** | swap | all1k | **catch1k** | swap1k | allq | quick |
|---|---|---|---|---|---|---|---|---|---|
| turned, whole time after the first change | 73.8 | 72.2 | **75.5** | 75.2 | 71.5 | 74.3 | 74.6 | 71.9 | 75.5 |
| turned, back in a known world, steps 10 to 100 | 57.1 | 65.9 | **70.1** | 67.3 | 56.8 | 64.1 | 63.1 | 65.6 | 68.7 |
| many, whole time | 73.1 | 69.0 | **74.6** | 74.2 | 69.5 | 73.7 | 73.6 | 68.5 | 74.8 |
| many, back in a known world | 50.3 | 59.4 | **62.8** | 61.2 | 46.8 | 56.8 | 55.3 | 60.9 | 65.8 |

- **"It holds on photos": yes.** Catch is clearly better than all+ in all four (+3.3, +4.2, +5.6, +3.4) and than recent+ in all four (+1.7, +13.0, +1.5, +12.4). Over the whole time it is little against recent+: most of the time nothing changes, and then the last 200 moments are enough.
- **"One net and its memories are as good as a whole net for each situation": yes,** a little better in all four (+0.3, +2.8, +0.4, +1.6; two of them only just). It keeps one net, the rival 6 to 8.
- **"It works with a small memory": yes** (+2.8, +7.3, +4.3, +10.0 against all1k).
- **"The quicker sign is better": no, by the line.** In many it is (back +3.1 [1.2, 5.1]), but in turned it is clearly worse there (-1.4 [-2.1, -0.7]). It gives more false signs (15 for 5 changes, 23 for 9).
- **Right after coming back (steps 10 to 30) in many** all+ is still ahead of catch (45.8 against 41.1); in turned not any more (54.6 against 56.5).
- **Guesses:** holds on photos 65%, as good as a net for each 75%, small memory 65%: came. Quicker sign 55%: did not.
- **The weak place:** the eyes were schooled with the true names. How much of this hangs on good eyes is not known.
