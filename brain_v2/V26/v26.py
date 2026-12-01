"""V2-6: can Bob learn to use a signal? (questions.md, V26-frozen; the creator's sign-off 1 Dec 2026)

V2-2's code (v22.py), as close as possible: GoalVIN on each RMS walker (the old walker exactly, plus the goal channel
as a sixth map layer and the goal level g, new weights 0), adult fine-tuning with W3's actor-critic and the drive
reward unchanged, CW2's world, hand steps by CW1's consequence model, no carry reflex. Two things are new:
  - flash food (FlashWorld): every 100-200 steps (150 +- 50, uniform, from the last appearance; the first from birth)
    one meal (the normal +30) appears on a random open cell 8-14 shortest-path steps from Bob (not a wall, a food
    cell, the shelter, the station, a thing spot, a dropped thing or Bob's own cell). It is ordinary food in the
    world's truth, so Bob sees it only when it is in his 3 x 3 view, and his map memory and meaning table treat it as
    any food. It lasts FLASH["last"] steps or until eaten (one meal; it never regrows), then is gone. Its own random
    stream (V26_SEED, seed, land): the walker's stream is untouched. A sham cell is drawn with every flash (every arm,
    so the stream is the same): an open cell at the same path distance from Bob (the nearest distance if none),
    never a food cell or the flash's cell.
  - the hunger reflex (W3n's Body) starts at energy 20 instead of 80, for every arm, in training and test.
Arms (what the walker's input shows while a flash exists; nothing otherwise):
  SIGNAL     the goal channel marks the flash's cell, g = 1
  SHAM       the goal channel marks the sham cell, g = 1 (the flash itself unmarked)
  NO-SIGNAL  channel empty, g = 0
  FOODMARK   channel empty, g = 0; the flash's cell is marked as food in the food channel of the map fed to the
             planner (the walker's food input; the world's memory and the reflexes untouched), as CW2's GUIDE-MAP
  SIGNAL-OFF (test only) SIGNAL's walker with the channel empty and g = 0
  python v26.py train ARM SEED STEPS [TAG]     -> output/net_{ARM}_{SEED}.npz, snapshots, trainlog
  python v26.py test TARM SEED [test|unseen] [end|250k|500k]  -> output/{lands}_{TARM}_{SEED}[_{copy}].jsonl
  python v26.py pilot SEED                     -> output_pilot/pilot_FOODMARK_{SEED}.jsonl (RMS walker, calibration lands)
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V22"))
import v22  # noqa: E402  (V2-2's GoalVIN; CW2's chain, W3r's first)
import numpy as np  # noqa: E402
from v22 import cw2, cw1, W, R3, B, w3m  # noqa: E402

w3n = cw1.w3r.w3n
OUT = HERE / "output"
V26_SEED = 20261201
TEST_LANDS, UNSEEN_LANDS = v22.TEST_LANDS, v22.UNSEEN_LANDS
CAL_LANDS = range(800001, 800021)                  # W3's calibration lands (the pilot only)
ARMS = {"SIGNAL": "signal", "SHAM": "sham", "NO-SIGNAL": "none", "FOODMARK": "foodmark"}
TEST_ARMS = {"SIGNAL": ("SIGNAL", "signal"), "SHAM": ("SHAM", "sham"), "NO-SIGNAL": ("NO-SIGNAL", "none"),
             "FOODMARK": ("FOODMARK", "foodmark"), "SIGNAL-OFF": ("SIGNAL", "none")}
FLASH = {"on": True, "gap": (100, 200), "dist": (8, 14), "last": 60}
BODY = {"h_line": 20.0}
CFG = {"seed": None}
CKPT_EVERY = 100_000
SNAPS = (250_000, 500_000)                         # a snapshot equals a run stopped there


class FlashWorld(cw2.CW2World):
    def __init__(self, land, R):
        self.fs, self.flash = None, None             # World.__init__ writes the first view before the flash exists
        super().__init__(land, R)
        assert self.R > 0
        self.frng = np.random.default_rng([V26_SEED, CFG["seed"], int(land["seed"])])
        self.flash = None                            # {"cell", "born", "dist", "sham", "seen"}
        self.next_flash = self.t + self._gap() if FLASH["on"] else None
        self.fs = {"flash_spawned": 0, "flash_eaten": 0, "flash_expired": 0, "flash_absorbed": 0, "flash_skipped": 0,
                   "flash_seen": 0, "flash_eat_delay_sum": 0, "meals": 0}
        self.flash_log = None                        # the checks set a list here

    def _gap(self):
        lo, hi = FLASH["gap"]
        return int(self.frng.integers(lo, hi + 1))

    def write_view(self):
        """Called once per world step (after the move, the time, relocations and the meal), and at birth."""
        if self.fs is not None:
            self._tick()
        super().write_view()
        f = self.flash
        if f is not None and not f["seen"] and f["cell"] in self.view_cells():
            f["seen"] = True
            self.fs["flash_seen"] += 1

    def _end(self, how):
        if self.flash_log is not None:
            self.flash_log.append(("end", how, self.t, dict(self.flash), float(self.E), self.pos))
        self.flash = None

    def _tick(self):
        t = self.t
        if self.pos in self.food and self.food[self.pos] == t + self.R:      # a meal at this step (as eating sets it)
            self.fs["meals"] += 1
        f = self.flash
        if f is not None:
            c = f["cell"]
            if self.food.get(c, 0) > t:                                       # eaten at this step: gone, no regrowth
                self.food.pop(c)
                self.fs["flash_eaten"] += 1
                self.fs["flash_eat_delay_sum"] += t - f["born"]
                self._end("eaten")
            elif any(c in W.block_cells(p) for p in self.patches):           # a relocated patch now covers it
                self.fs["flash_absorbed"] += 1
                self._end("absorbed")
            elif t - f["born"] >= FLASH["last"]:
                self.food.pop(c, None)
                self.fs["flash_expired"] += 1
                self._end("expired")
        if self.flash is None and self.next_flash is not None and t >= self.next_flash:
            self._spawn()
            self.next_flash = t + self._gap()

    def _spawn(self):
        dist = cw2.path_dists(lambda c: not self.walls[c[1], c[0]], self.pos)
        lo, hi = FLASH["dist"]
        bad = set(self.food) | set(self.spots) | {c for c, g in self.ground.items() if g} | {self.shelter, self.pos}
        if self.station is not None:
            bad.add(self.station)
        cand = sorted(c for c, d in dist.items() if lo <= d <= hi and c not in bad)
        if not cand:
            self.fs["flash_skipped"] += 1
            return
        cell = cand[int(self.frng.integers(len(cand)))]
        food0 = sorted(self.food)
        opts = [c for c in dist if c not in self.food and c != cell]
        sham = None
        if opts:
            gap = min(abs(dist[c] - dist[cell]) for c in opts)
            near = sorted(c for c in opts if abs(dist[c] - dist[cell]) == gap)
            sham = near[int(self.frng.integers(len(near)))]
        self.food[cell] = self.t                                              # full now: ordinary food
        self.flash = {"cell": cell, "born": self.t, "dist": dist[cell], "sham": sham, "seen": False}
        self.fs["flash_spawned"] += 1
        if self.flash_log is not None:
            self.flash_log.append(("spawn", self.t, dict(self.flash), dist.get(sham), sorted(bad), food0))


def mark_of(w, kind):
    """The cell the goal channel marks now (SIGNAL, SHAM), or None."""
    f = w.flash
    if f is None or kind not in ("signal", "sham"):
        return None
    return f["cell"] if kind == "signal" else f["sham"]


def observe(w, kind):
    m = w.obs_map()
    lev = list(R3.levels(w, "D3"))
    lay, g, f = np.zeros((W.N, W.N)), 0.0, w.flash
    if f is not None:
        if kind in ("signal", "sham"):
            cell = mark_of(w, kind)
            if cell is not None:
                lay[cell[1], cell[0]] = 1.0
            g = 1.0
        elif kind == "foodmark":
            m = m.copy()
            m[W.CH_FOOD, f["cell"][1], f["cell"][0]] = 1.0
    return np.concatenate([m, lay[None]], 0), lev + [g]


def configure(seed):
    v22.configure(seed)                               # cw2.configure("GUIDE-REFLEX", seed): W3r's RM body, CW1, the station
    W.World = FlashWorld
    w3n.H_LINE = BODY["h_line"]
    CFG["seed"] = seed


def probe(net, m, lev, pos, cell):
    """Inside the brain (exploratory): the planner's value (max over its action channels) at the marked cell, and the
    critic's value at Bob's cell, with the signal on and off (channel 0, g 0), on the same state."""
    m_off, lev_off = m.copy(), list(lev)
    m_off[B.C] = 0.0
    lev_off[3] = 0.0
    out = []
    for mm, ll in ((m, lev), (m_off, lev_off)):
        fw = net.plan(mm[None], np.asarray(ll, float)[None])
        q = fw[5]
        _, v = net.head(fw, np.array([pos[1] * B.N + pos[0]]))
        out.append((float(q[cell[1] * B.N + cell[0]].max()), float(v[0])))
    return out[0][0] - out[1][0], out[0][1] - out[1][1]


def life(net, seed, ls, kind, learn=None, rng=None, on_step=None, do_probe=False, flash_log=None):
    """One life in the flash world (V2-2's life loop). learn: None (test) or the training state."""
    CFG["seed"] = seed
    land, R = W.make_land(ls), R3.regrowth()
    rng = rng if rng is not None else np.random.default_rng(ls)
    rfx = w3m.Reflex()
    w = W.World(land, R)
    w.flash_log = flash_log
    crng = np.random.default_rng([cw1.CW1_SEED, seed, ls])
    model = cw2.Model(w.K, crng)
    pend = None
    st = {"walker_steps": 0, "hand_acts": 0, "flash_steps": 0, "toward_flash": 0, "mark_steps": 0, "toward_mark": 0,
          "probe_n": 0, "probe_q_sum": 0.0, "probe_v_sum": 0.0}

    def close(pend):
        if learn is None or pend is None:
            return
        m, lev, cell, a, d0, cur, val = pend
        r = R3.reward("D3", d0, w.drive(), cur, w.dead)
        seg = learn["seg"]
        for k, v in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r), ("vals", val)):
            seg[k].append(v)
        learn["total"] += 1
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or learn["total"] in SNAPS:
            flush(learn, w, kind)
        if learn["total"] in SNAPS and learn["total"] < learn["steps"]:
            np.savez(OUT / f"snap{learn['total'] // 1000}k_{learn['name']}.npz", **learn["net"].p)

    while not w.done():
        h, u = w.held(), w.underfoot()
        model.feel(u, w.pos)
        m, lev = observe(w, kind)
        a_net, _, val = net.act(m, lev, w.pos, rng)
        a = rfx.act(w, a_net)
        if w.moment() and w.above_floor():
            v, _ = model.choose(h, u)
            if v != cw1.PASS:
                h2, gain, changed = w.hand_step(v)
                model.learn(h, u, v, h2, gain)
                st["hand_acts"] += 1
                continue
        close(pend)
        pend = None
        if learn is not None and learn["total"] >= learn["steps"]:
            break
        d0, pos0 = w.drive(), w.pos
        fcell, mcell = (w.flash["cell"] if w.flash is not None else None), mark_of(w, kind)
        if fcell is not None:
            st["flash_steps"] += 1
            df0 = abs(pos0[0] - fcell[0]) + abs(pos0[1] - fcell[1])
        if mcell is not None:
            st["mark_steps"] += 1
            dm0 = abs(pos0[0] - mcell[0]) + abs(pos0[1] - mcell[1])
            if do_probe:
                dq, dv = probe(net, m, lev, pos0, mcell)
                st["probe_n"] += 1
                st["probe_q_sum"] += dq
                st["probe_v_sum"] += dv
        cur, _ = w.step(a)
        if fcell is not None:
            st["toward_flash"] += abs(w.pos[0] - fcell[0]) + abs(w.pos[1] - fcell[1]) < df0
        if mcell is not None:
            st["toward_mark"] += abs(w.pos[0] - mcell[0]) + abs(w.pos[1] - mcell[1]) < dm0
        st["walker_steps"] += 1
        pend = (m, lev, pos0, a, d0, cur, val)
        if on_step is not None:
            on_step(w, a, d0, cur)
    close(pend)
    mm = W.life_measures(w)
    fs = w.fs
    mm.update({"land": ls, "chains": w.stats["chains"], "joins": w.stats["joins"], **fs, **st,
               "flash_meals_per_1000": 1000.0 * fs["flash_eaten"] / max(1, w.t),
               "meals_per_1000": 1000.0 * fs["meals"] / max(1, w.t)})
    return w, mm


def flush(learn, w, kind):
    seg, net = learn["seg"], learn["net"]
    if not seg["acts"]:
        return
    if w.dead or w.t >= W.LIFE:
        G = 0.0
    else:
        m, lev = observe(w, kind)
        _, _, G = net.act(m, lev, w.pos, learn["rng"])
    rets = []
    for rr in reversed(seg["rews"]):
        G = rr + B.GAMMA * G
        rets.append(G)
    rets = rets[::-1]
    learn["vloss_sum"] = learn.get("vloss_sum", 0.0) + float(sum((g_ - v_) ** 2 for g_, v_ in zip(rets, seg["vals"])))
    learn["vloss_n"] = learn.get("vloss_n", 0) + len(rets)
    net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets)
    learn["updates"] += 1
    learn["seg"] = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": [], "vals": []}


def train(arm, seed, steps, tag=""):
    OUT.mkdir(exist_ok=True)
    kind = ARMS[arm]
    name = f"{arm}_{seed}{tag}"
    ck = OUT / f"ckpt_{name}.pkl"
    if ck.exists():
        learn = pickle.loads(ck.read_bytes())
        net = v22.GoalVIN(seed)
        net.p = learn.pop("p")
        rng = np.random.default_rng()
        rng.bit_generator.state = learn.pop("rng_state")
    else:
        net, rng = v22.goalvin_from_rms(seed), np.random.default_rng([v22.V22_SEED, seed, 7])
        learn = {"total": 0, "life": 0, "updates": 0, "log": [], "acc": {"flash_eaten": 0, "flash_spawned": 0,
                                                                         "steps": 0, "lives": 0, "dead": 0}}
    configure(seed)
    learn.update(name=name, net=net, rng=rng, steps=steps, seg={"maps": [], "levels": [], "cells": [], "acts": [], "rews": [], "vals": []})
    t0 = time.time()
    next_ck = (learn["total"] // CKPT_EVERY + 1) * CKPT_EVERY
    while learn["total"] < steps:
        learn["life"] += 1
        ls = 70_000_000 + 1000 * seed + learn["life"]          # training lands, never test lands (V2-2's)
        w, m = life(net, seed, ls, kind, learn=learn, rng=rng)
        acc = learn["acc"]
        acc["flash_eaten"] += m["flash_eaten"]
        acc["flash_spawned"] += m["flash_spawned"]
        acc["steps"] += m["lifespan"]
        acc["lives"] += 1
        acc["dead"] += bool(w.dead)
        if learn["total"] >= next_ck or learn["total"] >= steps:
            row = {"step": learn["total"], "life": learn["life"], "Wg_norm": float(np.linalg.norm(net.p["Wg"])),
                   "G_norm": float(sum(np.linalg.norm(net.p[k]) for k in ("G0", "Gs", "Gf", "Gc"))),
                   "critic_loss": learn.get("vloss_sum", 0.0) / max(1, learn.get("vloss_n", 0)),
                   "flash_meals_per_1000": 1000.0 * acc["flash_eaten"] / max(1, acc["steps"]),
                   "flash_eaten_share": acc["flash_eaten"] / max(1, acc["flash_spawned"]),
                   "deaths_share": acc["dead"] / max(1, acc["lives"]), "lives": acc["lives"],
                   "seconds": round(time.time() - t0, 1)}
            learn["log"].append(row)
            learn["vloss_sum"], learn["vloss_n"] = 0.0, 0
            learn["acc"] = {"flash_eaten": 0, "flash_spawned": 0, "steps": 0, "lives": 0, "dead": 0}
            print(json.dumps(row), flush=True)
            state = {k: v for k, v in learn.items() if k not in ("net", "rng", "seg")}
            state["p"] = {k: v.copy() for k, v in net.p.items()}
            state["rng_state"] = rng.bit_generator.state
            ck.write_bytes(pickle.dumps(state))
            next_ck += CKPT_EVERY
    np.savez(OUT / f"net_{name}.npz", **net.p)
    (OUT / f"trainlog_{name}.json").write_text(json.dumps({"log": learn["log"], "machine": v22.machine(),
                                                           "flash": FLASH, "h_line": BODY["h_line"]}))
    print("trained", arm, seed, steps, flush=True)


def load(arm, seed, copy="end"):
    net = v22.GoalVIN(seed)
    f = OUT / (f"net_{arm}_{seed}.npz" if copy == "end" else f"snap{copy}_{arm}_{seed}.npz")
    with np.load(f) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    return net


def run_lives(net, seed, kind, lands, path, unseen=False, do_probe=False, extra=None):
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    keep = cw1.CW1_SEED
    with open(path, "a") as f:
        for ls in lands:
            if ls in done:
                continue
            if unseen:
                cw1.CW1_SEED = v22.V22_SEED + 1                   # V2-2's unseen deal of looks, operations and spots
            try:
                w, m = life(net, seed, ls, kind, do_probe=do_probe)
            finally:
                cw1.CW1_SEED = keep
            m.update({"seed": seed, "dead": bool(w.dead), "machine": v22.machine(), **(extra or {})})
            f.write(json.dumps(m, default=float) + "\n")
            f.flush()


def test(tarm, seed, lands="test", copy="end"):
    src, kind = TEST_ARMS[tarm]
    configure(seed)
    net = load(src, seed, copy)
    L = {"test": TEST_LANDS, "unseen": UNSEEN_LANDS}[lands]
    path = OUT / f"{lands}_{tarm}_{seed}{'' if copy == 'end' else '_' + copy}.jsonl"
    run_lives(net, seed, kind, L, path, unseen=(lands == "unseen"), do_probe=(tarm == "SIGNAL"),
              extra={"arm": tarm, "copy": copy})
    print("tested", tarm, seed, lands, copy, flush=True)


def pilot(seed):
    """questions.md check 4: RMS walkers (new weights 0) with FOODMARK on calibration lands; test lives only."""
    out = HERE / "output_pilot"
    out.mkdir(exist_ok=True)
    configure(seed)
    run_lives(v22.goalvin_from_rms(seed), seed, "foodmark", CAL_LANDS, out / f"pilot_FOODMARK_{seed}.jsonl",
              extra={"arm": "FOODMARK", "copy": "RMS", "flash_last": FLASH["last"]})
    print("pilot", seed, flush=True)


def apply_amendments():
    """Settings fixed before any study data (amendment.md); read at start so every machine runs the same."""
    p = HERE / "settings.json"
    if p.exists():
        s = json.loads(p.read_text())
        FLASH["last"] = int(s.get("flash_last", FLASH["last"]))


apply_amendments()

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        train(a[2], int(a[3]), int(a[4]), a[5] if len(a) > 5 else "")
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4] if len(a) > 4 else "test", a[5] if len(a) > 5 else "end")
    elif a[1] == "pilot":
        pilot(int(a[2]))
