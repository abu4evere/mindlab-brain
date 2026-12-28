# The same recipe, nothing changed, on MNIST (v4, 28 Dec 2026)

**Status: written before the nets 0 to 7 lived. A look, no test.** One practice net (900) was lived before, to see that the program runs. The creator, 28 Dec, 16:23: "yes download MNIST and CIFAR-10 to Azure". Both came from their own pages (ossci-datasets.s3.amazonaws.com/mnist; cs.toronto.edu/~kriz, the binary form). The CIFAR-10 checksum is the one its page gives.

## Why
In the first three looks there were only 1,297 small pictures to learn from, so the same picture came by many times, in one world and in the other. That makes it easy to see that an old memory is contradicted: the very same picture was there with another name. MNIST has 60,000 pictures of 28 x 28, and a life here sees 12,000 to 20,000, so hardly any twice. Pictures whose names are passed round are a known test for nets that must go on learning; the way back home is ours.

## The look (`portable/studies/outside/mnist.py`)
`rivals.py` as it was: the same worlds (turned, many), ways, lengths and **the same numbers** (days of 100, last 40 moments, a quarter, 100 lessons, room for 1,000). Only the first layer of the net is wider (784 - 128 - 10). 8 nets of each kind.
**Seen in the practice net, and left as it is:** in the first 1,000 steps it takes the world for changed about 19 times when nothing changed, and with the small memory also later. The first real change got its sign only 350 steps later, the other four within 10 to 20 steps. The twins (all+) take their lessons at the same steps, so false signs do not favour catch over them.

**The same two lines as in v3** (whole time after the first change; steps 10 to 100 back in a known world; both worlds):
- **"One net and its memories are as good as a whole net for each situation"** only if catch is not clearly worse than swap in any of the four.
- **"It works with a small memory"** only if catch1k is clearly better than all1k in all four.
- And, asked here for the first time as a line of its own: **"It carries over to MNIST"** only if catch is clearly better than all+ in all four.

## Guesses (16:28; practice net, turned: catch 90.7 and 83.0, swap 88.9 and 83.2, catch1k 89.0 and 75.7)
Carries over: 75%. As good as a net for each: 70%. Small memory: 65%.

CIFAR-10 is another step: there two pictures of a cat are not near each other point by point, so asking must use what the net itself sees in a picture. That needs a plan of its own.

## What came out (17:00)
`portable/studies/outside/mnist_out.txt`; 112 nets on Azure; the numbers of the table counted a second time with separate code: the same. Right of 100 pictures never learned from:

| | all+ | **catch** | swap | both | all1k | **catch1k** | swap1k |
|---|---|---|---|---|---|---|---|
| turned, whole time after the first change | 84.9 | **89.7** | 87.3 | 87.9 | 84.3 | 88.3 | 85.0 |
| turned, back in a known world, steps 10 to 100 | 78.1 | **80.6** | 75.9 | 77.4 | 69.9 | 74.8 | 68.1 |
| many, whole time | 80.3 | **88.1** | 86.3 | 86.8 | 80.2 | 86.7 | 84.0 |
| many, back in a known world | 70.8 | **72.3** | 68.0 | 69.6 | 56.3 | 65.4 | 61.1 |

- **"It carries over to MNIST": yes, one of the four only just.** Catch minus all+: turned +4.8 [4.1, 5.5] and +2.5 [1.7, 3.4]; many +7.8 [7.1, 8.4] and **+1.5 [0.05, 2.8]** (2 of 8 nets the other way).
- **"As good as a whole net for each situation": yes;** it is even clearly better in all four. But the rival is hurt by the many false signs (23 for 5 changes): each one makes it put a net away or take a wrong one out. With a better sign it may be stronger.
- **"It works with a small memory": yes,** clear in all four (+3.9, +4.9, +6.4, +9.1).
- **Right after coming back (steps 10 to 30) all+ is better,** 67.6 against 60.6 and 55.2 against 46.6: whoever relives everything is half ready for everything.
- **A fault in the sign, found here:** in many worlds the middle change got its first sign only after 830 steps, that is, hardly at all. The sign asks for more than half of ALL old days to change their verdict; between A and B only the days of A and B do. The days that do not fit are set aside all the same, so the recipe still works, but nobody catches up.
- **Guesses:** carries over 75%, as good as a net for each 70%, small memory 65%: all three came.
