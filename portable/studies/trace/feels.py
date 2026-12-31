"""Counted afterwards from lives already lived (which_reach_v1.md, last part): two Bobs of the same number in the same room, one lives by the old lesson, one by the longer one. Who is less hungry?"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[2] / "output"
read = lambda d: {int(p.stem): json.loads(p.read_text())["life"] for p in d.glob("*.json")}
for name, base in (("24 Bobs", HERE / "late"), ("48 others", HERE / "cut_all" / "late")):
    for after in ("0", "4", "dice", "8"):
        for who in ("cut9", "reach9"):
            if not (base / who / f"own_{after}").exists():
                continue
            a, b = read(base / "copy" / f"own_{after}"), read(base / who / f"own_{after}")
            n = sorted(set(a) & set(b))
            x, y = (100 * np.array([np.mean([t[3] for t in r[i][2:]]) for i in n]) for r in (a, b))
            d = x - y
            h = 2.03 * d.std(ddof=1) / len(d) ** .5
            print(f"{name}, food {after:4s}: mean hunger from step 2,000 to 8,000, of 100: old {x.mean():4.1f}, {who} {y.mean():4.1f}, less by {d.mean():+5.1f} [{d.mean() - h:+.1f}, {d.mean() + h:+.1f}]; less hungry with {who} in {100 * np.mean(d > 0):.0f} of 100")
