"""V2-33: a 1D eye for a 2D world (questions.md, V233-frozen).

Arms (BEST's childhood in the C++ engine, fast/cchild.py; the eye in fast/eye.hpp):
  EYE       the ring of 32 receptors, fog 5 cells
  EYENEAR   the ring, fog 1.5 cells (about the old 3 x 3 footprint)
  EYECLEAR  the ring, no fog (diagnostic)
  OLD       BEST as grown in step 5 (fast/S5/output/C/C_CS_{seed}), the 3 x 3 view, reused
Tests in the C++ adult engine on lands without new foods (Bob's fresh lands 910001-050, W3's test lands 900001-050),
nothing learns, each arm with its own eye; EYE-BLIND: EYE's and OLD's brains with sight off (touch of the own cell).
  python v233.py grow EYE 1            the childhood -> output/child/EYE_CS_1.npz (kept copy), EYE_1.npz (final)
  python v233.py test EYE 1            the tests -> output/test/EYE_{CS,final}_1.json, output/test/EYE_BLIND_CS_1.json
  python v233.py test OLD 1            OLD's tests (the kept copy) and its blind test
  python v233.py job EYE 1             grow, then test
  python v233.py pilot 17              the pilot (EYE, seed 17, a short childhood; survival and map knowledge only)
"""
from __future__ import annotations

import json
import socket
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "fast"))
sys.path.insert(0, str(MIND / "brain_v2" / "V228"))
import cchild  # noqa: E402  (BEST's childhood in C++)
import v228  # noqa: E402  (the adult engine's world chain; home lands = no new foods)
from v228 import W, R3, np  # noqa: E402
from v226 import MoveVIN6  # noqa: E402
import adultcore  # noqa: E402

OUT = HERE / "output"
S5 = MIND / "fast" / "S5" / "output" / "C"
EYES = {"EYE": (1, 32, 5.0), "EYENEAR": (1, 32, 1.5), "EYECLEAR": (1, 32, 1e9)}
FRESH, TESTL = list(range(910001, 910051)), list(W.TEST_SEEDS)


def host():
    try:
        return socket.gethostname()
    except OSError:
        return "?"


def grow(arm, seed, steps=None):
    d = OUT / "child"
    if (d / f"{arm}_CS_{seed}.npz").exists():
        return
    t0 = time.time()
    cchild.train(seed, d, name=arm, steps=steps, test_snaps=False, eye=EYES[arm])
    (d / f"growlog_{arm}_{seed}.json").write_text(json.dumps({"arm": arm, "seed": seed, "eye": EYES[arm],
                                                              "seconds": round(time.time() - t0), "machine": host()}))


def load5(path):
    with np.load(path) as z:
        return MoveVIN6.from5({k: z[k].copy() for k in z.files})


def adult_for(net, seed):
    v228.configure("NOW-S", seed, False)          # the adult engine's world; no sickness, no new foods below
    v228.SICK.update(on=False, new=False)
    return adultcore.Adult(net, "NOW", v228.SICK["D"], v228.SICK["H"], np.random.default_rng(0),
                           np.random.default_rng(1), 0, False)


def test_brain(net, seed, eye, measure=True):
    """eye: None (the 3 x 3 view), "BLIND", or (mode, receptors, fog)."""
    A = adult_for(net, seed)
    if eye is None:
        A.set_eye("VIEW", measure=measure)
    elif eye == "BLIND":
        A.set_eye("BLIND")
    else:
        A.set_eye("RING", eye[1], eye[2])
    out = {}
    for name, lands in (("fresh", FRESH), ("test", TESTL)):
        lives = []
        for ls in lands:
            A.start(W.World(W.make_land(ls), R3.regrowth()), sick_on=False)
            A.set_rng(np.random.default_rng(ls))
            r = A.test_life()
            r.update(A.v230d_stats())
            r.update(A.v230e_stats()[0])
            r.update(A.eye_stats())
            r["land"] = ls
            lives.append(r)
        out[name] = lives
    return out


def test(arm, seed):
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    jobs = []
    if arm == "OLD":
        jobs = [("OLD_CS", S5 / f"C_CS_{seed}.npz", None), ("OLD_BLIND_CS", S5 / f"C_CS_{seed}.npz", "BLIND")]
    else:
        c = OUT / "child"
        jobs = [(f"{arm}_CS", c / f"{arm}_CS_{seed}.npz", EYES[arm]), (f"{arm}_final", c / f"{arm}_{seed}.npz", EYES[arm])]
        if arm == "EYE":
            jobs.append(("EYE_BLIND_CS", c / f"EYE_CS_{seed}.npz", "BLIND"))
    for name, path, eye in jobs:
        f = d / f"{name}_{seed}.json"
        if f.exists():
            continue
        res = test_brain(load5(path), seed, eye)
        f.write_text(json.dumps({"name": name, "seed": seed, "eye": eye, **res, "machine": host(), "engine": "C++"}))
        print("test", name, seed, flush=True)


def job(arm, seed):
    if arm != "OLD":
        grow(arm, seed)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


def pilot(seed, steps=400_000):
    """Reports only: EYE grown for a short childhood (seed 17), its survival and map knowledge on 20 fresh lands."""
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    cchild.train(seed, d, name="EYE", steps=steps, test_snaps=False, eye=EYES["EYE"])
    res = {}
    for nm in ("EYE", "OLD"):
        net = load5(d / f"EYE_{seed}.npz") if nm == "EYE" else load5(S5 / "C_CS_1.npz")
        A = adult_for(net, seed)
        A.set_eye("RING", 32, 5.0) if nm == "EYE" else A.set_eye("VIEW", measure=True)
        lives = []
        for ls in range(970001, 970021):
            A.start(W.World(W.make_land(ls), R3.regrowth()), sick_on=False)
            A.set_rng(np.random.default_rng(ls))
            r = A.test_life()
            r.update(A.eye_stats())
            lives.append(r)
        res[nm] = {"survival": float(np.mean([x["survived"] for x in lives])),
                   "map_seen": float(np.mean([x["map_seen"] for x in lives])),
                   "map_right": float(np.mean([x["map_right"] for x in lives])),
                   "first_shelter": float(np.mean([x["first_shelter"] for x in lives]))}
        print(nm, json.dumps(res[nm]), flush=True)
    (d / f"pilot_{seed}.json").write_text(json.dumps({**res, "steps": steps, "machine": host()}, indent=1))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pilot":
        pilot(int(a[2]))
    else:
        {"grow": grow, "test": test, "job": job}[a[1]](a[2], int(a[3]))
