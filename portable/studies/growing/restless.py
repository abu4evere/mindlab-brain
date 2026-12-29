"""How restless should a mind be? (design/portable_brain/restless_v1.md; the creator, 29 Dec 2026: "Yes i like it") A copy of the growing land; neither the land's laws nor the main Bob are changed.
  python restless.py check                      without stumbles it is the growing land to the last bit; with nothing but stumbles all four moves come equally often
  python restless.py run workers 820 844        one life: 12 first ones each with 0, 2, 6, 18 stumbles of 100 moves, side by side
  python restless.py show 820 844
  python restless.py people workers 850 882     many generations: a child stumbles about as often as its parent
  python restless.py luck 850 882
A stumble: this one move is thrown by dice, all four equally likely. Everything else he does as always. What is done is skipped."""
import json
import sys
import time

import long
import numpy as np
import slope
from build import FIRST_PARENT, born
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from portable.worlds import growing
from portable.worlds.growing import More

OUT = long.HERE.parents[1] / "output" / "restless"
SHARES, STEPS, LONG, CHANGE, LEAST, MOST = (0.0, .02, .06, .18), 8_000, 120_000, long.CHANGE, .001, .5
FIRST = (.005, .2)                                                          # between these the first ones of part 2 are thrown
file = lambda part, s: OUT / part / f"{s}.json"


def restless(ag, share, dice):
    plan = ag.plan_fn

    def stumble(*x):
        a, calls = plan(*x)
        ag.stumbled = bool(dice.random() < share)
        return (int(dice.integers(4)) if ag.stumbled else a), calls
    ag.plan_fn = stumble


def live(seed, steps, first, change, note=None):
    growing.Mortal = long.Quick
    t0, dice, dice2 = time.time(), np.random.default_rng([seed, 94]), np.random.default_rng([seed, 93])
    land = long.QuickGround(seed, len(first), replace(More(), size=slope.SIZE, most=slope.MOST))
    brains, now, lives, bodies, dealt = {}, {}, [], [], dice2.permutation(first)
    move = lambda v, d: float(np.clip(v * np.exp(d.normal(0, change)), LEAST, MOST)) if change else v

    def wake(b):
        b.share, b.nothing = (move(b.parent.share, dice), move(b.parent.nothing, dice2)) if b.parent else (float(first[b.k]), float(dealt[b.k]))
        b.food = dict(chances=0, meals=0, slips=0, first=-1, after=0, chosen=0)     # chances; meals from the ground; those by a stumble; his age at the first; chances after it that were no stumble; meals by choice among them
        ag = brains[b.k] = born(FIRST_PARENT, 5_000_000 + 10_000 * seed + b.k)
        restless(ag, b.share, np.random.default_rng([seed, 95, b.k]))
        ag.attach(b)
        now[b.k] = b._obs()

    def write(b, t):
        lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, lived=b.t, why=b.why, children=b.children, share=b.share, nothing=b.nothing, dug=b.dug, stored=b.stored, **b.food))
    for b in land.bodies:
        wake(b)
    for t in range(1, steps + 1):
        who, moves = list(land.bodies), []
        for b in who:
            a, x, f = brains[b.k].act(now[b.k]), land.buried.get(b.at), b.food
            moves.append(a)
            if b.pouch < 0 and x is not None and x[0] == land.good and land.t - (x[1] - land.laws.keep) >= 3:
                slip, dig = brains[b.k].stumbled, a == 3
                f["chances"] += 1
                if f["first"] >= 0 and not slip:
                    f["after"], f["chosen"] = f["after"] + 1, f["chosen"] + int(dig)
                if dig:
                    f["meals"], f["slips"] = f["meals"] + 1, f["slips"] + int(slip)
                    f["first"] = b.t if f["first"] < 0 else f["first"]
        out = land.step(moves)
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b, a in zip(who, moves):
            if b.ended:
                write(b, t)
                brains.pop(b.k)
                now.pop(b.k)
                b.parent = b.parent and long.Name(b.parent.k)
            else:
                brains[b.k].learn(now[b.k], a, obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t % 1_000 == 0:
            bodies.append(len(land.bodies))
            long.gc.collect()
            if note:
                note(t, bodies)
        if not land.bodies:
            break
    for b in land.bodies:
        write(b, t)
    return dict(lives=sorted(lives, key=lambda x: x["name"]), bodies=bodies, end=t, steps=steps, alive=len(land.bodies), full=land.full, seconds=time.time() - t0, machine=long.platform.node())


def one(part, s):
    if part == "life":
        r = live(s, STEPS, np.random.default_rng([s, 98]).permutation(np.repeat(SHARES, slope.FIRST // 4)), 0.0)
    else:
        far = file(part, s).with_suffix(".far")
        far.parent.mkdir(parents=True, exist_ok=True)
        r = live(s, LONG, np.exp(np.random.default_rng([s, 98]).uniform(*np.log(FIRST), slope.FIRST)), CHANGE, lambda t, b: far.write_text(f"{t} {b[-1]}") if t % 5_000 == 0 else None)
    long.save(file(part, s), r)
    return s, r


def show(seeds):
    R = [json.loads(file("life", s).read_text()) for s in seeds if file("life", s).exists()]
    print(f"{len(R)} lands; the computer's limit of bodies reached in {sum(r['full'] > 0 for r in R)}")
    G = [[[x for x in r["lives"] if x["parent"] < 0 and x["share"] == q] for q in SHARES] for r in R]
    dice = np.random.default_rng(0)
    pick = np.vstack([np.arange(len(R)), dice.integers(len(R), size=(10_000, len(R)))])

    def line(name, up, down):
        """A sum over a sum, over the lands thrown again: every Bob, or every chance, counts the same."""
        U, D = (np.array([[sum(f(x) for x in g) for g in land] for land in G], float) for f in (up, down))
        m = U[pick].sum(1) / np.maximum(1e-9, D[pick].sum(1))
        text = f"{name:62s}" + "".join(f"{v:9.2f}" for v in m[0]) + "  "
        for i in range(1, len(SHARES)):
            lo, hi = np.percentile(m[1:, i] - m[1:, 0], [.5, 99.5])
            text += f" | {m[0, i] - m[0, 0]:+.2f} [{lo:+.2f}, {hi:+.2f}]{'*' if lo * hi > 0 else ' '}"
        print(text)
    one_ = lambda x: 1
    print(f"{'first ones; stumbles of 100 moves':62s}" + "".join(f"{100 * q:9.0f}" for q in SHARES) + "   each against 0, 99 of 100 over lands")
    line("had a first lesson, of 100 Bobs", lambda x: 100 * (x["meals"] > 0), one_)
    line("  his age at it", lambda x: x["first"] if x["meals"] else 0, lambda x: x["meals"] > 0)
    line("chances in a life", lambda x: x["chances"], one_)
    line("digs, of 100 chances", lambda x: 100 * x["meals"], lambda x: x["chances"])
    line("after the first lesson: digs by his own choice, of 100 chances", lambda x: 100 * x["chosen"], lambda x: x["after"])
    line("meals from the ground in a life", lambda x: x["meals"], one_)
    line("steps lived", lambda x: x["lived"], one_)
    line("had a child, of 100 Bobs", lambda x: 100 * (x["children"] > 0), one_)


def throw(r, key, dice, n=2_000):
    L, row = r["lives"], {x["name"]: i for i, x in enumerate(r["lives"])}
    old = np.log([x[key] for x in L if x["parent"] < 0])
    X, k = np.empty((n, len(L))), 0
    dealt = np.array([dice.permutation(old) for _ in range(n)])
    for i, x in enumerate(L):
        if x["parent"] < 0:
            X[:, i], k = dealt[:, k], k + 1
        else:
            X[:, i] = np.clip(X[:, row[x["parent"]]] + dice.normal(0, CHANGE, n), np.log(LEAST), np.log(MOST))
    return X


def luck(seeds):
    R = [(s, json.loads(file("people", s).read_text())) for s in seeds if file("people", s).exists()]
    on = [(s, r) for s, r in R if r["alive"]]
    print(f"{len(R)} lands, {len(on)} live on; generations {[max(x['generation'] for x in r['lives']) for _, r in on]}; limit of bodies reached in {sum(r['full'] > 0 for _, r in R)}")
    print("in doublings against the middle of the first ones' range; the mean over the lands | by dice alone, 99 of 100 | lands above the middle of their dice")
    for key in ("share", "nothing"):
        real, dealt, mid = [], [], np.log(FIRST).mean()
        for s, r in on:
            w = long.weight(r)
            real.append((np.log([x[key] for x in r["lives"]]) - mid) @ w / w.sum() / np.log(2))
            dealt.append((throw(r, key, np.random.default_rng([s, 5])) - mid) @ w / w.sum() / np.log(2))
        M, D = np.mean(real), np.mean(dealt, 0)
        lo, hi = np.percentile(D, [.5, 99.5])
        print(f"  {'restless' if key == 'share' else key:9s}{M:+.2f} (that is {100 * np.exp(mid + M * np.log(2)):.2f} of 100 moves) | {lo:+.2f} to {hi:+.2f} | {sum(a > np.median(b) for a, b in zip(real, dealt))} of {len(on)}{'   clear' if not lo <= M <= hi else ''}")
        print("    land by land: " + " ".join(f"{v:+.1f}" for v in real))


def check():
    key = lambda r: [(x["name"], x["parent"], x["lived"], x["children"], x["stored"], x["dug"]) for x in r["lives"]]
    a, b = live(80, 150, [0.0] * 48, 0.0), long.live("0", 80, 150, [FIRST_PARENT] * 48, 5_800_000, change=0.0)
    print("no stumbles, the growing land to the last bit:", key(a) == key(b))
    ag = born(FIRST_PARENT, 1)
    restless(ag, 1.0, np.random.default_rng(1))
    ag.attach(long.QuickGround(80, 2, replace(More(), size=slope.SIZE, most=slope.MOST)).bodies[0])
    print("nothing but stumbles, the four moves in 2,000:", np.bincount([ag.plan_fn(ag.h, 4, ag._bundles[ag._attached_id].adapter.act_emb, None, None, np.array([.5]), lambda a: 0.0, ag.cfg, ag.rng)[0] for _ in range(2_000)]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("run", "people"):
        part = "life" if a[0] == "run" else "people"
        jobs = [s for s in range(int(a[2]), int(a[3])) if not file(part, s).exists()]
        print(len(jobs), "lands to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(one, part, s) for s in jobs]):
                s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} {part} land {s}: {r['alive']} alive at step {r['end']} ({r['seconds']:.0f} s)", flush=True)
        print("RESTLESS DONE", flush=True)
    elif a[0] == "check":
        check()
    else:
        (show if a[0] == "show" else luck)(range(int(a[1]), int(a[2])))
