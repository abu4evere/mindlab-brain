"""V2-34: a clean foundation on the 1D eye (questions.md, V234-frozen; amendment.md).

Childhoods (BEST's recipe in the C++ engine, fast/cchild.py), every new arm with V2-33's eye (32 receptors, fog 5),
the colour memory and replay on rest; the 2 x 2 of the parent and the walking reflexes, with and without the nursery:
  BOTH       parent, walking reflexes, nursery          BOTH-HARD   parent, walking reflexes, no nursery
  NOPARENT   walking reflexes, nursery                  NOREFLEX    parent, nursery
  CLEAN      nursery (the main arm)                     CLEAN-HARD  nothing
Reused or untrained: EYE (V2-33's EYE kept copies), OLD (BEST, step 5's kept copies, the 3 x 3 view), RANDOM (each
seed's untrained starting brain with CLEAN's body).
Tests in the C++ adult engine on lands without new foods (new fresh lands 920001-050, W3's test lands 900001-050),
nothing learns, each brain with its own body; probes: EYE, BOTH, NOPARENT with the walking reflexes off; CLEAN with its
learned colour profiles shuffled (one derangement of the land's colours, "no colour" included, per life).
  python v234.py job CLEAN 1           grow (if a grown arm), then every test of that brain
  python v234.py pilot 17              the pilot (CLEAN, seed 17, a short childhood; survival only)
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
V233 = MIND / "brain_v2" / "V233" / "output" / "child"
EYE = (1, 32, 5.0)
NURSERY = 2_400_000
# parent, walking reflexes, nursery (every grown arm: the eye, the colour memory, replay on rest)
GROWN = {"BOTH": (1, 1, 1), "NOPARENT": (0, 1, 1), "NOREFLEX": (1, 0, 1), "CLEAN": (0, 0, 1),
         "CLEAN-HARD": (0, 0, 0), "BOTH-HARD": (1, 1, 0)}
FRESH, TESTL = list(range(920001, 920051)), list(W.TEST_SEEDS)


def host():
    try:
        return socket.gethostname()
    except OSError:
        return "?"


def clean_of(arm, kind_noise=False):
    parent, reflexes, nursery = GROWN[arm]
    return {"parent": parent, "cmem": 1, "reflexes": reflexes, "fr_rest": 1, "nursery": NURSERY if nursery else 0,
            "kind_noise": int(kind_noise)}


def grow(arm, seed, steps=None, out=None, kind_noise=False):
    d = Path(out) if out else OUT / "child"
    if (d / f"{arm}_CS_{seed}.npz").exists():
        return
    t0 = time.time()
    cchild.train(seed, d, name=arm, steps=steps, test_snaps=False, eye=EYE, clean=clean_of(arm, kind_noise))
    (d / f"growlog_{arm}_{seed}.json").write_text(json.dumps({"arm": arm, "seed": seed, "clean": clean_of(arm),
                                                              "seconds": round(time.time() - t0), "machine": host()}))


def untrained(seed):
    """RANDOM: the seed's starting brain, as cchild.train builds it before the first step (MoveVIN's numbers)."""
    cchild.v28.configure("BEST", seed)
    net0 = cchild.B.DriveVIN(seed, fixed_map=False)
    return MoveVIN6.from5({k: net0.p[k].copy() for k in cchild.MV_KEYS})


def load5(path):
    with np.load(path) as z:
        return MoveVIN6.from5({k: z[k].copy() for k in z.files})


def adult_for(net, seed):
    v228.configure("NOW-S", seed, False)          # the adult engine's world; no sickness, no new foods below
    v228.SICK.update(on=False, new=False)
    return adultcore.Adult(net, "NOW", v228.SICK["D"], v228.SICK["H"], np.random.default_rng(0),
                           np.random.default_rng(1), 0, False)


def derangement(land, codes):
    """One fixed permutation for this life over the land's colours and "no colour" (0), none left in place."""
    ks = [0] + [int(c) for c in codes]
    g = np.random.default_rng([land, 34])
    while True:
        q = g.permutation(len(ks))
        if all(q[i] != i for i in range(len(ks))):
            break
    perm = list(range(8))
    for i, k in enumerate(ks):
        perm[k] = ks[q[i]]
    return perm


def body_set(A, body, kind_noise=False):
    """OLD: the 3 x 3 view, the reflexes, the kind memory; EYE: the eye, the reflexes, the kind memory; EYE-NOREFLEX:
    EYE's body with the walking reflexes off; ("CMEM", reflexes): the eye and the colour memory."""
    if body == "OLD":
        A.set_eye("VIEW", measure=True)
        A.set_clean(0, True, kind_noise)
    elif body in ("EYE", "EYE-NOREFLEX"):
        A.set_eye("RING", EYE[1], EYE[2])
        A.set_clean(0, body == "EYE", kind_noise)
    else:
        A.set_eye("RING", EYE[1], EYE[2])
        A.set_clean(1, bool(body[1]), kind_noise)


def test_brain(net, seed, body, shuffle=False, kind_noise=False, lands=None):
    """Each life: survival and the measures (nothing learns)."""
    A = adult_for(net, seed)
    body_set(A, body, kind_noise)
    out = {}
    for name, ls_list in (lands or (("fresh", FRESH), ("test", TESTL))):
        lives = []
        for ls in ls_list:
            A.start(W.World(W.make_land(ls), R3.regrowth()), sick_on=False)
            A.set_pshuf(derangement(ls, A._keep[4]) if shuffle else None)
            A.set_rng(np.random.default_rng(ls))
            r = A.test_life()
            r.update(A.v230d_stats())
            r.update(A.v230e_stats()[0])
            r.update(A.eye_stats())
            r["land"] = ls
            lives.append(r)
        out[name] = lives
    return out


def brains(arm, seed):
    """(name, brain path or None for RANDOM, body, shuffle) for every test of this arm's brain."""
    c = OUT / "child"
    if arm == "OLD":
        return [("OLD_CS", S5 / f"C_CS_{seed}.npz", "OLD", False)]
    if arm == "EYE":
        p = V233 / f"EYE_CS_{seed}.npz"
        return [("EYE_CS", p, "EYE", False), ("EYE_NOREFLEX_CS", p, "EYE-NOREFLEX", False)]
    if arm == "RANDOM":
        return [("RANDOM", None, ("CMEM", 0), False)]
    refl = GROWN[arm][1]
    js = [(f"{arm}_CS", c / f"{arm}_CS_{seed}.npz", ("CMEM", refl), False),
          (f"{arm}_final", c / f"{arm}_{seed}.npz", ("CMEM", refl), False)]
    if arm in ("BOTH", "NOPARENT"):
        js.append((f"{arm}_NOREFLEX_CS", c / f"{arm}_CS_{seed}.npz", ("CMEM", 0), False))
    if arm == "CLEAN":
        js.append(("CLEAN_SHUF_CS", c / f"CLEAN_CS_{seed}.npz", ("CMEM", 0), True))
    return js


def test(arm, seed):
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    for name, path, body, shuf in brains(arm, seed):
        f = d / f"{name}_{seed}.json"
        if f.exists():
            continue
        net = untrained(seed) if path is None else load5(path)
        res = test_brain(net, seed, body, shuffle=shuf)
        f.write_text(json.dumps({"name": name, "seed": seed, "body": body, "shuffle": shuf, **res,
                                 "machine": host(), "engine": "C++"}))
        print("test", name, seed, flush=True)


def job(arm, seed):
    if arm in GROWN:
        grow(arm, seed)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


def pilot(seed, steps=400_000):
    """Reports only: CLEAN grown for a short childhood (seed 17), its survival on 20 lands (970001-020)."""
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    grow("CLEAN", seed, steps=steps, out=d)
    net = load5(d / f"CLEAN_{seed}.npz")
    res = test_brain(net, seed, ("CMEM", 0), lands=(("pilot", list(range(970001, 970021))),))
    lv = res["pilot"]
    rep = {"survival": float(np.mean([x["survived"] for x in lv])), "meals_per_1000": float(np.mean([x["meals_per_1000"] for x in lv])),
           "first_shelter": float(np.mean([x["first_shelter"] for x in lv])), "steps": steps, "machine": host()}
    print("CLEAN pilot", json.dumps(rep), flush=True)
    (d / f"pilot_{seed}.json").write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pilot":
        pilot(int(a[2]))
    else:
        {"grow": grow, "test": test, "job": job}[a[1]](a[2], int(a[3]))
