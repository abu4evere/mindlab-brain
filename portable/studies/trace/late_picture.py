"""The picture of late_food_v1.md: how surely he goes to the good fruit, by how late it works. From the raw files."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from late_food import BOBS, file

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
WHO = (("reach9", "The copy whose lesson\nreaches back", "#257de0", (0, 4, 8)), ("copy", "The copy as he was", "#f47230", (0, 4, 8)), ("bob", "Main Bob", "#00b894", (0, 4)))


def score(who, after):
    v = np.array([100 / 12 * np.mean([[g - b for g, b in e[1]] for e in json.loads(file(who, str(after), "own", i).read_text())["exams"] if e[0] in (6_000, 8_000)]) for i in BOBS])
    return v.mean(), 2.069 * v.std(ddof=1) / len(v) ** .5


plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11})
fig, ax = plt.subplots(figsize=(8.4, 4.9), dpi=150)
for who, name, colour, when in WHO:
    m, h = np.array([score(who, a) for a in when]).T
    print(who, np.round(m, 1), np.round(h, 1))
    ax.errorbar(when, m, h, color=colour, lw=2, marker="o", ms=8, mec="white", mew=1.5, elinewidth=1.4, capsize=0, zorder=3)
    ax.annotate(name, (when[-1], m[-1]), xytext=(14, 0), textcoords="offset points", va="center", color=INK, fontsize=11)
ax.axhline(0, color=SOFT, lw=1)
ax.text(8.35, -4.5, "0 = no choice", color=SOFT, fontsize=9.5, va="center")
ax.set(xlim=(-.5, 11.6), ylim=(-14, 100), xticks=(0, 4, 8), yticks=(0, 25, 50, 75, 100))
ax.set_xticklabels(("at once", "4 steps after the bite", "8 steps after"))
ax.yaxis.grid(True, color=GRID, lw=.8)
ax.set_axisbelow(True)
ax.tick_params(length=0, colors=SOFT)
for s in ax.spines.values():
    s.set_visible(False)
fig.suptitle("He finds the good fruit even when it works late", x=.055, y=.975, ha="left", fontsize=15, fontweight="bold", color=INK)
fig.text(.055, .885, "Of 100 tries: bites the good fruit first, minus bites the bad one first", color=SOFT, fontsize=10.5)
fig.text(.055, .025, "24 practice Bobs each, a look and no proof. Bars: 95 of 100. Asked at 6,000 and 8,000 steps of life. Below: when the food works.", color=SOFT, fontsize=9)
fig.subplots_adjust(left=.065, right=.985, top=.85, bottom=.15)
fig.savefig("../../../design/portable_brain/late_food_v1.png", facecolor="white")
