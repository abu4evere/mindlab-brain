"""Looked at after the lines were counted (no line of the plan): the long memory alone beside now, the weak Snake lives, how many moments were kept."""
import json

import numpy as np

import whole_memory as W

x, t = W.table(1, ["now", "half", "long"]), {48: 2.012, 96: 1.985}


def say(name, d):
    h = t[len(d)] * d.std(ddof=1) / len(d) ** .5
    print(f"{name}: {d.mean():+.1f} [{d.mean() - h:+.1f}, {d.mean() + h:+.1f}]")


for what, name in (("0", "food at once"), ("4", "food 4 steps late"), ("snake", "Snake")):
    say(f"{name}, long minus now", x[what]["long"][:, 0] - x[what]["now"][:, 0])
for w in ("half", "long"):
    say(f"Snake again after Button World, {w} minus now", x["snake"][w][:, 2] - x["snake"]["now"][:, 2])
for w, v in x["snake"].items():
    print(f"Snake {w}: under 4 apples {int((v[:, 0] < 4).sum())} of 96; middle one {np.median(v[:, 0]):.1f}")
for w in ("half", "long"):
    k = [json.loads(W.place("snake", w, i).read_text())["kept"] for i in W.SNAKE[1]]
    print(f"moments kept at the end of the Snake life, {w}: {min(k)} to {max(k)}, mean {np.mean(k):.0f};", "food:", *sorted({int(q) for what in "04" for q in x[what][w][:, 2]})[:3])
for w in ("now", "half", "long"):
    print(w, "late food, each exam:", *[f"{np.mean([W.score(json.loads(W.place('4', w, i).read_text())['exams'][n][1]) for i in W.FOOD[1]]):+.0f}" for n in range(4)], "| at once:", *[f"{np.mean([W.score(json.loads(W.place('0', w, i).read_text())['exams'][n][1]) for i in W.FOOD[1]]):+.0f}" for n in range(4)])
