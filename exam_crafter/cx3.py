"""CX3: today's Bob in Crafter, frozen and learning (CX3/questions.md, CX3-frozen; the creator's sign-off 5 Dec 2026).

Everything as CX2 (`cx2.py`'s LearnPlayer: the eyes' per-life tables, the hand, the bridge), with the brain swapped:
  frozen arms   MBB (W3p's MBb kept copies 1-8), NOBUMP (V2-8's, 1-8), BEST (V2-8's, 1-8), rotating by life
                (life i, counted from 0, uses copy i mod 8 + 1); RANDOM-5P (CX2's random5p). Crafter seeds 200001+.
  ADAPT s       BEST copy s keeps learning while it lives Crafter lives (V2-9's FREE rule): A2C on 64 of its own move
                decisions, reward = 10 x (drive at the decision - drive at the next decision) + 0.05 x curiosity, the
                drive = hunger^2 + tiredness^2 from bridge.levels (hunger already = the lower of food and drink), the
                drive jumps to 2 at death; the hand's own steps (pokes) add their effect to the decision before them;
                segments end at each death. Crafter seeds 400000 + 10,000 s + life. Checkpoints at 0, 50k, 150k, 250k.
  EVAL s c      the checkpoint frozen, 200 fresh lives (Crafter seeds 300001-300200, the same for every brain).
  python cx3.py frozen ARM BUDGET     -> CX3/output/{ARM}.jsonl            (resumable)
  python cx3.py adapt SEED [STEPS]    -> CX3/output/adapt_{SEED}_{K}k.npz, adapt_{SEED}.jsonl, adapt_{SEED}_log.json
  python cx3.py eval SEED CKPT        -> CX3/output/eval_{SEED}_{CKPT}.jsonl   (CKPT 0, 50, 150, 250)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import crafter

HERE = Path(__file__).parent
MIND = HERE.parent
import bridge as BR  # noqa: E402
import play as P  # noqa: E402
import cx2  # noqa: E402
import brains3 as B3  # noqa: E402

OUT = HERE / "CX3" / "output"
SRC = {"MBB": MIND / "workbench" / "W3p" / "output" / "MBb_CS_{s}.npz",
       "NOBUMP": MIND / "brain_v2" / "V28" / "output" / "NOBUMP_CS_{s}.npz",
       "BEST": MIND / "brain_v2" / "V28" / "output" / "BEST_CS_{s}.npz"}
FROZEN_FIRST, EVAL_SEEDS, ADAPT_BASE = 200001, range(300001, 300201), 400000
CKPTS = (0, 50_000, 150_000, 250_000)
D_MAX, CUR_W = 2.0, 0.05


def brain(kind, s):
    return BR.load(str(SRC[kind]).format(s=s), s)


def life_rec(env, player, s, extra=None):
    t0 = time.time()
    rec = P.life(env, player)
    rec.update(player.extra())
    rec.update(seed=s, seconds=round(time.time() - t0, 1), **(extra or {}))
    return rec


def frozen(arm, budget):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{arm}.jsonl"
    recs = [json.loads(x) for x in open(path)] if path.exists() else []
    total = sum(r["steps"] for r in recs)
    nets = {}
    while total < budget:
        i = len(recs)
        s = FROZEN_FIRST + i
        copy = i % 8 + 1
        if arm == "RANDOM-5P":
            player = cx2.LearnPlayer(None, np.random.default_rng(s), "random5p")
        else:
            if copy not in nets:
                nets[copy] = brain(arm, copy)
            player = cx2.LearnPlayer(nets[copy], np.random.default_rng(s), "learn")
        rec = life_rec(crafter.Env(seed=s), player, s, {"arm": arm, "copy": copy})
        recs.append(rec)
        total += rec["steps"]
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")
    print(arm, len(recs), "lives", total, "steps", flush=True)


class AdaptPlayer(cx2.LearnPlayer):
    """LearnPlayer whose brain decisions are recorded for learning (CX2's eyes and hand unchanged)."""

    def __init__(self, net, rng, learner):
        super().__init__(net, rng, "learn")
        self.L = learner

    def choose(self, m, info):
        lev = BR.levels(info["inventory"], m)
        fw = self.net.plan(m[None], lev[None])
        z, v = self.net.head(fw, np.array([BR.H * BR.N + BR.H]))
        a = int(self.rng.choice(5, p=BR.softmax(z[0])))
        self.L.decide(m, lev, a, float(v[0]))
        return a


class Learner:
    def __init__(self, net):
        self.net, self.seg, self.pend = net, {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}, None
        self.updates = 0

    @staticmethod
    def drive(lev):
        return float(lev[0] ** 2 + lev[1] ** 2)

    def decide(self, m, lev, a, v):
        d = self.drive(lev)
        if self.pend is not None:
            self.close(d, v, dead=False)
        self.pend = (m, lev, a, d, float(lev[2]))

    def close(self, d_now, v_next, dead):
        m, lev, a, d0, cur = self.pend
        r = 10.0 * (d0 - (D_MAX if dead else d_now)) + CUR_W * cur
        for k, x in (("maps", m), ("levels", lev), ("cells", (BR.H, BR.H)), ("acts", a), ("rews", r)):
            self.seg[k].append(x)
        self.pend = None
        if len(self.seg["acts"]) >= 64 or dead:
            G = 0.0 if dead else v_next
            rets = []
            for rr in reversed(self.seg["rews"]):
                G = rr + B3.GAMMA * G
                rets.append(G)
            self.net.update(self.seg["maps"], self.seg["levels"], self.seg["cells"], self.seg["acts"], rets[::-1])
            self.updates += 1
            self.seg = {k: [] for k in self.seg}

    def end_life(self, info, dead):
        if self.pend is not None:
            lev = BR.levels(info["inventory"], np.zeros((5, BR.N, BR.N)))
            self.close(self.drive(lev), 0.0, dead=dead)
        if self.seg["acts"]:                            # a timeout ends the life too: close the segment (G = 0)
            G, rets = 0.0, []
            for rr in reversed(self.seg["rews"]):
                G = rr + B3.GAMMA * G
                rets.append(G)
            self.net.update(self.seg["maps"], self.seg["levels"], self.seg["cells"], self.seg["acts"], rets[::-1])
            self.updates += 1
            self.seg = {k: [] for k in self.seg}


def adapt(seed, steps=250_000):
    OUT.mkdir(parents=True, exist_ok=True)
    net = brain("BEST", seed)
    p0 = {k: v.copy() for k, v in net.p.items()}
    np.savez(OUT / f"adapt_{seed}_0k.npz", **net.p)
    L = Learner(net)
    path = OUT / f"adapt_{seed}.jsonl"
    path.unlink(missing_ok=True)
    total, life, next_ck, log = 0, 0, 1, []
    while total < steps:
        life += 1
        s = ADAPT_BASE + 10_000 * seed + life
        env = crafter.Env(seed=s)
        player = AdaptPlayer(net, np.random.default_rng(s), L)
        env.reset()
        player.reset()
        info, done, n = P.first_info(env), False, 0
        while not done:
            a = player.act(env, info)
            _, _, done, info = env.step(a)
            player.after(env)
            n += 1
        dead = n < env._length
        L.end_life(info, dead)
        total += n
        rec = {"life": life, "seed": s, "steps": n, "total": total, "dead": dead,
               "achievements": {k: v for k, v in info["achievements"].items() if v > 0}}
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")
        while next_ck < len(CKPTS) and total >= CKPTS[next_ck]:
            np.savez(OUT / f"adapt_{seed}_{CKPTS[next_ck] // 1000}k.npz", **net.p)
            log.append({"ckpt": CKPTS[next_ck], "at": total, "updates": L.updates,
                        "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p)))})
            print(json.dumps(log[-1]), flush=True)
            next_ck += 1
    np.savez(OUT / f"adapt_{seed}_final.npz", **net.p)
    (OUT / f"adapt_{seed}_log.json").write_text(json.dumps({"log": log, "lives": life, "updates": L.updates}))
    print("adapted", seed, flush=True)


def evaluate(seed, ck):
    net = BR.load(str(OUT / f"adapt_{seed}_{ck}k.npz"), seed)
    path = OUT / f"eval_{seed}_{ck}.jsonl"
    done = {json.loads(x)["seed"] for x in open(path)} if path.exists() else set()
    for s in EVAL_SEEDS:
        if s in done:
            continue
        rec = life_rec(crafter.Env(seed=s), cx2.LearnPlayer(net, np.random.default_rng(s), "learn"), s,
                       {"adapt_seed": seed, "ckpt": ck})
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")
    print("eval", seed, ck, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "frozen":
        frozen(a[2], int(a[3]))
    elif a[1] == "adapt":
        adapt(int(a[2]), int(a[3]) if len(a) > 3 else 250_000)
    elif a[1] == "eval":
        evaluate(int(a[2]), int(a[3]))
