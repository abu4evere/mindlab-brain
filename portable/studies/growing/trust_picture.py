"""The picture of trust.py: python trust_picture.py  ->  design/portable_brain/fifth_number_v1.png"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import trust as T

INK, SOFT, GRID, BASE, BLUE, GREY, PALE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0", "#9c9c9c", "#a9cbf3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
f, (a, b) = plt.subplots(1, 2, figsize=(11.5, 5.6), dpi=160, gridspec_kw=dict(width_ratios=[1.35, 1]))
x = np.r_[0, np.arange(16) * 10 + 5]                                        # sixteen parts of 10,000 steps, each drawn at its middle
for arm, thin, thick in (("sham", "#dddddd", GREY), ("trust", PALE, BLUE)):
    L = []
    for s in range(1100, 1116):
        r = json.loads(T.file(arm, s).read_text())
        if r["alive"]:
            v = np.array([q["trust"] for q in r["lives"]])
            L.append([0.0] + [v @ T.weight(r, p, 16) / max(1, T.weight(r, p, 16).sum()) for p in range(16)])
            a.plot(x, L[-1], color=thin, lw=1, zorder=1)
    m = np.mean(L, 0)
    a.plot(x, m, color=thick, lw=3, zorder=3)
    a.text(158, m[-1], "how much they\ntrust the new part" if arm == "trust" else "the same, with\nnothing in it", va="center", color=INK if arm == "trust" else SOFT)
a.set_xlim(0, 160); a.set_xticks([0, 50, 100, 150]); a.set_xticklabels(["0", "50,000", "100,000", "150,000"]); a.set_xlabel("steps of the land (about 40 generations)")
a.axhline(0, color=BASE, lw=1, zorder=0)
a.set_title("Every thin line is one land", loc="left", fontsize=11, color=SOFT, pad=10)
R = {h: np.mean([np.mean([100 * q["children"] for q in json.loads(T.file(T.name(*h), s).read_text())["lives"] if q["asked"]]) for s in range(1150, 1198)]) for h in (("ordinary", "ordinary"), ("late", "ordinary"), ("ordinary", "late"), ("late", "late"))}
for i, (h, v) in enumerate(R.items()):
    at = i + (i > 1) * .7
    b.bar(at, v, width=.8, color=BLUE if h[0] == "late" else GREY, zorder=2)
    b.text(at, v + 3, f"{v:.1f}" if v < 10 else f"{v:.0f}", ha="center")
b.set_xticks([0, 1, 2.7, 3.7]); b.set_xticklabels(["the first\nkind", "the late\nkind"] * 2)
b.text(.5, -.2, "among the first kind", ha="center", transform=b.get_xaxis_transform(), color=INK); b.text(3.2, -.2, "among the late kind", ha="center", transform=b.get_xaxis_transform(), color=INK)
b.set_ylim(0, 185); b.set_yticks(range(0, 151, 50))
b.set_title("Children of 100 newborns", loc="left", fontsize=11, color=SOFT, pad=10)
for q in (a, b):
    q.grid(axis="y", color=GRID, lw=.8); q.set_axisbelow(True); q.tick_params(length=0)
    for s in q.spines.values():
        s.set_visible(False)
f.text(.05, .945, "Given a way to pass it on, the land chose Bobs who trust what they learn", fontsize=14, weight="bold")
f.text(.05, .9, "Then life got harder for the first kind. 16 lands on the left (15 lived on), 48 other lands on the right.", fontsize=10.5, color=SOFT)
f.subplots_adjust(left=.05, right=.98, top=.8, bottom=.17, wspace=.52)
f.savefig(T.HERE.parents[2] / "design" / "portable_brain" / "fifth_number_v1.png", facecolor="#ffffff")
print({" among ".join(k): round(float(v), 2) for k, v in R.items()})
