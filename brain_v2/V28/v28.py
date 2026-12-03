"""V2-8: Bob from his best parts (questions.md, V28-frozen; amendment.md A1, before data).

BEST   = W3r's RM recipe exactly (W3n's HR body, the parent until 2.4M, the replay, the kept copies, 4M steps; W3r's
         world: colours dealt anew on every land, the meaning table) with one change: the brain is W3p's MBb (MoveVIN,
         its "can I enter here?" filter learning from balanced bump lessons while training).
NOBUMP = the same with MoveVIN and no bump lessons (W3p's MV in W3r's world).
The run is configured as W3r's "RM" (so every setting and random stream of the recipe is RM's); only the brain class
and, for BEST, the world's bump lessons differ. Files are named by the arm.
  python v28.py train ARM SEED [HOURS]     -> output/{ARM}_{SEED}.npz, {ARM}_CS_{SEED}.npz, logs (resumable)
  python v28.py test AGENT SEED            -> output/tests/RMW_{AGENT}_{SEED}.json  (V2-7's battery; AGENT in
                                              BEST, BESTs (surprise rule on), NOBUMP)
  python v28.py job ARM SEED               train, then the tests of that arm (BEST: BEST and BESTs)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "workbench" / "W3r"))
sys.path.insert(0, str(MIND / "workbench" / "W3p"))
import w3r  # noqa: E402  (W3r's chain: the numerical settings before numpy loads)
import w3p  # noqa: E402  (W3p's bump lessons; wraps the training so lessons run only while training)
import brain_mv  # noqa: E402
import numpy as np  # noqa: E402
from w3r import w3k, w3m, w3n, w3o, W  # noqa: E402

B = w3k.B
OUT = HERE / "output"
DRIVE = B.DriveVIN
ARMS = ("BEST", "NOBUMP", "ZERO")              # ZERO: DriveVIN, no bumps (the checks' reproduction of RM)


def make_bump_world(base):
    """W3p's BumpWorld lesson rule on any world class: each attempted move while training is a lesson for the filter
    (the 3 x 3 memory patch around the place it tried, as its map showed it before the step; did it get there?)."""
    class BumpMeaning(base):
        def step(self, a):
            L = w3p.LEARN
            if not (L["on"] and L["net"] is not None and a != 4):
                return super().step(a)
            dx, dy = W.MOVES[a]
            tx, ty = self.pos[0] + dx, self.pos[1] + dy
            mp = np.pad(self.obs_map(), ((0, 0), (1, 1), (1, 1)))
            row = mp[:, ty:ty + 3, tx:tx + 3].reshape(-1)
            before = self.pos
            out = super().step(a)
            L["rows"].append(row)
            L["ys"].append(1.0 if self.pos != before else 0.0)
            if len(L["ys"]) >= w3p.BUMP_BATCH:
                w3p.bump_update(L["net"], np.asarray(L["rows"]), np.asarray(L["ys"]), L["balanced"])
                L["rows"], L["ys"] = [], []
                L["steps"] += 1
            return out
    return BumpMeaning


BumpMeaningWorld = make_bump_world(w3r.MeaningWorld)


def set_out(out):
    w3k.OUT = w3m.OUT = w3n.OUT = w3o.OUT = w3r.OUT = out


def configure(arm, seed):
    """W3r's RM, then the brain (and for BEST the world's bump lessons)."""
    w3r.configure("RM", seed)
    w3p.LEARN.update(net=None, rows=[], ys=[], balanced=False)
    if arm == "BEST":
        B.DriveVIN = w3p.BumpVIN
        w3p.LEARN["balanced"] = True
        W.World = BumpMeaningWorld
    elif arm == "NOBUMP":
        B.DriveVIN = brain_mv.MoveVIN
    else:
        B.DriveVIN = DRIVE


def train(arm, seed, hours=999.0):
    assert arm in ARMS
    set_out(OUT)
    OUT.mkdir(exist_ok=True)
    if not w3k.right_machine():
        return False
    configure(arm, seed)
    w3k.machine(arm, seed)
    done = w3m.train_staged("RM", seed, hours, name=arm)
    print("trained" if done else "paused", arm, seed, flush=True)
    return done


def load_moving(arm, seed):
    B.DriveVIN = brain_mv.MoveVIN
    try:
        return w3k.load_npz(OUT / f"{arm}_CS_{seed}.npz", seed)
    finally:
        B.DriveVIN = DRIVE


def test(agent, seed):
    """V2-7's battery (v27.py, unchanged) on a V2-8 kept copy, in W3r's world (RMW)."""
    sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
    import v27
    B.DriveVIN = DRIVE                     # a job trains first, which leaves the arm's brain class installed
    v27.OUT = OUT / "tests"
    src = {"BEST": "BEST", "BESTs": "BEST", "NOBUMP": "NOBUMP"}[agent]
    orig_setup = v27.setup

    def setup(family, ag, s):
        orig_setup(family, "RMs" if agent == "BESTs" else "RM", s)     # the world, the table mode, the reflexes
        v27.G["agent"] = agent
        v27.G["net"] = load_moving(src, s)
    v27.setup = setup
    try:
        v27.run("RMW", agent, seed)
    finally:
        v27.setup = orig_setup
    filter_gap(src, seed, v27)


def filter_gap(arm, seed, v27):
    """W3p's mechanism measure: the filter's "can I enter here?" at walls and at open places, memory fully known, on the
    50 test lands (with W3r's probe history in the colour table)."""
    import json
    path = OUT / "tests" / f"FILTER_{arm}_{seed}.json"
    if path.exists():
        return
    v27.setup("RMW", "RM", seed)
    net = load_moving(arm, seed)
    pw, po = [], []
    for ls in v27.T.TEST_LANDS:
        w = v27.known(ls)
        c = B.cols(w.obs_map()[None])
        pas = brain_mv.sig(c @ net.p["Wp"].reshape(-1) + net.p["bp"][0]).reshape(W.N, W.N)
        pw.append(float(pas[w.walls].mean()))
        po.append(float(pas[~w.walls].mean()))
    path.write_text(json.dumps({"walls": float(np.mean(pw)), "open": float(np.mean(po)),
                                "gap": float(np.mean(po) - np.mean(pw))}))


def job(arm, seed):
    if not train(arm, seed):
        return
    for agent in (("BEST", "BESTs") if arm == "BEST" else ("NOBUMP",)):
        test(agent, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        train(a[2], int(a[3]), float(a[4]) if len(a) > 4 else 999.0)
    elif a[1] == "test":
        test(a[2], int(a[3]))
    elif a[1] == "job":
        job(a[2], int(a[3]))
