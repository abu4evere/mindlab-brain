"""How much does it matter WHEN he calls? A walker of ours at the closed fruit pushes, and calls once, in his k-th step. Of 100 scenes with a closed fruit he eats, for scenes of 8 to 12 steps. (voice_v1.md, looked at after the first result)   python when.py [scenes]"""
import sys

import scene2 as S
import numpy as np

n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
print("called in step   " + "".join(f"{k:5d}" for k in range(1, 9)) + "   never")
won = {k: [] for k in (*range(1, 9), 99)}
for k in won:
    land = S.Scene(7, "call", "now")
    b = land.bodies[0]
    b.reset(0)
    while len(won[k]) < n:
        at, start, ate = len(land.scenes), land.t, 0
        closed = land.what
        while len(land.scenes) == at:
            b.hunger = .3
            left = land.ripe()
            goal = tuple(left[0]) if len(left) else land.hard
            a = 3 if land.t - start == k - 1 else 1 if goal == S.NONE else int(np.argmin([S.walk_(goal, (b.at[0] + S.STEPS[(b.heading + q - 1) % 4][0], b.at[1] + S.STEPS[(b.heading + q - 1) % 4][1])) for q in range(3)]))
            b.step(a)
            ate = ate or (b.ate == 1) * (land.t - start)
        if closed:
            won[k].append(ate or 999)
for long in range(8, 13):
    print(f"scene of {long:2d} steps " + "".join(f"{100 * np.mean(np.array(won[k]) <= long):5.0f}" for k in won))
