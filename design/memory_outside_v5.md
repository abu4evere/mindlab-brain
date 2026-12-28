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
