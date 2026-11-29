"""V2-5: a new childhood with the goal layer built in from birth (questions.md, V25-frozen; the creator's sign-off).

The childhood is the recipe that made the RMS walkers, unchanged: W3r's RM run (W3n's HR body with both reflexes, the
scripted parent copied every 4th step until 2.4M, the Y and replay parts, the kept copy CS, 4M steps), run through the
same training code (w3m.train_staged / train_net_w3m). Two things are swapped in, nothing else:
  - the world: V25World = CW2's world (things, two hands, operations, the station; CW1's consequence model live and
    reset at every birth), with V2-2's goal layer as a sixth map channel and V2-2's goal level g as a fourth level;
    the hand steps happen right after each walker move (so meals from hand steps count in that move's reward);
  - the brain: GoalVIN (V2-2's), whose new weights start at exactly 0, so every other weight starts as its RMS
    sibling's. Given a 5-channel map and 3 levels (the W3 tests), it adds an empty goal channel and g = 0.
Arms: CHILD-GOAL (the real goal place), CHILD-NOGOAL (no goal: channel empty, g = 0), CHILD-SHAM (a distance-matched
wrong place, same g). Test-only: ABLATE-ALL (CHILD-GOAL's walker, no goal) and ABLATE-PLACE (goal channel 0, g kept).

  python v25.py train ARM SEED [HOURS]           -> output/{ARM}_{SEED}.npz, {ARM}_CS_{SEED}.npz, snapshots, logs
  python v25.py test TARM SEED [COPY]            -> output/test_{TARM}_{SEED}[_{COPY}].jsonl  (CW2 test lands)
  python v25.py home ARM SEED                    -> output/H_{ARM}_{SEED}.jsonl  (V2-3's home lands, goal-less walker)
  python v25.py bp TEST ARM SEED                 -> bp_output/{TEST}_{ARM}_{SEED}.json  (the Bob Profile)
"""
from __future__ import annotations

import json
import platform
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V22"))
import v22  # noqa: E402  (V2-2's GoalVIN and Goal; CW2's chain, W3r's first)
import numpy as np  # noqa: E402
from v22 import cw2, cw1, W, w3k, R3, B, w3m  # noqa: E402

OUT, BP_OUT = HERE / "output", HERE / "bp_output"
V25_SEED = 20261206
ARMS = {"CHILD-GOAL": "real", "CHILD-NOGOAL": "none", "CHILD-SHAM": "sham"}
TEST_ARMS = {"CHILD-GOAL": ("CHILD-GOAL", "real", False), "CHILD-NOGOAL": ("CHILD-NOGOAL", "none", False),
             "CHILD-SHAM": ("CHILD-SHAM", "sham", False), "ABLATE-ALL": ("CHILD-GOAL", "none", False),
             "ABLATE-PLACE": ("CHILD-GOAL", "real", True)}
TEST_LANDS = range(990001, 990051)                 # V2-2's CW2 test lands
EXTRA_SNAPS = (1_000_000, 2_000_000, 3_000_000)    # diagnostics (questions.md, final plan 6), beside the recipe's
RUN = "RM"                                         # the recipe's run name (W3r's RM: settings, parent, kept copy)
CFG = {"seed": None, "kind": "none", "place0": False}
DIAG = {"on": False, "f": None, "walker_steps": 0, "next_row": 100_000, "net": None,
        "gsum": 0.0, "gn": 0, "wsum": 0.0, "wn": 0}
WIN_R = 50                                         # steps after a goal step over which drive reward is summed


class GoalVIN(v22.GoalVIN):
    def __init__(self, seed, fixed_map=False):
        super().__init__(seed)

    def plan(self, maps, levels):
        maps, levels = np.asarray(maps, float), np.asarray(levels, float)
        if maps.shape[1] == B.C:                                   # a W3 world: no goal channel, g = 0
            maps = np.concatenate([maps, np.zeros((maps.shape[0], 1) + maps.shape[2:])], 1)
        if levels.shape[1] == 3:
            levels = np.concatenate([levels, np.zeros((levels.shape[0], 1))], 1)
        return super().plan(maps, levels)

    def backprop(self, fw, rows, dl, dv):
        g = super().backprop(fw, rows, dl, dv)
        if DIAG["on"]:
            DIAG["net"] = self
            DIAG["gsum"] += float(np.sqrt(sum(float((g[k] ** 2).sum()) for k in v22.NEW)))
            DIAG["gn"] += 1
        return g


class V25World(cw2.CW2World):
    def __init__(self, land, R):
        super().__init__(land, R)
        ls = int(land["seed"])
        self.model = cw2.Model(self.K, np.random.default_rng([cw1.CW1_SEED, CFG["seed"], ls]))
        self.goal = v22.Goal(CFG["kind"], True, np.random.default_rng([V25_SEED, CFG["seed"], ls]))
        self._goal_t = None
        self.d = {"land": ls, "walker_steps": 0, "hand_acts": 0, "hungry_steps": 0, "goal_steps_fed": 0,
                  "goal_steps_hungry": 0, "toward_fed": 0, "toward_hungry": 0}
        self.rews, self.gflags = [], []
        if DIAG["on"]:
            flush_life()
            DIAG["world"] = self

    def decide_goal(self):
        if self._goal_t == self.t:
            return
        h, u = self.held(), self.underfoot()
        self.model.feel(u, self.pos)
        self.goal.update(self, self.model, h, u)
        self._goal_t = self.t

    def obs_map(self):
        m = super().obs_map()
        self.decide_goal()
        lay = np.zeros((W.N, W.N)) if CFG["place0"] else self.goal.layer()
        return np.concatenate([m, lay[None]], 0)

    def step(self, a):
        self.decide_goal()
        d0, pos0, band = self.drive(), self.pos, None
        if self.goal.cell is not None:
            band = "fed" if self.E >= 150 else "hungry"
            self.d[f"goal_steps_{band}"] += 1
            cell = self.goal.cell
            dist0 = abs(pos0[0] - cell[0]) + abs(pos0[1] - cell[1])
        self.d["hungry_steps"] += self.E < 150
        out = super().step(a)
        if band is not None:
            self.d[f"toward_{band}"] += abs(self.pos[0] - cell[0]) + abs(self.pos[1] - cell[1]) < dist0
        while not self.done():                                     # the hand steps between this move and the next
            h, u = self.held(), self.underfoot()
            self.model.feel(u, self.pos)
            if not (self.moment() and self.above_floor()):
                break
            v, _ = self.model.choose(h, u)
            if v == cw1.PASS:
                break
            h2, gain, _ = self.hand_step(v)
            self.model.learn(h, u, v, h2, gain)
            self.d["hand_acts"] += 1
        self.d["walker_steps"] += 1
        self.rews.append(10.0 * (d0 - self.drive()))
        self.gflags.append(band)
        if DIAG["on"]:
            DIAG["walker_steps"] += 1
            if DIAG["walker_steps"] >= DIAG["next_row"]:
                weight_row()
        return out

    def measures(self):
        r = np.asarray(self.rews)
        after = {"fed": [], "hungry": []}
        for t, b in enumerate(self.gflags):
            if b is not None:
                after[b].append(float(r[t:t + WIN_R].sum()))
        return {**self.d, "lifespan": self.t, "dead": bool(self.dead), "chains": self.stats["chains"],
                "joins": self.stats["joins"], "first_join": self.stats["first_join"], "goal_starts": self.goal.starts,
                "rew_after_goal_fed": float(np.mean(after["fed"])) if after["fed"] else None,
                "rew_after_goal_hungry": float(np.mean(after["hungry"])) if after["hungry"] else None,
                "n_goal_fed": len(after["fed"]), "n_goal_hungry": len(after["hungry"])}


def flush_life():
    w = DIAG.get("world")
    if w is not None and DIAG["f"] is not None:
        DIAG["f"].write(json.dumps(w.measures(), default=float) + "\n")
        DIAG["f"].flush()
    DIAG["world"] = None


def weight_row():
    net = DIAG["net"]
    row = {"walker_steps": DIAG["walker_steps"],
           "goal_weight_norm": None if net is None else float(np.sqrt(sum(float((net.p[k] ** 2).sum()) for k in v22.NEW))),
           "goal_grad_mean": DIAG["gsum"] / DIAG["gn"] if DIAG["gn"] else None, "updates": DIAG["gn"]}
    with open(DIAG["rows_path"], "a") as f:
        f.write(json.dumps(row) + "\n")
    DIAG.update(gsum=0.0, gn=0, next_row=DIAG["next_row"] + 100_000)


_levels0 = R3.levels


def levels(w, kind):
    lev = _levels0(w, kind)
    if isinstance(w, V25World):
        w.decide_goal()
        return tuple(lev) + (w.goal.g,)
    return lev


def machine():
    return {"platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__,
            "node": platform.node()}


def configure(kind, seed, place0=False, things=True):
    w3k.OUT = w3m.OUT = OUT                    # before the recipe's configure, which points W3b/W3i's files at w3k.OUT
    cw2.configure("GUIDE-REFLEX", seed)        # W3r's RM (HR body, both reflexes, the meaning table), CW1's things,
    W.World = V25World                         # the station; then our world on top
    cw1.CFG["things"] = things
    cw2.CFG["station"] = things
    CFG.update(seed=seed, kind=kind, place0=place0)
    R3.levels = levels


def train(arm, seed, hours=999.0, name=None, snapshot_at=None, things=True, steps=None):
    """The recipe's staged training under our world and brain; resumable (the recipe's checkpoints)."""
    name = name or arm
    OUT.mkdir(exist_ok=True)
    configure(ARMS[arm], seed, things=things)
    B.DriveVIN = GoalVIN                       # every brain the recipe makes is a GoalVIN (new weights 0)
    if steps is not None:
        w3k.RUNS[RUN] = dict(w3k.RUNS[RUN], steps=steps)
    snaps = tuple(sorted(set(w3k.snaps(RUN)) | set(EXTRA_SNAPS))) if snapshot_at is None else snapshot_at
    DIAG.update(on=True, rows_path=OUT / f"weights_{name}_{seed}.jsonl")
    done_lives = OUT / f"lives_{name}_{seed}.jsonl"
    DIAG["f"] = open(done_lives, "a")
    ck = OUT / f"{name}_{seed}.ckpt.pkl"
    if ck.exists():                                 # resume: the step counter of the diagnostics from the checkpoint
        import pickle
        st = pickle.loads(ck.read_bytes())
        DIAG["walker_steps"] = st["total"]
        DIAG["next_row"] = (st["total"] // 100_000 + 1) * 100_000

    def quiet_tests(*a, **k):                       # the recipe's snapshot tests are not childhood: no diagnostics
        DIAG["on"] = False
        try:
            return _test_all(*a, **k)
        finally:
            DIAG["on"] = True
    _test_all = w3k.w3i.test_all
    w3k.w3i.test_all = quiet_tests
    try:
        finished = w3m.train_staged(RUN, seed, hours, name=name, snapshot_at=snaps)
    finally:
        flush_life()
        DIAG["f"].close()
        w3k.w3i.test_all = _test_all
    if finished:
        for src, dst in ((f"{name}_CS_{seed}", f"old_{name}_CS_{seed}"),):
            with np.load(OUT / f"{src}.npz") as z:
                np.savez(OUT / f"{dst}.npz", **{k: z[k] for k in z.files if k not in v22.NEW})
        (OUT / f"machine_{name}_{seed}.json").write_text(json.dumps(machine()))
        print("trained", name, seed, flush=True)
    return finished


def load_goalvin(path, seed):
    net = GoalVIN(seed)
    with np.load(path) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    return net


def test(tarm, seed, copy="CS"):
    """CW2 test lives (V2-2's lands), the same world and step order as the childhood."""
    src, kind, place0 = TEST_ARMS[tarm]
    configure(kind, seed, place0=place0)
    f_net = OUT / {"CS": f"{src}_CS_{seed}.npz", "end": f"{src}_{seed}.npz"}.get(copy, f"{src}_{seed}_{copy}.npz")
    net = load_goalvin(f_net, seed)
    tag = "" if copy == "CS" else f"_{copy}"
    path = OUT / f"test_{tarm}_{seed}{tag}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in TEST_LANDS:
            if ls in done:
                continue
            rng, rfx = np.random.default_rng(ls), w3m.Reflex()
            w = V25World(W.make_land(ls), R3.regrowth())
            while not w.done():
                a, _, _ = net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)
                w.step(rfx.act(w, a))
            m = {**w.measures(), "survived": bool(not w.dead), "arm": tarm, "seed": seed, "copy": copy,
                 "machine": machine()}
            f.write(json.dumps(m, default=float) + "\n")
            f.flush()
    print("tested", tarm, seed, copy, flush=True)


def home(arm, seed):
    """V2-3's home test lands (910001-050) for the goal-less walker (the kept copy's old parameters), as RMS's H."""
    sys.path.insert(0, str(HERE.parent / "V23"))
    import v23
    net = w3k.load_npz(OUT / f"old_{arm}_CS_{seed}.npz", seed)
    path = OUT / f"H_{arm}_{seed}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in v23.HOME_TEST:
            if ls in done:
                continue
            m = v23.life(net, seed, ls, "A")
            m.update({"land": ls, "arm": arm, "seed": seed, "world": "A", "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("home", arm, seed, flush=True)


def bob_profile(test_name, arm, seed):
    """The Bob Profile of the goal-less walker, exactly as V2-3/V2-4 ran it (W3r's bp_w3r battery)."""
    sys.path.insert(0, str(HERE.parents[1] / "workbench" / "W3r"))
    sys.argv = ["bp_w3r.py", test_name, "RM", str(seed)]
    import bp_w3r
    import w3r
    T = bp_w3r.T

    def load_brain(_arm, s):
        w3r.configure("RM", s)
        return w3k.load_npz(OUT / f"old_{arm}_CS_{s}.npz", s)
    T.load_brain = bp_w3r.load_brain = load_brain
    T.OUT = BP_OUT
    BP_OUT.mkdir(exist_ok=True)
    agent = load_brain("RM", seed)
    prev = T.body(test_name not in T.BARE)
    res = T.TESTS[test_name](agent, T.R3.regrowth())
    T.body(prev[0] == "walk")
    res.update(test=test_name, agent=f"{arm}_{seed}")
    (BP_OUT / f"{test_name}_{arm}_{seed}.json").write_text(json.dumps(res, indent=1))
    print("bp", test_name, arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        train(a[2], int(a[3]), float(a[4]) if len(a) > 4 else 999.0)
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4] if len(a) > 4 else "CS")
    elif a[1] == "home":
        home(a[2], int(a[3]))
    elif a[1] == "bp":
        bob_profile(a[2], a[3], int(a[4]))
