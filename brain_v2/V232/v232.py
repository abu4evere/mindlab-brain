"""V2-32: two learning Bobs (questions.md, V232-frozen).

Two Bobs (twins: both start from home brain s, each with its own random streams) live and learn together in V2-30d's
world: the food, patches and relocation are shared (fast/adult.cpp, ad_pair_*), both sleep at the one shelter, neither
blocks the other, neither planner sees the other. Each Bob's watched memory (V2-31's) is fed from the other's bites seen
in its 3 x 3 view and the other's cries heard within 5 cells. Arms (S = delay 14, L = 42):
  PAIRWATCH-S / -L   both Bobs use the watched memory (watched harm and watched trust)
  PAIRDEAF-S  / -L   the same pair, memories ignore each other (the control)
  PAIRSHAM-S  / -L   PAIRWATCH, each seen bite recorded under a colour drawn from the other's seen bites' true colours
  python v232.py job PAIRWATCH-S 1        both adult phases (1M steps each) and the tests -> output/adult, output/test
  python v232.py testoff PAIRWATCH-S 1    PAIRWATCH's brains tested with the watched memory off -> output/test_off
  python v232.py pilot 17                 the pilot (V2-30d's WARY brains of seed 1 as twins; reports only)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V231"))
import v231  # noqa: E402  (V2-30d's world and WARY through V2-30f's chain; the companion stays off)
from v231 import v230f, v230d, v229, v228, W, np  # noqa: E402
import adultcore  # noqa: E402

v228.OUT = HERE / "output"
SEED_P = 20261232                                 # each life's SHAM streams: [SEED_P, seed, life, bob]
WATCH_OF = {"PAIRWATCH": "WATCH", "PAIRDEAF": "NOWATCH", "PAIRSHAM": "SHAM"}
V230D_ADULT = HERE.parent / "V230d" / "output" / "adult"


def configure(arm, seed, bumps):
    dl = arm.split("-")[1]
    v230f._plain_configure(f"WARY-{dl}", seed, bumps)    # V2-30d's one-poison world and WARY
    v230f.TRUST["on"] = False
    v231.COMP.update(on=False)


v229.configure = configure


def new_bob(net, arm, seed, rng, steps, bumps, pi):
    v230d.WARY["pi"] = pi
    return v229.new_adult(net, arm, seed, rng, steps, bumps)


def start_pair(A, B, land, watch, seed, life, sick_on=True):
    A.start(W.World(W.make_land(land), v228.R3.regrowth()), sick_on=sick_on)
    B.start(W.World(W.make_land(land), v228.R3.regrowth()), sick_on=sick_on)
    A.pair_set(watch, np.random.default_rng([SEED_P, seed, life, 0]), False)
    B.pair_set(watch, np.random.default_rng([SEED_P, seed, life, 1]), True)


def adult_c(arm, seed, steps=v228.ADULT_STEPS, out=None):
    """Both Bobs' adult phases together; WARY learns pi at each finished life, per Bob."""
    out = Path(out or v228.OUT / "adult")
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}_B.npz").exists():
        return
    watch = WATCH_OF[arm.split("-")[0]]
    nA, nB = v228.home_brain(seed), v228.home_brain(seed)
    A = new_bob(nA, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, True, 0.0)
    B = new_bob(nB, arm, seed, np.random.default_rng([v228.SEED0, seed, 8]), steps, True, 0.0)
    B.set_shuf(np.random.default_rng([v228.SEED0, seed, 9]))
    life, t0, log, nxt, pis = 0, time.time(), [], v229.CURVE, []
    while True:
        ta, tb = int(A.get()[0]), int(B.get()[0])
        if ta >= steps and tb >= steps:
            break
        life += 1
        pis.append([A.wary_state()["pi"], B.wary_state()["pi"]])
        start_pair(A, B, v228.ADULT_LANDS + 1000 * seed + life, watch, seed, life)
        adultcore.pair_run(A, B)
        A.wary_life_end()
        B.wary_life_end()
        ta, tb = int(A.get()[0]), int(B.get()[0])
        if min(ta, tb) >= nxt or (ta >= steps and tb >= steps):
            log.append({"step": [ta, tb], "life": life, "seconds": round(time.time() - t0),
                        "pi": [A.wary_state()["pi"], B.wary_state()["pi"]]})
            print(json.dumps(log[-1]), flush=True)
            while nxt <= min(ta, tb):
                nxt += v229.CURVE
    A.get(nA)
    B.get(nB)
    np.savez(out / f"{arm}_{seed}_A.npz", **nA.p)
    np.savez(out / f"{arm}_{seed}_B.npz", **nB.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({
        "log": log, "lives": life, "D": v228.SICK["D"], "H": v228.SICK["H"], "pi_life": pis,
        "pi_final": [A.wary_state()["pi"], B.wary_state()["pi"]], "watch": watch, "twins_of_home_brain": seed,
        "machine": v228.host(), "engine": "C++"}))
    print("adult done", arm, seed, flush=True)


def bob_record(X, r):
    r.update(X.v229_stats())
    r.update(X.v230d_stats())
    r.update(X.v230e_stats()[0])
    r.update(X.v231_stats())
    r.update(X.pair_stats())
    return r


def test_pair(A, B, watch, seed, lands, test_seed):
    lives = []
    for i, ls in enumerate(lands):
        start_pair(A, B, ls, watch, test_seed, i + 1)
        A.set_rng(np.random.default_rng(ls))
        B.set_rng(np.random.default_rng([ls, 1]))
        ra, rb = adultcore.pair_test_life(A, B)
        lives.append({"land": ls, "A": bob_record(A, ra), "B": bob_record(B, rb)})
    return lives


def test(arm, seed, watch=None, test_dir=None):
    """The tests on V2-30d's test lands with pi frozen at each Bob's final value (watch: override, for testoff)."""
    d = Path(test_dir or v228.OUT / "test")
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{arm}_{seed}.json"
    if path.exists():
        return
    tl = json.loads((v228.OUT / "adult" / f"trainlog_{arm}_{seed}.json").read_text())
    watch = watch or WATCH_OF[arm.split("-")[0]]
    configure(arm, seed, False)
    A = new_bob(v229.c228.load(v228.OUT / "adult" / f"{arm}_{seed}_A.npz"), arm, seed, np.random.default_rng(0), 0,
                False, tl["pi_final"][0])
    B = new_bob(v229.c228.load(v228.OUT / "adult" / f"{arm}_{seed}_B.npz"), arm, seed, np.random.default_rng(0), 0,
                False, tl["pi_final"][1])
    lives = test_pair(A, B, watch, seed, list(v228.TEST_LANDS), seed)
    path.write_text(json.dumps({"arm": arm, "seed": seed, "D": v228.SICK["D"], "H": v228.SICK["H"], "watch": watch,
                                "pi": tl["pi_final"], "lives": lives, "machine": v228.host(), "engine": "C++"}))
    print("test", arm, seed, watch, flush=True)


def job(arm, seed):
    adult_c(arm, seed)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


def testoff(arm, seed):
    test(arm, seed, watch="NOWATCH", test_dir=v228.OUT / "test_off")
    print("testoff done", arm, seed, flush=True)


def pilot(seed):
    """Reports only: V2-30d's WARY brains of seed 1 as twins with PAIRWATCH's memory, 20 lands no study uses."""
    out = HERE / "output" / "pilot"
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for dl in ("S", "L"):
        arm = f"PAIRWATCH-{dl}"
        configure(arm, seed, False)
        pi = json.loads((V230D_ADULT / f"trainlog_WARY-{dl}_1.json").read_text())["pi_final"]
        A = new_bob(v229.c228.load(V230D_ADULT / f"WARY-{dl}_1.npz"), arm, seed, np.random.default_rng(0), 0, False, pi)
        B = new_bob(v229.c228.load(V230D_ADULT / f"WARY-{dl}_1.npz"), arm, seed, np.random.default_rng(0), 0, False, pi)
        lives = test_pair(A, B, "WATCH", seed, list(range(970001, 970021)), seed)
        k = lambda key: [x[b][key] for x in lives for b in "AB"]                       # noqa: E731
        res[dl] = {"pi": pi, "pair_lives": len(lives),
                   "informative_pair_share": float(np.mean([x["A"]["p_informative"] + x["B"]["p_informative"] > 0
                                                            for x in lives])),
                   "seen_bites_mean": float(np.mean(k("p_seen"))), "seen_poison_mean": float(np.mean(k("p_seen_poison"))),
                   "cries_heard_mean": float(np.mean(k("p_cries"))), "near_steps_mean": float(np.mean(k("p_near"))),
                   "near_at_shelter_mean": float(np.mean(k("p_near_shelter"))),
                   "survival": float(np.mean(k("survived"))), "meals_mean": float(np.mean(k("meals"))),
                   "poison_mean": float(np.mean(k("bites_p")))}
        print(dl, json.dumps(res[dl]), flush=True)
    (out / f"pilot_{seed}.json").write_text(json.dumps({**res, "machine": v228.host()}, indent=1))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pilot":
        pilot(int(a[2]))
    else:
        {"job": job, "testoff": testoff}[a[1]](a[2], int(a[3]))
