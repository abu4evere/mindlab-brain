"""One family of the long look (long_look_v1.md), from the first parent to the newest child, one brain after the other; and beside it one family of each of the other lands. Nothing new is lived or counted: only drawn from the kept lands, price 0.
The land is the one in the middle by size at the end (205); of its living Bobs the one with the longest line; of the others the same.
  python family_picture.py out.png | out.json (the same lines as numbers, for the moving one on the website)"""
import json
import sys

import long as L
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

LAND, EVERY, BLUE, GREY, INK, SOFT = 205, 10, "#257de0", "#c9c9c9", "#191919", "#666666"


def line(s):
    """The longest line of ancestors of somebody alive at the end: builds, first parent first."""
    r = json.loads(L.file("0", s).read_text())
    if not r["alive"]:
        return None
    by, best = {x["name"]: x for x in r["lives"]}, []
    for x in r["lives"]:
        if x["born"] + x["lived"] >= r["end"]:
            q = [x]
            while q[-1]["parent"] >= 0:
                q.append(by[q[-1]["parent"]])
            best = max(best, q[::-1], key=len)
    return np.array([[*x["build"], x["nothing"]] for x in best], float)


F = {s: q for s in range(200, 216) if (q := line(s)) is not None}
me, big = F[LAND], {s: L.sizes(q) for s, q in F.items()}
if sys.argv[1].endswith(".json"):                                           # cells, moments and size of every brain of this family; of the others the size
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(cells=[int(q) for q in me[:, 0]], moments=[int(q) for q in me[:, 1]], size=[round(float(q), 3) for q in big[LAND]],
                       others=[[round(float(q), 2) for q in y] for s, y in big.items() if s != LAND]), f, separators=(",", ":"))
    sys.exit()
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 13, "text.color": INK})
fig = plt.figure(figsize=(14, 9.4), dpi=110, facecolor="white")
fig.text(.05, .945, "One family's brain, from the first parent to the newest child", fontsize=23, weight="semibold")
fig.text(.05, .908, f"One real line of parents and children; every {EVERY}th generation is drawn. A child gets only how the brain is built, never what the parent knew.", color=SOFT)
top = [g for g in range(0, len(me), EVERY)]
for i, g in enumerate(top):
    cells, room = int(me[g, 0]), me[g, 1]
    a = fig.add_axes([.05 + i * .9 / len(top), .62, .9 / len(top), .25])
    k = np.arange(cells)
    r, t = np.sqrt(k + .5), k * np.pi * (3 - 5 ** .5)                       # as many dots as cells, side by side
    a.scatter(r * np.cos(t), r * np.sin(t), s=26, color=BLUE, linewidths=0)
    a.set(xlim=(-10.6, 10.6), ylim=(-10.6, 10.6), aspect="equal")
    a.axis("off")
    x = .05 + (i + .5) * .9 / len(top)
    fig.text(x, .612, "first parent" if g == 0 else f"generation {g}", ha="center", color=INK, fontsize=12.5)
    fig.text(x, .584, f"{cells} cells", ha="center", color=INK, fontsize=12.5, weight="semibold")
    fig.text(x, .557, f"keeps {room:,.0f}\nmoments", ha="center", va="top", color=SOFT, fontsize=11.5, linespacing=1.2)
a = fig.add_axes([.05, .105, .74, .325])
fig.text(.05, .455, "Size of the brain (cells and memory together, first parent = 1). Grey: a family from each of the other 13 lands", fontsize=14, weight="semibold")
for s, y in big.items():
    if s != LAND:
        a.plot(y, color=GREY, lw=1.4, zorder=1)
a.plot(big[LAND], color=BLUE, lw=2.6, zorder=3)
a.axhline(1, color=INK, lw=1, zorder=2)
a.set(xlim=(0, max(map(len, big.values())) - 1), yscale="log")
a.set_yticks([.5, 1, 2, 4, 8], ["half", "1", "2 times", "4 times", "8 times"])
a.minorticks_off()
a.grid(axis="y", color="#ececec", lw=1)
a.set_axisbelow(True)
a.tick_params(length=0, colors=SOFT, labelsize=12)
a.set_xlabel("generation", color=SOFT)
for q in a.spines.values():
    q.set_visible(False)
a.annotate("this family", (28, big[LAND][28]), xytext=(0, 15), textcoords="offset points", color=BLUE, weight="semibold", va="center", ha="center", annotation_clip=False)
fig.text(.815, .425, "What it shows", weight="semibold", fontsize=14)
fig.text(.815, .41, "Nobody told the brains\nto grow. In this land a\nbigger brain cost nothing,\nand in all 14 lands that\nlived on they ended bigger\nthan the first parent's: more\nthan luck alone makes them.\n\nBut the big ones were not\nshown to live longer than\nthe first parent. Bigger is\nnot yet better.", va="top", color=INK, fontsize=12.5, linespacing=1.4)
fig.savefig(sys.argv[1], facecolor="white")
print({s: (len(y) - 1, round(float(y[-1]), 2)) for s, y in big.items()}, [int(me[g, 0]) for g in top])
