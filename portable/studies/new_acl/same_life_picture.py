"""The picture of same_life.py: python same_life_picture.py 900 948  ->  design/portable_brain/same_life_v1.png"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
lands = range(int(sys.argv[1]), int(sys.argv[2]))
INK, SOFT, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
KINDS = {"law": ("#257de0", "Bob himself"), "looks_on": ("#00b894", "Bob with the added\npart helping him"), "by_itself": ("#f47230", "a simple learner\nwatching the same life"), "mixed": ("#9c9c9c", "the same, with the\nmeals mixed up")}
ages = np.arange(0, 2017, 48)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
f, ax = plt.subplots(figsize=(9, 5.4), dpi=160)
end = {}
for k, (c, name) in KINDS.items():
    per = np.full((len(lands), len(ages)), np.nan)
    for i, s in enumerate(lands):
        e = np.load(ROOT / "output" / ("bob_nose" if k == "law" else "bob_same_life") / k / f"{s}.npz")["exams"]
        for j, a in enumerate(ages):
            r = e[e[:, 1] == a]
            if len(r):
                per[i, j] = (r[:, 2] - r[:, 3]).mean() / 16 * 100
    y = np.nanmean(per, 0)
    ax.plot(ages, y, color=c, lw=2, zorder=3 if k != "mixed" else 2)
    end[k] = y[-5:].mean()
    ax.text(2040, end[k], name, va="center", color=SOFT if k == "mixed" else INK)
ax.set_xlim(0, 2016); ax.set_ylim(-7, 93)
ax.set_xticks(range(0, 2001, 500)); ax.set_xticklabels([f"{x:,}" for x in range(0, 2001, 500)])
ax.set_yticks(range(0, 81, 20))
ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
ax.axhline(0, color=BASE, lw=1, zorder=1)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
ax.set_xlabel("his age, in steps")
f.text(.06, .945, "One life, the same meals: more can be learned from it than Bob learns", fontsize=14, weight="bold")
f.text(.06, .895, "Of 100 tries: how many more times the good fruit is reached first than the bad one. 48 lands, 12 born in each.", fontsize=10.5, color=SOFT)
f.subplots_adjust(left=.06, right=.76, top=.85, bottom=.11)
f.savefig(ROOT.parent / "design" / "portable_brain" / "same_life_v1.png", facecolor="#ffffff")
print({k: round(v, 1) for k, v in end.items()})
