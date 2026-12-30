"""The picture of whole_life.py: python whole_life_picture.py  ->  design/portable_brain/own_eyes_v1.png"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import whole_life as L

INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e7e7e7", "#257de0", "#9c9c9c"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
read = lambda folder, who: [json.loads((L.O.OUT / folder / f"{who}_among_{folder.split('_')[1]}".replace("counted", "alike") / f"{s}.json").read_text()) for s in L.LANDS]
f, (a, b) = plt.subplots(1, 2, figsize=(11.5, 5.4), dpi=160, gridspec_kw=dict(width_ratios=[1.1, 1]))
told = {}
for who, color, name in (("plain", GREY, "the copy that\ndoes not see\nhis hunger"), ("copy", BLUE, "the copy that\nsees his hunger")):
    q = np.sum([r["same"]["0"] for r in read("whole_asked", who)], 0)
    y = told[who] = 100 * q[2:] / q[0]
    a.plot([0, 1, 2], y, color=color, lw=2.5, marker="o", ms=9)
    for i, v in enumerate(y):
        if who == "copy" or i == 0:
            a.text(i, v + (5 if who == "plain" or i == 2 else -9), f"{v:.0f}", ha="center")
a.text(.12, 72, "the copy that does not look at his hunger", color=SOFT); a.text(.55, 26, "the copy that looks at his hunger", color=INK)
a.set_xlim(-.2, 2.2); a.set_ylim(0, 100); a.set_xticks([0, 1, 2]); a.set_xticklabels(["he feels full", "a little hungry", "hungry"]); a.set_yticks([0, 50, 100])
a.set_title("The same fruit, the same moment:\nof 100 times, he takes it", loc="left", fontsize=11, color=SOFT, pad=10)
kids = {k: np.mean([np.mean([100 * x["children"] for x in r["lives"] if x["asked"]]) for r in read(d, k)]) for k, d in (("own", "whole_counted"), ("copy", "whole_asked"), ("plain", "whole_asked"))}
for i, k in enumerate(kids):
    b.bar(i, kids[k], width=.62, color=BLUE if k == "copy" else GREY, zorder=2)
    b.text(i, kids[k] + 5, f"{kids[k]:.0f}", ha="center")
b.set_xticks([0, 1, 2]); b.set_xticklabels(["Bob himself", "looks at\nhis hunger", "does not look\nat his hunger"])
b.set_ylim(0, 300); b.set_yticks([0, 100, 200])
b.set_title("A whole life:\nchildren of 100 newborns", loc="left", fontsize=11, color=SOFT, pad=10)
for q in (a, b):
    q.grid(axis="y", color=GRID, lw=.8); q.set_axisbelow(True); q.tick_params(length=0)
    for s in q.spines.values():
        s.set_visible(False)
f.text(.05, .94, "He learned that a fruit brings nothing when he is full, and it cost him children", fontsize=14, weight="bold")
f.text(.05, .89, "Children and winter food come from fat, and Bob does not feel his fat. Practice only: five lands, 12 newborns of a kind on each.", fontsize=10.5, color=SOFT)
f.subplots_adjust(left=.05, right=.98, top=.75, bottom=.12, wspace=.14)
f.savefig(L.O.A.HERE.parents[2] / "design" / "portable_brain" / "own_eyes_v1.png", facecolor="#ffffff")
print({k: np.round(v, 1) for k, v in told.items()}, {k: round(float(v), 1) for k, v in kids.items()})
