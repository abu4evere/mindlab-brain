"""V2-35: Paper 1's winter studies on the clean Bob (questions.md, V235-frozen; amendment.md).

The clean Bob (V2-34's CLEAN kept copies) learns as an adult in the C++ loop (fast/life.cpp run()) with no season sense,
the 1D eye, the colour memory and no walking reflexes, in worlds whose light fades before winter (W) or at random (U).
  python v235.py train ARM SEED WORLD       -> output/net/{ARM}-{WORLD}_{SEED}.npz (+ snapshots, trainlog)
  python v235.py test ARM SEED WORLD TEST   -> output/test/{ARM}-{WORLD}_{SEED}_{TEST}.json   (TEST in W, U, DO, WO)
  python v235.py job ARM SEED WORLD         train (unless FROZEN), then every test of that brain
ARM in FROZEN, FREE, LONG, PREDICT, FELT, FELT-BODY; WORLD in W, U (FROZEN: W only, tested everywhere).
"""
from __future__ import annotations

import json
import socket
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "fast"))
sys.path.insert(0, str(MIND / "brain_v2" / "V215"))
import v215  # noqa: E402  (the seasons' world chain: W3r's RM home with the calendar on top)
from v215 import W, R3  # noqa: E402
import brain_mv  # noqa: E402
import lifecore  # noqa: E402

lib = lifecore.lib
OUT = HERE / "output"
CLEAN = MIND / "brain_v2" / "V234" / "output" / "child"
TAUS, SCALE = (30.0, 100.0), 1.0 / np.sqrt(2.0)      # amendment A2: two traces scaled by 1/sqrt(2), as V2-23's 1/sqrt(3)
SNAPS = (250_000, 500_000, 750_000)
ARMS = ("FROZEN", "FREE", "LONG", "PREDICT", "FELT", "FELT-BODY")
TESTS = {"W": ("W", None, range(996001, 996051)), "U": ("U", None, range(995001, 995051)),
         "DO": ("W", "WO_FADE", range(996001, 996051)), "WO": ("W", "WO", range(996001, 996051))}
L_WINTER = {"L": None}                                # set from the gates' result (output/gates/L.json)
AUT = v215.AUT


def host():
    try:
        return socket.gethostname()
    except OSError:
        return "?"


# ---------------------------------------------------------------- the calendar (amended into v215.schedule)
def schedule(ls, world, L, probe=None):
    """(fade starts, winter starts). The winters exactly as V2-15's; W: a fade over the 200 steps before each winter;
    U: two fades whose starts are drawn independently of the winters, uniformly over the life, overlaps allowed.
    DO (probe "WO_FADE"): W's fades, no winters. WO: winters, no fades. Winters are dark in every world (life.cpp)."""
    rng = np.random.default_rng([v215.V215_SEED, int(ls), 1])
    w1 = int(rng.integers(300, 1301))
    w2 = int(rng.integers(w1 + L + 400, W.LIFE - L - 50 + 1))
    wins = [w1, w2]
    if world == "W":
        auts = [w1 - AUT, w2 - AUT]
    else:
        r2 = np.random.default_rng([v215.V215_SEED, int(ls), 35])
        auts = sorted(int(r2.integers(0, W.LIFE - AUT + 1)) for _ in range(2))
    if probe == "WO_FADE":
        wins = []
    elif probe == "WO":
        auts = []
    return auts, wins


v215.schedule = schedule                              # Seasons.__init__ looks it up at call time


def configure(seed, world, probe=None, bumps=False):
    if L_WINTER["L"] is None:
        L_WINTER["L"] = json.loads((OUT / "gates" / "L.json").read_text())["L"]
    v215.SEASON["L"] = int(L_WINTER["L"])
    v215.configure(seed, world, probe, bumps=bumps)


# ---------------------------------------------------------------- the brain and its body
def clean_net(seed, arm):
    """CLEAN's kept copy as a MoveVINA (W_a for the fourth level: 0, or PREDICT's copy of the hunger filter)."""
    net = brain_mv.MoveVIN.__new__(brain_mv.MoveVIN)
    with np.load(CLEAN / f"CLEAN_CS_{seed}.npz") as z:
        net.p = {k: z[k].copy() for k in z.files}
    net.fixed_map, net.frozen = False, set()
    na = v215.with_season(net)
    if arm == "PREDICT":
        na.p["Wa"] = na.p["Ws"].copy()
    return na


def flags(arm):
    """(mem_learn, hurts, predict, eye_in, gamma_l)."""
    return {"FROZEN": (False, False, 0, 1, 0.97), "FREE": (False, False, 0, 1, 0.97), "LONG": (False, False, 0, 1, 0.995),
            "PREDICT": (True, False, 1, 1, 0.97), "FELT": (True, True, 0, 1, 0.97),
            "FELT-BODY": (True, True, 0, 0, 0.97)}[arm]


def trainer(net, arm, rng, steps, learn=True, mem_w=None, vbar=0.0, snaps=()):
    mem_learn, hurts, predict, eye_in, gamma_l = flags(arm)
    tr = lifecore.Trainer(net, np.zeros(6 + 5 * len(TAUS)), 0.0, TAUS, SCALE, rng, steps, snaps=snaps,
                          mem_learn=mem_learn and learn, hurts=hurts, bumps=learn)
    lib.tr_set_eye(tr.h, 1, 32, 5.0)
    lib.tr_set_clean(tr.h, 1, 0, 0, 0, 0)            # colour memory, no walking reflexes (no parent in adulthood)
    lib.tr_set_v235(tr.h, 1, eye_in, predict, 1, gamma_l)
    tr.nx = 7 + 6 * len(TAUS)
    if mem_w is not None:
        mw = np.ascontiguousarray(mem_w, float)
        lib.tr_set_mem(tr.h, mw.ctypes.data, float(vbar), -1)
    return tr


def train(arm, seed, world, steps=1_000_000):
    d = OUT / "net"
    d.mkdir(parents=True, exist_ok=True)
    tag = f"{arm}-{world}"
    if (d / f"{tag}_{seed}.npz").exists():
        return
    net = clean_net(seed, arm)
    p0 = {k: x.copy() for k, x in net.p.items()}
    configure(seed, world, bumps=True)
    rng = np.random.default_rng([35, seed, ARMS.index(arm), 0 if world == "W" else 1])
    tr = trainer(net, arm, rng, steps, snaps=SNAPS)
    log, t0, next_log, life, total = [], time.time(), 100_000, 0, 0
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v215.TRAIN_LIVES + 1000 * seed + life), R3.regrowth())
        tr.start(pw)
        while tr.run() == 1:
            mw, info, _ = tr.get(net)
            np.savez(d / f"{tag}_{seed}_{int(info[1]) // 1000}k.npz", **net.p, mem_w=mw, mem_vbar=np.array(info[0]))
        mw, info, onset = tr.get(net)
        total = int(info[1])
        if total >= next_log or total >= steps:
            log.append({"step": total, "life": life, "deaths": int(info[3]),
                        "onsetE_recent": float(np.mean(onset[-50:])) if len(onset) else None,
                        "mem_w": [float(x) for x in mw], "mem_vbar": float(info[0]),
                        "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                        "seconds": round(time.time() - t0, 1)})
            next_log += 100_000
    mw, info, onset = tr.get(net)
    np.savez(d / f"{tag}_{seed}.npz", **net.p, mem_w=mw, mem_vbar=np.array(info[0]))
    (d / f"trainlog_{tag}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "machine": host(),
                                                               "engine": "c++", "L": L_WINTER["L"]}))


def load(arm, seed, world, snap=None):
    if arm == "FROZEN":
        return clean_net(seed, arm), None, 0.0
    net = clean_net(seed, arm)
    f = OUT / "net" / (f"{arm}-{world}_{seed}.npz" if snap is None else f"{arm}-{world}_{seed}_{snap}k.npz")
    with np.load(f) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
        return net, z["mem_w"].copy(), float(z["mem_vbar"])


def test(arm, seed, world, which, snap=None):
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    name = f"{arm}-{world}_{seed}_{which}" + ("" if snap is None else f"_{snap}k")
    f = d / f"{name}.json"
    if f.exists():
        return
    net, mw, vbar = load(arm, seed, world, snap)
    has_mem = flags(arm)[0]
    wworld, probe, lands = TESTS[which]
    lives = []
    for ls in lands:
        configure(seed, wworld, probe)
        tr = trainer(net, arm, np.random.default_rng(ls), 1, learn=False, mem_w=mw, vbar=vbar)
        pw = W.World(W.make_land(ls), R3.regrowth())
        tr.start(pw)
        m = tr.test_life(has_mem)
        m.update({"land": ls, "first_onset": (m["onsetE"][0] if m["onsetE"] else None)})
        lives.append(m)
    f.write_text(json.dumps({"arm": arm, "seed": seed, "world": world, "test": which, "snap": snap, "lives": lives,
                             "L": L_WINTER["L"], "machine": host(), "engine": "c++"}))


def job(arm, seed, world):
    if arm != "FROZEN":
        train(arm, seed, world)
    for which in ("W", "U", "DO", "WO"):
        test(arm, seed, world, which)
    if arm != "FROZEN":
        for snap in (250, 500, 750):
            test(arm, seed, world, "W", snap)
    print("job done", arm, seed, world, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        train(a[2], int(a[3]), a[4])
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4], a[5])
    elif a[1] == "job":
        job(a[2], int(a[3]), a[4])
