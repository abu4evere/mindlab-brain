"""The picture of nose.py: python nose_picture.py 900 948  ->  design/portable_brain/nose_v1.png"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
lands = range(int(sys.argv[1]), int(sys.argv[2]))
INK, SOFT, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
KINDS = {"law": ("#257de0", "feels every meal"), "late": ("#f47230", "eats, but feels it\nonly from step 480"), "liar": ("#9c9c9c", "feels another's hunger"), "newborn": ("#c2c2c2", "never learns")}
ages = np.arange(0, 2017, 48)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
f, ax = plt.subplots(figsize=(9, 5.2), dpi=160)
end = {}
for k, (c, name) in KINDS.items():
    per = np.full((len(lands), len(ages)), np.nan)
    for i, s in enumerate(lands):
        e = np.load(ROOT / "output" / "bob_nose" / k / f"{s}.npz")["exams"]
        for j, a in enumerate(ages):
            r = e[e[:, 1] == a]
            if len(r):
                per[i, j] = (r[:, 2] - r[:, 3]).mean() / 16 * 100
    y = np.nanmean(per, 0)
    ax.plot(ages, y, color=c, lw=2, zorder=3 if k in ("law", "late") else 2)
    end[k] = y[-5:].mean()
ax.axvline(480, color=BASE, lw=1, zorder=1)
ax.text(490, 41.5, "step 480", color=SOFT, fontsize=9.5, va="top")
ax.text(2040, end["law"] + .8, KINDS["law"][1], va="center")
ax.text(2040, end["late"] - 2.6, KINDS["late"][1], va="center")
ax.text(2040, max(end["liar"], end["newborn"]) + 1.6, KINDS["liar"][1], va="center", color=SOFT)
ax.text(2040, min(end["liar"], end["newborn"]) - 1.8, KINDS["newborn"][1], va="center", color=SOFT)
ax.set_xlim(0, 2016); ax.set_ylim(-5, 43)
ax.set_xticks(range(0, 2001, 500)); ax.set_xticklabels([f"{x:,}" for x in range(0, 2001, 500)])
ax.set_yticks(range(0, 41, 10))
ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
ax.axhline(0, color=BASE, lw=1, zorder=1)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
ax.set_xlabel("his age, in steps")
f.text(.06, .945, "Born knowing nothing, he learns from his meals which smell to follow", fontsize=14, weight="bold")
f.text(.06, .895, "Of 100 tries: how many more times he reaches the good fruit first than the bad one. 48 lands, 12 born in each.", fontsize=10.5, color=SOFT)
f.subplots_adjust(left=.06, right=.76, top=.85, bottom=.11)
f.savefig(ROOT.parent / "design" / "portable_brain" / "nose_v1.png", facecolor="#ffffff")
print({k: round(v, 1) for k, v in end.items()})
