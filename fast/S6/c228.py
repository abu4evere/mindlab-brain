"""V2-28's adult phase and tests on the C++ engine (step 6; ../adult.cpp, ../adultcore.py).

The same lands, colours, random streams and output files as v228.adult / v228.test, with the life run in C++.
Settings (OUT, ADULT_LANDS, the pilot's choice) are whatever the v228 module holds when these run: import v228b first
for V2-28b's.
  adult_c(arm, seed, steps, out)   -> out/{arm}_{seed}.npz, out/trainlog_{arm}_{seed}.json
  test_c(arm, seed, adult_dir, test_dir)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V228"))
sys.path.insert(0, str(HERE.parent))
import v228  # noqa: E402
from v228 import np, W, R3, MoveVIN6, home_brain, host  # noqa: E402
import adultcore  # noqa: E402


def adult_c(arm, seed, steps=v228.ADULT_STEPS, out=None):
    out = Path(out or v228.OUT / "adult")
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return None
    net = home_brain(seed)
    v228.configure(arm, seed, bumps=True)
    rng = np.random.default_rng([v228.SEED0, seed, 7])
    A = adultcore.Adult(net, v228.RULE["kind"], v228.SICK["D"], v228.SICK["H"], rng, v228.SHUF_RNG["r"], steps, True)
    total, life, bp, bs, t0, log = 0, 0, 0, 0, time.time(), []
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        info = A.get()
        total = int(info[0])
        bp += int(info[7])
        bs += int(info[8])
        if life % 50 == 0 or total >= steps:
            log.append({"step": total, "life": life, "bites_p": bp, "bites_s": bs, "seconds": round(time.time() - t0)})
            print(json.dumps(log[-1]), flush=True)
    A.get(net)
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "D": v228.SICK["D"],
                                                                "H": v228.SICK["H"], "machine": host(),
                                                                "engine": "C++"}))
    print("adult done", arm, seed, flush=True)
    return net


def load(path):
    net = MoveVIN6.__new__(MoveVIN6)
    with np.load(path) as z:
        net.p = {k: z[k].copy() for k in z.files}
    net.fixed_map, net.frozen = False, set()
    return net


def test_lives(A, lands, safe_mode=False, sick_on=True):
    out = []
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        A.start(pw, sick_on=sick_on)
        A.set_rng(np.random.default_rng(ls))
        out.append({"land": ls, **A.test_life(safe_mode)})
    return out


def test_c(arm, seed, adult_dir=None, test_dir=None):
    d = Path(test_dir or v228.OUT / "test")
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{arm}_{seed}.json"
    if path.exists():
        return
    net = load(Path(adult_dir or v228.OUT / "adult") / f"{arm}_{seed}.npz")
    v228.configure(arm, seed, bumps=False)
    A = adultcore.Adult(net, v228.RULE["kind"], v228.SICK["D"], v228.SICK["H"], np.random.default_rng(0),
                        v228.SHUF_RNG["r"], 0, False)
    lives = test_lives(A, v228.TEST_LANDS)
    v228.SICK["on"] = False                                          # the both-safe copy of the same lands
    safe = test_lives(A, v228.TEST_LANDS, safe_mode=True, sick_on=False)
    v228.SICK.update(new=False)                                      # home world: no new foods
    home = [x["survived"] for x in test_lives(A, v228.HOME_LANDS, sick_on=False)]
    v228.SICK.update(on=True, new=True)
    path.write_text(json.dumps({"arm": arm, "seed": seed, "D": v228.SICK["D"], "H": v228.SICK["H"], "lives": lives,
                                "safe_passup_opp": sum(x["passup_opp"] for x in safe),
                                "safe_passup": sum(x["passup"] for x in safe),
                                "home_survival": float(np.mean(home)), "machine": host(), "engine": "C++"}))
    print("test", arm, seed, flush=True)


def job_c(arm, seed):
    adult_c(arm, seed)
    test_c(arm, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job_c(a[2], int(a[3]))
