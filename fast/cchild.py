"""cchild: Bob's childhood (BEST's recipe, V2-8: W3r's RM run with MoveVIN and balanced bump lessons) in C++ (step 5).

Each training life runs in C++ (`tr_run_child`: the brain's draws, the reflexes, the parent's copy steps, the world with
its bump lessons, the A2C updates, Y and FR with the replay); between lives, Python does what W3k's loop does there:
builds the next land, keeps the copies (CS, CY: `w3k.life_hook`, unchanged) and takes the snapshots.

    import cchild; cchild.train(seed, out)       -> out/{name}_{seed}.npz, {name}_CS_{seed}.npz, ... as w3k.train_staged
"""
from __future__ import annotations

import json
import sys
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
sys.path.insert(0, str(MIND / "brain_v2" / "V215"))
import v28  # noqa: E402  (W3r's chain first)
from v28 import w3k, W, B  # noqa: E402
import v215  # noqa: E402
import numpy as np  # noqa: E402
import lifecore  # noqa: E402

R3 = w3k.R3
lib = lifecore.lib
lib.tr_child_setup.argtypes = [lifecore._P, lifecore._LL, lifecore._I, lifecore._I, lifecore._P]
lib.tr_run_child.argtypes = [lifecore._P]
lib.tr_run_child.restype = lifecore._I
lib.tr_child_info.argtypes = [lifecore._P, lifecore._P, lifecore._P]
MV_KEYS = ("W0", "br", "Ws", "Wf", "Wc", "Wp", "bp", "g", "lb", "bo", "wv", "bv")


class _Net:
    """What w3k.life_hook reads: the brain's numbers in MoveVIN's shapes."""
    def __init__(self, p):
        self.p = p


def params_dict(flat, shapes):
    out, o = {}, 0
    for k in lifecore.P_KEYS:
        n = int(np.prod(shapes[k]))
        if k in shapes and k in MV_KEYS:
            out[k] = flat[o:o + n].reshape(shapes[k]).copy()
        o += n
    return out


def train(seed, out, name="BEST", steps=None, fade=None, snaps=None, test_snaps=True, log_every=20, eye=None,
          clean=None):
    """BEST's childhood for one seed. Returns the final numbers (MoveVIN's dict)."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    v28.set_out(out)
    v28.configure("BEST", seed)
    a = w3k.RUNS["RM"]
    steps = steps or a["steps"]
    fade = fade or a["fade"]
    w3k.CFG.update(fade=fade, steps=steps)
    snaps = w3k.snaps("RM") if snaps is None else snaps
    net0 = B.DriveVIN(seed, fixed_map=False)                    # BumpVIN: BEST's start
    shapes = {k: v.shape for k, v in net0.p.items()}
    shapes["Wa"] = (1, 5, 3, 3)
    netA = v215.with_season(net0)                               # Wa = 0 and a season sense of 0: the same brain
    rng = np.random.default_rng(10_000 + seed)
    rrng = lifecore.state_in(np.random.default_rng([seed, 21]))
    tr = lifecore.Trainer(netA, np.zeros(11), 0.0, (100.0,), 1.0, rng, steps, mem_learn=False, hurts=False, bumps=True)
    # V2-34: clean = dict(parent, cmem, reflexes, fr_rest, nursery, kind_noise); without the parent the C++ fade is 0
    # (no copy steps) while the kept copy's window still opens at the old fade (w3k.CFG["fade"] + CS_START)
    parent = True if clean is None else bool(clean.get("parent", True))
    lib.tr_child_setup(tr.h, int(fade) if parent else 0, 1, 1, rrng.ctypes.data)
    if clean is not None:
        lib.tr_set_clean(tr.h, int(clean.get("cmem", 0)), int(clean.get("reflexes", 1)), int(clean.get("fr_rest", 0)),
                         int(clean.get("nursery", 0)), int(clean.get("kind_noise", 0)))
    if eye is not None:                          # V2-33: (mode 1 the ring / 2 blind, receptors, fog)
        lib.tr_set_eye(tr.h, int(eye[0]), int(eye[1]), float(eye[2]))
    R = R3.regrowth()
    state = {"lives_log": []}
    life = lives = survived = 0
    pending = sorted(snaps)
    t0 = time.time()
    info7 = np.zeros(7)
    with open(out / f"{name}_{seed}.log", "a") as log:
        total = 0
        while total < steps:
            life += 1
            pw = W.World(W.make_land(W.train_seed(seed, life)), R)
            pw.auts, pw.wins, pw.L = [], [], 0
            tr.start(pw)
            lib.tr_run_child(tr.h)
            p = np.empty(281)
            mw, inf, st = np.empty(11), np.empty(11), np.empty(6, np.uint64)
            on = np.empty(max(1, lib.tr_onset_count(tr.h)))
            lib.tr_get(tr.h, p.ctypes.data, mw.ctypes.data, inf.ctypes.data, st.ctypes.data, on.ctypes.data)
            total, t, dead = int(inf[1]), int(inf[6]), bool(inf[10])
            lib.tr_child_info(tr.h, info7.ctypes.data, rrng.ctypes.data)
            lives += 1
            survived += int(t >= W.LIFE and not dead)
            pdict = params_dict(p, shapes)
            w3k.life_hook(_Net(pdict), state, total, t)
            state["lives_log"].append({"life": life, "t": t, "events": int(info7[3]), "replays": int(info7[4]),
                                       "mean_w": (info7[5] / info7[3]) if info7[3] else 0.0})
            if life % log_every == 0:
                print(f"RM {seed} step {total} lives {lives} survived {survived} last t {t} "
                      f"{time.time() - t0:.0f}s", file=log, flush=True)
            while pending and total >= pending[0]:
                tag = w3k.tag_of(name, seed, pending[0])
                np.savez(out / f"{tag}.npz", **pdict)
                if test_snaps:
                    import bobcore
                    import brain_mv
                    bobcore.install(brain_mv.MoveVIN)
                    tn = B.DriveVIN(seed, fixed_map=False)
                    for k in tn.p:
                        tn.p[k] = pdict[k].copy()
                    w3k.w3i.test_all(tn, tag, W.TEST_SEEDS)
                print(f"snapshot {tag} at step {total}", file=log, flush=True)
                pending.pop(0)
        upd = {"ac": int(tr.get()[1][2]), "copy": int(info7[0]), "y": int(info7[1]), "replay": int(info7[2])}
        print(f"done {name} {seed} steps {total} lives {lives} survived {survived} {time.time() - t0:.0f}s "
              f"updates {upd}", file=log, flush=True)
    np.savez(out / f"{name}_{seed}.npz", **pdict)
    np.savez(out / f"{name}_CS_{seed}.npz", **(state.get("cs_p") or pdict))
    np.savez(out / f"{name}_CY_{seed}.npz", **(state.get("cy_p") or pdict))
    meta = {k: state.get(k) for k in ("cs_step", "cs_best", "cy_at")}
    meta.update(cy_step=w3k.CFG["cy_step"], updates=upd, engine="C++ (fast/life.cpp, step 5)")
    (out / f"{name}_{seed}_meta.json").write_text(json.dumps(meta))
    (out / f"{name}_{seed}_lives.json").write_text(json.dumps({"lives": state["lives_log"], "updates": upd}))
    return pdict
