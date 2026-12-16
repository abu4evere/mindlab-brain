"""V2-28 post-hoc read (the creator's request, after the findings): how much the 'hurt' channel (map channel 6) moves
each trained brain's wanting (reward map, all 9 taps of W0 + 0.5 x Ws: a half-hungry Bob) and its 'can I enter here?'
filter (Wp), against the food channel's pull; V2-27's HURT brains for comparison. python read_hurt.py"""
import numpy as np
from pathlib import Path
H = Path(__file__).parent.parent


def read(path):
    with np.load(path) as z:
        w = {k: z[k] for k in ("W0", "Ws", "Wp")}
    return (float(w["W0"][0, 5].sum() + 0.5 * w["Ws"][0, 5].sum()), float(w["Wp"][0, 5].sum()),
            float(w["W0"][0, 2].sum() + 0.5 * w["Ws"][0, 2].sum()))


for arm, pat in [("V2-27 HURT", "V227/output/adult/HURT_{s}.npz")] + \
        [(a, f"V228/output/adult/{a}_{{s}}.npz") for a in ("NOW-S", "MEM-S", "SHUF-S", "NOW-L", "MEM-L", "SHUF-L")]:
    v = np.array([read(H / pat.format(s=s)) for s in range(1, 17)])
    print(f"{arm:10s} hurt pull on wanting {v[:, 0].mean():+.3f} ({int((v[:, 0] < 0).sum())}/16 below 0) | "
          f"hurt on 'can I enter' {v[:, 1].mean():+.3f} | food pull {v[:, 2].mean():+.3f}")
