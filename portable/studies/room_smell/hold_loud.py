"""Beside look 27 (after it was read, no plan): how loud is the sound still in his head? His head with and without the ear, the same moves (the files of hold_look.py)."""
from pathlib import Path
import numpy as np
O = str(Path(__file__).resolve().parents[2] / "output" / "hold") + "/"
for arm, B in (("1_in_5", [0, 1, 2, 3, 4]), ("1_in_20", [0, 1, 2, 3, 4, 6, 9, 14])):
    T = np.zeros((48, len(B), 2))
    for i, s in enumerate(range(4000, 4048)):
        f = np.load(f"{O}{arm}_{s}.npz"); r, h = f["rows"], f["heads"].astype(float)
        d = h[0] - h[1]                       # the same moves with and without the ear: what the tone alone does to his head
        v = h[0].var(0).sum()                 # how much his head moves about in all
        for j, q in enumerate(B):
            a = r[:, 2] == q
            T[i, j, 0] = 100 * np.mean((d[a] ** 2).sum(1)) / v
            m = [d[a & (r[:, 0] == k)].mean(0) for k in (0, 1)]
            T[i, j, 1] = 100 * (((m[0] - m[1]) / 2) ** 2).sum() / v
    print(arm, "steps since tone", B)
    print("   what the tone changes in his head, % of all its movement      ", T[..., 0].mean(0).round(1))
    print("   the part that says WHICH tone it was (same way every time), % ", T[..., 1].mean(0).round(2))
