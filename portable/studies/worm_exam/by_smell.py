"""Look 38 once more, thought of only after its result was seen: does it matter how far smells carry at home?   python by_smell.py"""
import numpy as np

import look38 as M

e = lambda a, n: np.array([M.json.loads(M.file(a, s).read_text())["exams"][n] for s in M.SEEDS], float)[..., 0]
bal = lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1))
B, T = bal(e("worm", "before")), bal(e("stayed", "after"))
home = [M.by_dice(s)[0][0] for s in M.SEEDS]
for i, name, groups in ((3, "smells carry", ("short", "normal", "far")), (0, "room", (6, 7, 8, 9))):
    for g in groups:
        k = np.array([h[i] == g for h in home])
        print(f"{name} {str(g):7s} {k.sum():2d} Bobs   after 6,000 steps {M.L.interval(B[k]):22s} his twin, who lived there longer {M.L.interval(T[k])}")
