"""The picture of mend_v1.md, from the raw files."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve()
R = [r for r in (json.loads(p.read_text())["exam"] for p in sorted((HERE.parents[2] / "output" / "mend").glob("*.json"))) if r]
x = {k: np.array([np.mean(r[k]) for r in R]) for k in R[0]}
INK, SOFT, BLUE, GREY = "#191919", "#666666", "#257de0", "#c9c9c9"
rows = [("The spoiled lesson, before", x["bad"], GREY), ("+ 2,500 steps lived by\na better lesson", x["bad + lived by the good"], GREY), ("+ 2,500 steps lived by\nthe spoiled lesson itself", x["bad + lived by the bad"], BLUE)]
plt.rcParams["font.family"] = "Arial"
f, ax = plt.subplots(figsize=(8, 3.9), dpi=170)
f.subplots_adjust(left=.27, right=.95, top=.74, bottom=.17)
for i, (name, v, c) in enumerate(rows):
    h = 2 * v.std(ddof=1) / len(v) ** .5
    ax.barh(-i, v.mean(), .56, color=c)
    ax.plot([v.mean() - h, v.mean() + h], [-i, -i], color=INK, lw=1.2)
    ax.text(.2, -i, f"{v.mean():.1f}", va="center", ha="left", fontsize=14, color="white" if c == BLUE else INK, fontweight="bold")
g = x["good"].mean()
ax.axvline(g, color=SOFT, lw=1, ls=(0, (4, 3)))
ax.text(g, .47, f"his good lesson: {g:.1f}", ha="center", va="bottom", fontsize=9.5, color=SOFT)
ax.set_yticks([0, -1, -2], [r[0] for r in rows], fontsize=10.5, color=INK)
ax.set_xlim(0, 13.5)
ax.set_ylim(-2.45, .45)
ax.set_xlabel("apples in one life of Snake", fontsize=10, color=SOFT)
ax.tick_params(axis="x", colors=SOFT, labelsize=9, length=0)
ax.tick_params(axis="y", length=0)
for s in ax.spines.values():
    s.set_visible(False)
f.text(.03, .93, "Living by a spoiled lesson mended most of it", fontsize=15, fontweight="bold", color=INK)
f.text(.03, .865, "The better lesson lived the richer life, but its experience helped much less.", fontsize=10.5, color=SOFT)
f.text(.03, .025, f"{len(R)} practice Bobs. Thin lines: 95% interval. I spoiled the lesson on purpose. Not a counted test.", fontsize=8.5, color=SOFT)
f.savefig(HERE.parents[3] / "design" / "portable_brain" / "mend_v1.png", facecolor="white")
