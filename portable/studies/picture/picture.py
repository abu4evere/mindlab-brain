"""Newborn Bobs who also learn what each move adds: do they find their way from further off, and do they live better? (design/portable_brain/picture_v1.md; the creator, 29 Dec 2026, about 17:40: "yes build that copy with new Bobs and test it")
  python picture.py check arm | try land steps arm        python picture.py run workers 950 998 [arms]        python picture.py show 950 998 | 1000 1048
The land: the hunting land (new_acl/bob_hunts.py, arm "law"). A child is built and learns like its parent.
APART, lands 950 to 997: every land is lived once by each arm, 12 first ones of one kind, the same brains at birth.
  own     the first parent as he is
  adds    he also learns what each move adds (adds.py) and takes the move that adds most; the new part gets each smell against how strong it usually was in his own life
  raw     the same, but the new part gets the smells as they come
  nose    no new way of learning: he is "own", but all of him gets each smell against how strong it usually was in his own life
  dice    like "adds", but what he takes for the gain of a move is that of another moment of his life
  liar    like "adds", but he feels the hunger of another body        newborn  "own" who never learns        random  moves by dice
TOGETHER, arm "mixed", lands 1000 to 1047: 15 first ones, three each of own, adds, raw, nose and dice, dealt by dice, all in one land."""
import json
import sys
import time

import numpy as np

import adds as A
sys.path.insert(0, str(A.HERE.parent / "new_acl"))
import bob_hunts as B  # noqa: E402
import long  # noqa: E402
import prey  # noqa: E402
import reach as Q  # noqa: E402
from build import FIRST_PARENT  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

OUT, KINDS, LIVE, YOUNG = B.OUT.parent / "picture", ("own", "adds", "raw", "nose", "dice"), 8_000, 2_000
ARMS = KINDS + ("liar", "newborn", "random")
AGES = {500: False, 1_000: True, 2_000: False}                              # asked at; the chases too?
Q.FAR, Q.TIMES = (3, 5), 5                                                  # fruit from 3 and 5 steps, a standing animal from 3 and 5, nothing from 3 and 5: five times each
file = lambda arm, s: OUT / arm / f"{s}.json"


def newborn(kind, seed):
    if kind == "random":
        return np.random.default_rng([seed, 9])
    if kind in ("own", "nose", "newborn"):
        ag = A.born(FIRST_PARENT, seed, "nose" if kind == "nose" else "own")
        ag.learning = kind != "newborn"
        return ag
    ag = A.born(FIRST_PARENT, seed, "alone", "raw" if kind == "raw" else "usual")
    ag.adds.mixed = np.random.default_rng([seed, 74]) if kind == "dice" else None
    return ag


def asked(ag, land, b, chases):
    """With his own brain, which afterwards is as it was."""
    if isinstance(ag, np.random.Generator):
        mover = lambda me, g=np.random.default_rng([land.seed, 78, b.k]): lambda o: int(g.integers(4))
        return dict(reach=Q.reach(land, b, mover), **(dict(caught=sum(c for c, _, _ in B.trial(land, b, mover))) if chases else {}))
    was, dice = {k: B.copy.copy(getattr(ag, k)) for k in ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")}, ag.rng.bit_generator.state
    ad, nose = getattr(ag, "adds", None), getattr(ag, "nose", None)
    last, smelt = ad and (ad.last, ad.now, ad.same[:]), nose and (nose.was, nose.got)

    def mover(_):
        for k in ("h", "h_slow", "prev_action", "prev_needs"):
            setattr(ag, k, B.copy.copy(was[k]))
        if ad:
            ad.last, ad.now = last[:2]
        return ag.act
    ag.learning = False
    out = dict(reach=Q.reach(land, b, mover))
    if chases:
        out["caught"] = sum(c for c, _, _ in B.trial(land, b, mover))
    for k, v in was.items():
        setattr(ag, k, v)
    if ad:
        ad.last, ad.now, ad.same = last
    if nose:
        nose.was, nose.got = smelt
    ag.rng.bit_generator.state = dice
    return out


def live(arm, s, steps=LIVE, ages=AGES):
    t0 = time.time()
    prey.BEASTS.update(B.NUMBERS, first=20)
    land = Q.Still(s, 15 if arm == "mixed" else B.FIRST, B.More())
    dealt = np.random.default_rng([s, 77]).permutation(np.repeat(KINDS, 3)) if arm == "mixed" else [arm] * B.FIRST
    brains, note, lives = {}, {}, []

    def wake(b):
        b.sort = str(dealt[b.k]) if b.parent is None else b.parent.sort
        note[b.k] = dict(asked={}, meals=[], bad=[], caught=[], hunger=0.0, cells=set(), moves=[0] * 4)
        ag = brains[b.k] = newborn(b.sort, 5_000_000 + 10_000 * s + b.k)
        if b.sort != "random":
            ag.attach(b)

    def feel():
        """liar: the hunger of the next one in the row; the last one left feels half hungry for ever."""
        obs = {b.k: b._obs() for b in land.bodies}
        if arm == "liar":
            ks = list(obs)
            real = {k: obs[k].needs for k in ks}
            obs = {k: B.Obs(obs[k].senses, real[ks[(i + 1) % len(ks)]] if len(ks) > 1 else np.array([.5]), obs[k].done) for i, k in enumerate(ks)}
        return obs

    def write(b, t):
        q, ag = note.pop(b.k), brains.pop(b.k)
        q["cells"] = len(q["cells"])
        lives.append(dict(name=b.k, kind=b.sort, parent=b.parent.k if b.parent else -1, born=t - b.t, lived=b.t, why=b.why, children=b.children, same=getattr(getattr(ag, "adds", None), "same", None), **q))
        sort, b.parent = b.sort, b.parent and long.Name(b.parent.k)
        if b.parent:
            b.parent.sort = sort
    for b in land.bodies:
        wake(b)
    now = feel()
    for t in range(1, steps + 1):
        who = list(land.bodies)
        moves = [int(brains[b.k].integers(4)) if b.sort == "random" else brains[b.k].act(now[b.k]) for b in who]
        had = {b.k: b.prey for b in who}
        land.step(moves)
        for b in land.born:
            wake(b)
        obs = feel()
        for b, a in zip(who, moves):
            q = note[b.k]
            if b.t <= YOUNG:
                q["moves"][a] += 1
                q["hunger"] += float(b.hunger)
                q["cells"].add(b.at)
            if b.prey > had[b.k]:
                q["caught"].append(b.t)
            if b.ate == 1:
                q["meals"].append(b.t)
            elif b.ate == 0:
                q["bad"].append(b.t)
            if b.ended:
                write(b, t)
                continue
            if b.sort not in ("random", "newborn"):
                brains[b.k].learn(now[b.k], a, obs[b.k])
            if b.t in ages:
                q["asked"][str(b.t)] = asked(brains[b.k], land, b, ages[b.t])
        now = obs
        if t % 500 == 0:
            long.gc.collect()
        if not land.bodies:
            break
    for b in list(land.bodies):
        write(b, t)
    return dict(lives=sorted(lives, key=lambda x: x["name"]), end=t, alive=len(land.bodies), full=land.full, seconds=time.time() - t0, machine=long.platform.node())


def one(arm, s):
    r = live(arm, s)
    long.save(file(arm, s), r)
    return arm, s, r


YES = {  # number of a first one: how it is counted; the dead have what they had
    "fruit from 5, of 100, of those alive at 1,000": lambda x: (x["asked"]["1000"]["reach"][1], Q.TIMES) if "1000" in x["asked"] else (0, 0),
    "the same, the dead count as not found": lambda x: (x["asked"]["1000"]["reach"][1] if "1000" in x["asked"] else 0, Q.TIMES),
    "MEALS in his first 2,000 steps (hundredths)": lambda x: (sum(t <= YOUNG for t in x["meals"] + x["caught"]), 1)}
MORE = {
    **{f"{n}, at {age}": (lambda x, i=i, age=age: (x["asked"][age]["reach"][i], Q.TIMES) if age in x["asked"] else (0, 0)) for age in ("500", "1000", "2000") for i, n in enumerate(("fruit from 3", "fruit from 5", "animal from 3", "animal from 5", "nothing 3", "nothing 5"))},
    "running animal caught, of 100, at 1000": lambda x: (x["asked"]["1000"]["caught"], B.CHASES) if "1000" in x["asked"] else (0, 0),
    "alive at 1,000, of 100": lambda x: (x["lived"] >= 1_000, 1), "alive at 2,000, of 100": lambda x: (x["lived"] >= 2_000, 1), "steps lived / 100": lambda x: (x["lived"] / 1e4, 1),
    "good fruit, first 2,000 (hundredths)": lambda x: (sum(t <= YOUNG for t in x["meals"]), 1), "animals, first 2,000 (hundredths)": lambda x: (sum(t <= YOUNG for t in x["caught"]), 1),
    "bad fruit, first 2,000 (hundredths)": lambda x: (sum(t <= YOUNG for t in x["bad"]), 1), "meals in 1,000 steps lived, first 2,000": lambda x: (10 * sum(t <= YOUNG for t in x["meals"] + x["caught"]), min(YOUNG, x["lived"])),
    "mean hunger, first 2,000 (hundredths)": lambda x: (x["hunger"], min(YOUNG, x["lived"])), "cells seen": lambda x: (x["cells"] / 100, 1), "children (hundredths)": lambda x: (x["children"], 1),
    "straight on, of 100 moves": lambda x: (x["moves"][1], sum(x["moves"])), "same move as his imagination, of 100": lambda x: (x["same"][1], x["same"][0]) if x["same"] else (0, 0)}


def drawn(T):
    """100 x all that was counted / all it was counted of, over the lands as they are and over 10,000 draws of lands."""
    n = len(T)
    pick = np.vstack([np.arange(n), np.random.default_rng(0).integers(n, size=(10_000, n))])
    q = np.array(T, float)[pick].sum(1)
    return 100 * q[:, 0] / np.maximum(1e-9, q[:, 1])


def say(d):
    lo, hi = np.percentile(d[1:], [.5, 99.5])
    return f"{d[0]:+7.1f} [{lo:+.1f}, {hi:+.1f}]" + (" CLEAR" if lo * hi > 0 else "")


def show(seeds):
    R = {a: {s: json.loads(file(a, s).read_text()) for s in seeds if file(a, s).exists()} for a in ARMS + ("mixed",)}
    if R["mixed"]:
        return together(R["mixed"])
    S = [s for s in seeds if all(s in R[a] for a in ARMS)]
    print(f"{len(S)} lands, each lived by every arm; first ones " + ", ".join(f"{a} {sum(x['parent'] < 0 for s in S for x in R[a][s]['lives'])}" for a in ARMS))
    print("alive at the end, a land: " + ", ".join(f"{a} {np.mean([R[a][s]['alive'] for s in S]):.2f}" for a in ARMS) + f"\n\n{'first ones only':50s}" + "".join(f"{a:>9s}" for a in ARMS) + "    adds minus own")
    for part in (YES, MORE):
        for name, f in part.items():
            V = {a: drawn([np.sum([f(x) for x in R[a][s]["lives"] if x["parent"] < 0], 0) for s in S]) for a in ARMS}
            print(f"{name:50s}" + "".join(f"{V[a][0]:9.1f}" for a in ARMS) + "  " + say(V["adds"] - V["own"]))
            if part is YES:
                print(" " * 20 + " | ".join(f"{a} - {b} {say(V[a] - V[b])}" for a, b in (("raw", "own"), ("nose", "own"), ("adds", "raw"), ("adds", "nose"), ("adds", "dice"), ("dice", "own"), ("adds", "liar"))))
        print()
    V = {a: drawn([(R[a][s]["alive"], 1) for s in S]) for a in ARMS}
    print("alive at the end, a land (hundredths), adds minus own " + say(V["adds"] - V["own"]) + " | nose minus own " + say(V["nose"] - V["own"]))


def together(R):
    S = sorted(R)
    print(f"TOGETHER, {len(S)} lands; of all alive at the end, how many of 100 are of each kind (20 if nothing mattered); all: {sum(R[s]['alive'] for s in S)}")
    end = lambda x, s: x["born"] + x["lived"] >= R[s]["end"] and not x["why"]
    for k in KINDS:
        print(f"  {k:6s}" + say(drawn([(sum(end(x, s) and x["kind"] == k for x in R[s]["lives"]), sum(end(x, s) for x in R[s]["lives"])) for s in S]) - 20)
              + "   born (first ones too), of 100 " + say(drawn([(sum(x["kind"] == k for x in R[s]["lives"]), len(R[s]["lives"])) for s in S]) - 20)
              + f"   meals first 2,000, a first one {np.mean([sum(t <= YOUNG for t in x['meals'] + x['caught']) for s in S for x in R[s]['lives'] if x['kind'] == k and x['parent'] < 0]):.2f}")


def check(k):
    """Asked at an age when he has just had a lesson (every 16 steps), his life goes on exactly as if nobody had asked. At other ages the few moments he was gathering for the next lesson are lost, in all arms alike (as in bob_hunts.py)."""
    cut = lambda r: [(x["name"], x["lived"], x["meals"], x["caught"], x["hunger"]) for x in r["lives"]]
    print(f"asking changes nothing in his life, {k}:", cut(live(k, 79, 640, {})) == cut(live(k, 79, 640, {512: True})), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check(a[1])
    elif a[0] == "try":
        s, steps = int(a[1]), int(a[2])
        for arm in a[3].split(","):
            r = live(arm, s, steps, AGES if steps > 1_000 else {500: True})
            if len(a) > 4:
                long.save(file(arm, s), r)
            print(f"{arm} {s}: {r['seconds']:.0f} s, {r['alive']} alive, {len(r['lives'])} lived", flush=True)
    elif a[0] == "run":
        jobs = [(w, s) for s in range(int(a[2]), int(a[3])) for w in (a[4].split(",") if len(a) > 4 else ARMS) if not file(w, s).exists()]
        t = time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                w, s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {s}: {r['alive']} alive at step {r['end']}, {r['seconds']:.0f} s; {i} of {len(jobs)}, about {(time.time() - t) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("PICTURE DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
