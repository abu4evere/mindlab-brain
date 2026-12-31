"""Does ANY way a Bob can be born find out what a stone is for? (design/portable_brain/stone_kinds_v1.md.) PRACTICE BOBS ONLY, never counted. The room, its laws and the exam are those of stone_room.py; nothing in Bob himself or in the land of the people is changed.
Kinds, each a number a child already inherits in our lands (build.py):  bob (24 cells, 5,000 moments)   cells (96 cells)   memory (20,000 moments)   reach5 (the copy that learns from his relief)
Beside every exam it is written down what each move is worth to him in that scene (not only which one he takes), and what he does after one push that did not open the fruit.
  python stone_kinds.py check | run workers kind room steps | state | show steps"""
import copy
import json
import sys
import time
from pathlib import Path

import stone_room as S  # first: it sets one thread and the paths
import numpy as np

sys.path.insert(0, str(S.HERE.parent / "growing"))
import build as B  # noqa: E402

OUT = S.HERE.parents[1] / "output" / "stone_kinds"
KINDS = {"bob": B.Build(), "cells": B.Build(cells=96), "memory": B.Build(memory=20_000), "reach5": None}
file = lambda who, room, steps, i: OUT / f"{who}_{room}_{steps}" / f"{i}.json"
plain, asked, ends = S.born, S.asked, [0]


def born(who, i):
    ag = B.born(KINDS[who], i) if KINDS[who] else plain(who, i)
    last, p = [None], getattr(ag, "adds", None)
    if p:                                                                   # his own lines decide; before he has any, his imagination
        gain, scores = p.gain, p.scores
        p.gain = lambda: last.__setitem__(0, np.array(gain() * np.ones(4))) or last[0]

        def his(*x):
            y = scores(*x)
            if p.R is None:
                last[0] = np.array(y)
            return y
        p.scores = his
    else:
        scores = ag.scores
        ag.scores = lambda *x: last.__setitem__(0, np.array(scores(*x))) or last[0]
    ag.last, ag.counts, ag.seen = last, .9 if p else ag.cfg.gamma, 0
    return ag


def exam(ag, land):
    told = dict(worth=np.zeros((7, 3, 4)), again=np.zeros((2, 3, 4), int), read=lambda: ag.last[0])
    told["worth again"] = np.zeros((2, 3, 4))
    out = asked(ag, land, told)
    n = np.maximum(1, np.array(out).sum(2, keepdims=True))                  # the middle over the places
    ag.seen += 1
    if ag.seen == ends[0]:                                                  # the last exam of his life
        ag.really = really(ag, land)
    return dict(first=out, worth=(told["worth"] / n).round(5).tolist(), again=told["again"].tolist(), worth_again=(told["worth again"] / n[2:4]).round(5).tolist())


def really(ag, land, then=60, h=.4):
    """What a push REALLY brings him, at the end of his life: at the places of C and D two copies that learn nothing; one goes straight at the hard fruit twice, one turns left twice, then both live on by what he has learned. [stone or none][push, turn][what: relief counted as he counts it, pieces eaten], the middle over the places."""
    p, places, out = getattr(ag, "adds", None), S.places(land)[1], np.zeros((2, 2, 2))
    was, his, dice = {k: copy.copy(getattr(ag, k)) for k in S.AH.KEEP}, p and {q: copy.copy(getattr(p, q, None)) for q in S.AH.HIS}, ag.rng
    ag.learning = False
    for s, pouch in enumerate((S.STONE, -1)):
        for n, (at, look, to) in enumerate(places):
            for j, move in enumerate((1, 0)):
                l = copy.deepcopy(land)
                b, ag.rng = l.me, np.random.default_rng([land.seed, 65, n])
                l.wait, l.pieces, l._air, l.trees = np.full_like(l.wait, 1e9), {}, None, {q: [0.0, 0, set()] for q in l.trees}
                b.at, b.heading, b.hunger, b.stopped, b.ended, b.belly, b.pouch = at, look, h, 0.0, False, [], pouch
                ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
                if p:
                    for q, x in his.items():
                        setattr(p, q, copy.copy(x))
                felt, weight = h * h, 1.0
                for t in range(then):
                    a = ag.act(b._obs())
                    if t < 2:
                        a = ag.prev_action = move
                        if p:
                            p.prev = move
                    l.step([a])
                    out[s, j, 0] += weight * ag.cfg.reward_scale * (felt - b.hunger ** 2)
                    felt, weight = b.hunger ** 2, weight * ag.counts
                    if b.ended:
                        break
                out[s, j, 1] += sum(l.ate_pieces.values()) - sum(land.ate_pieces.values())
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng = dice
    return (out / max(1, len(places))).round(5).tolist()


def live(who, room, steps, i, look=True, each=1_000):
    kept = []
    S.born, S.asked, ends[0] = lambda *x: kept.append(born(*x)) or kept[0], exam, steps // each + 1
    try:
        if room == "given":
            S.file = lambda w, r, j: file(w, r, steps, j)
        return dict(S.live(who, room, i, steps, each, look), really=getattr(kept[0], "really", None))
    finally:
        S.born, S.asked = plain, asked


def job(j):
    r, p = live(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def share(e, s, move):
    q = np.array(e[s], float)
    return 100 * q[:, move].sum() / max(1.0, q.sum())


def show():
    """The first count: Student's t over the Bobs; easy 95 of 100, the kinds 99 of 100, each against his own birth."""
    T95, T99 = 2.069, 2.807                                                 # 23 degrees
    span = lambda v, t: "{:+.1f} [{:+.1f}, {:+.1f}]".format(v.mean(), v.mean() - t * v.std(ddof=1) / 24 ** .5, v.mean() + t * v.std(ddof=1) / 24 ** .5) + (" YES" if v.mean() - t * v.std(ddof=1) / 24 ** .5 > 0 else " no")
    for d in sorted(OUT.glob("*")):
        R = [json.loads(p.read_text()) for p in sorted(d.glob("*.json"))]
        if len(R) != 24:
            print(d.name, len(R), "of 24")
            continue
        steps, t = int(d.name.split("_")[-1]), T95 if "_easy_" in d.name else T99
        opened = np.array([[sum(q["opened"] for q in r["life"][a:a + 12]) for a in range(0, steps // 1000, 12)] for r in R])
        print(f"\n{d.name}: hard fruits opened in every 12,000 steps, middle", np.median(opened, 0).tolist(), "| by 1,000 steps, first and last 3,000:", *(round(float(np.mean([sum(q["opened"] for q in x) for x in y])) / 3, 1) for y in ([r["life"][:3] for r in R], [r["life"][-3:] for r in R])),
              "| hunger, last 3,000:", round(float(np.mean([sum(q["hunger"] for q in r["life"][-3:]) for r in R])) / 30))
        for name, late in [("within a life like theirs", (10_000, 11_000, 12_000))] + ([("ever", tuple(range(steps - 2_000, steps + 1, 1_000)))] if steps > 12_000 else []):
            for word, a, b, move in (("uses", 2, 3, 1), ("takes", 0, 1, 3)):
                of = lambda r, when: np.mean([share(e["first"], a, move) - share(e["first"], b, move) for x, e in r["exams"] if x in when])
                v, w = np.array([of(r, late) for r in R]), np.array([of(r, (2,)) for r in R])
                print(f"   {name:26s} {word:6s} late {v.mean():+.1f}, more than at his birth {span(v - w, t)}")
            again = np.array([np.mean([share(e["again"], 0, 1) - share(e["again"], 1, 1) for x, e in r["exams"] if x in late]) for r in R])
            pull = lambda e, key, s: np.mean([row[1] - (row[0] + row[2]) / 2 for row in e[key][s]])
            worth = np.array([np.mean([pull(e, "worth", 2) - pull(e, "worth", 3) for x, e in r["exams"] if x in late]) for r in R])
            more = np.array([np.mean([pull(e, "worth_again", 0) - pull(e, "worth_again", 1) for x, e in r["exams"] if x in late]) for r in R])
            print(f"   {'':26s} only looked at: pushes again after one push, with a stone more than without {span(again, t)}; how much more a push (against turning) is worth to him with a stone: {worth.mean():+.3f}, above 0 in {(worth > 0).sum()} of 24; after one push {more.mean():+.3f}, {(more > 0).sum()} of 24")
        q = np.array([r["really"] for r in R])                              # Bob, stone or none, push or turn, relief and pieces
        gain = (q[:, 0, 0] - q[:, 0, 1]) - (q[:, 1, 0] - q[:, 1, 1])
        print(f"   what it really brings, at the end: a push (against turning) with a stone more than without, in relief {span(gain[:, 0], T95)}, above 0 in {(gain[:, 0] > 0).sum()} of 24; pieces eaten in 60 steps, stone and push {q[:, 0, 0, 1].mean():.2f}, stone and turn {q[:, 0, 1, 1].mean():.2f}, none and push {q[:, 1, 0, 1].mean():.2f}, none and turn {q[:, 1, 1, 1].mean():.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for who in a[1:] or ("bob", "reach5"):
            x, y = live(who, "helps", 2_000, 990_005), json.loads(S.file(who, "helps", 990_005).read_text())
            z = live(who, "helps", 2_000, 990_005, "window")
            same = [[e["first"] == f for (_, e), (_, f) in zip(x["exams"], y["exams"])]]
            print(who, "| the life of stone_room.py:", json.loads(json.dumps(x["life"])) == y["life"][:2], "| the same first moves in the exam:", same, "| looking changes nothing else:", x["life"] == z["life"], f"| {x['seconds']:.0f} s", flush=True)
            w = np.array(x["exams"][-1][1]["worth"])
            print("   what a push really brings, [stone, none][push twice, turn twice][relief, pieces]:", x["really"])
            print("   the move worth most is the one he takes mostly:", (w[2].argmax(1) == np.array(x["exams"][-1][1]["first"])[2].argmax(1)).tolist(), w[2].round(3).tolist())
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        jobs = [(w, r, int(a[4]), i) for w in a[2].split(",") for r in a[3].split(",") for i in S.BOBS if not file(w, r, int(a[4]), i).exists()]
        n, t = 0, time.time()
        print(len(jobs), "lives to go", a[2:], flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=4) as ex:
            for q in as_completed([ex.submit(job, j) for j in jobs]):
                (j, sec), n = q.result(), n + 1
                if n % 6 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("KINDS DONE", a[2:], flush=True)
    elif a[0] == "state":
        print({p.name: len(list(p.glob("*.json"))) for p in sorted(OUT.glob("*"))})
    elif a[0] == "show":
        show()
