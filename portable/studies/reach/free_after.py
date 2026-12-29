"""Asked after the result of the free time was seen (29 Dec 2026, 06:4x), so it decides nothing: does he sink into the loops over time, are they a few stuck Bobs or all, and what do the loops look like?
  python free_after.py 800 816"""
import sys

import numpy as np
from free import OUT, loops

lands, T, S = range(int(sys.argv[1]), int(sys.argv[2])), {}, {}
for arm in ("freed", "silent", "dice"):
    rows, kinds = [], []
    for s in lands:
        z = np.load(OUT / arm / f"{s}.npz")
        for n in z.files:
            if n[0] == "a" and len(z[n]) == 3_000:
                x = z[n]
                L = loops(x)
                rows.append([[100 * L[a:a + 1_000].mean(), 100 * np.nanmean(x[a:a + 1_000, 10]) if arm == "freed" else 0, 100 * (x[a:a + 1_000, 5] == 1).mean(), np.nanmean(x[a:a + 1_000, 9]) if arm != "dice" else 0, 100 * (x[a:a + 1_000, 3] == 3).mean()] for a in (0, 1_000, 2_000)])
                q, late = x[2_000:, 0] * 1_000 + x[2_000:, 1] * 10 + x[2_000:, 2], L[2_000:]
                cells = [len(np.unique(q[i - 11:i + 1] // 10)) for i in range(11, 1_000) if late[i]]
                kinds.append([np.mean(np.array(cells) <= k) if cells else np.nan for k in (1, 2, 4)])
    T[arm], S[arm] = np.array(rows), np.array(kinds)
for arm, r in T.items():
    print(f"{arm}: {len(r)} Bobs; first, second, last 1,000 steps after the turn")
    for i, n in enumerate(("in a small loop, of 100 steps", "curiosity decides, of 100", "eats good, of 100", "how wrong his guess about the next moment is", "the fourth move (pouch), of 100")):
        print(f"  {n:46s}" + "".join(f"{v:9.3f}" for v in r[:, :, i].mean(0)))
    v = r[:, 2, 0]
    print("  Bobs by their share of small loops at the end, tenths of the Bobs:", np.percentile(v, range(10, 100, 10)).round().astype(int).tolist(), f"; of steps in a loop, the last 12 steps on one cell {100 * np.nanmean(S[arm][:, 0]):.0f}, on two or fewer {100 * np.nanmean(S[arm][:, 1]):.0f}, on four or fewer {100 * np.nanmean(S[arm][:, 2]):.0f} of 100")
