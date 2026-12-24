"""With both switches off he is today's Bob: every move of house A and house B as in step 1 (seed 4000)."""
import numpy as np
import home as H
L = H.Life(4000); L.live(0, 0, 15_000); L.live(1, 1, 15_000)
with np.load(H.R.OUT / "today_bob_4000.npz") as f:
    m, l = f["moves"], f["lives"]
e = np.repeat(l[:, 0], l[:, 5]); mine = m[np.isin(e, (0, 3))]
print(len(mine), "moves of step 1,", len(L.moves), "now, different:", int((mine != np.array(L.moves)).sum()) if len(mine) == len(L.moves) else "length")
