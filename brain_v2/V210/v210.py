"""V2-10: learning a new world without losing the old one (questions.md, V210-frozen). Runs in exam_crafter/.venv.

CX3's ADAPT (BEST copy s learning in Crafter with its own drive, A2C on 64-decision segments) with, after every Crafter
update, one more update of the same size:
  FREE            none (CX3's rule)
  REPLAY-IS       a segment of BEST's own home life (the home bank, v210_bank.py), V-trace targets, actor + critic
  CRAFTER-REPLAY  a segment of the run's own last 20,000 Crafter decisions, V-trace, actor + critic
  CRITIC-REPLAY   a home segment, V-trace targets, critic only
V-trace (IMPALA) with rho-bar = c-bar = 1.
  python v210.py adapt ARM SEED [STEPS]  -> output/{ARM}_{SEED}_{K}k.npz, {ARM}_{SEED}.jsonl, {ARM}_{SEED}_log.json
  python v210.py eval ARM SEED CKPT      -> output/eval_{ARM}_{SEED}_{CKPT}.jsonl  (ARM BEST: CKPT 0 = BEST copy s)
  python v210.py kl ARM SEED             -> output/kl_{ARM}_{SEED}.json  (KL(BEST || arm) on 2,000 home-bank states)
"""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
EXAM = MIND / "exam_crafter"
sys.path.insert(0, str(EXAM))
import numpy as np  # noqa: E402
import crafter  # noqa: E402
import bridge as BR  # noqa: E402
import play as P  # noqa: E402
import cx2  # noqa: E402
import cx3  # noqa: E402
import brains3 as B3  # noqa: E402

OUT = HERE / "output"
ARMS = ("FREE", "REPLAY-IS", "CRAFTER-REPLAY", "CRITIC-REPLAY")
HOME_ARMS = ("REPLAY-IS", "CRITIC-REPLAY")
V210_SEED, CAP, START, COS_EVERY = 20261205, 20_000, 640, 25
CKPTS = cx3.CKPTS
D_MAX, CUR_W = cx3.D_MAX, cx3.CUR_W


def machine():
    return {"platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__,
            "node": platform.node()}


# ----------------------------------------------------------------------------------------------- V-trace
def segment_grads(net, seg, boot, critic_only=False):
    """V-trace gradients for one stored segment. seg: maps (T,C,N,N), levels (T,3), cells (T,2), acts (T,), mu (T,5)
    behaviour probabilities, rews (T,); boot: None (the life ended) or (map, levels, cell) of the next decision.
    Returns (g, diag)."""
    T = len(seg["acts"])
    fw = net.plan(np.asarray(seg["maps"]), np.asarray(seg["levels"], float))
    rows = np.arange(T) * B3.N * B3.N + np.array([int(c[1]) * B3.N + int(c[0]) for c in seg["cells"]])
    z, v = net.head(fw, rows)
    if boot is None:
        vb = 0.0
    else:
        bm, bl, bc = boot
        fb = net.plan(np.asarray(bm)[None], np.asarray(bl, float)[None])
        vb = float(net.head(fb, np.array([int(bc[1]) * B3.N + int(bc[0])]))[1][0])
    pis = np.array([BR.softmax(z[t]) for t in range(T)])
    acts = np.asarray(seg["acts"], int)
    ratio = pis[np.arange(T), acts] / np.maximum(np.asarray(seg["mu"])[np.arange(T), acts], 1e-12)
    rho = np.minimum(1.0, ratio)
    c = rho
    vals = np.append(v, vb)
    rews = np.asarray(seg["rews"], float)
    delta = rho * (rews + B3.GAMMA * vals[1:] - vals[:-1])
    acc, vs_minus = 0.0, np.zeros(T)
    for t in reversed(range(T)):
        acc = delta[t] + B3.GAMMA * c[t] * acc
        vs_minus[t] = acc
    vs = vals[:-1] + vs_minus
    vs_next = np.append(vs[1:], vb)
    adv = rho * (rews + B3.GAMMA * vs_next - vals[:-1])
    dl = np.zeros_like(z)
    if not critic_only:
        for t in range(T):
            pi = pis[t]
            d = pi.copy()
            d[acts[t]] -= 1.0
            d *= adv[t]
            logp = np.log(pi + 1e-12)
            ent_grad = pi * (logp + 1.0) - pi * float(pi @ (logp + 1.0))
            dl[t] = d + B3.ENT * ent_grad
    dv = v - vs
    g = net.backprop(fw, rows, dl, dv)
    ess = float(rho.sum() ** 2 / max((rho ** 2).sum(), 1e-12) / T)
    return g, {"rho": float(rho.mean()), "clip": float((ratio > 1.0).mean()), "ess": ess, "T": T}


def a2c_grads(net, maps, levels, cells, acts, rets):
    """brains3's update, returning the gradient instead of applying it (for the cosine diagnostic only)."""
    fw = net.plan(np.asarray(maps), np.asarray(levels, float))
    rows = np.arange(len(cells)) * B3.N * B3.N + np.array([c[1] * B3.N + c[0] for c in cells])
    z, v = net.head(fw, rows)
    dl = np.zeros_like(z)
    for t in range(len(acts)):
        pi = BR.softmax(z[t])
        d = pi.copy()
        d[acts[t]] -= 1.0
        d *= rets[t] - v[t]
        logp = np.log(pi + 1e-12)
        dl[t] = d + B3.ENT * (pi * (logp + 1.0) - pi * float(pi @ (logp + 1.0)))
    return net.backprop(fw, rows, dl, v - np.asarray(rets))


def cosine(g1, g2):
    a = np.concatenate([g1[k].ravel() for k in sorted(g1)])
    b = np.concatenate([g2[k].ravel() for k in sorted(g2)])
    n = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float(a @ b / n) if n > 0 else 0.0


# ----------------------------------------------------------------------------------------------- the banks
class HomeBank:
    def __init__(self, seed):
        z = np.load(HERE / "output" / f"bank_home_{seed}.npz")
        self.d = {k: z[k] for k in z.files}
        self.n = len(self.d["acts"])

    def sample(self, rng):
        i = int(rng.integers(self.n))
        j = i
        while j - i < B3.SEG and not self.d["done"][j]:
            j += 1
        if j - i < B3.SEG and self.d["done"][j]:
            j += 1                                    # include the life's last decision; its tail is 0
            end, boot = j, None
        else:
            end = j                                   # 64 decisions; bootstrap with the next decision of the life
            boot = (self.d["maps"][end], self.d["levels"][end], self.d["cells"][end])
        sl = slice(i, end)
        seg = {k: self.d[k][sl] for k in ("maps", "levels", "cells", "acts", "mu", "rews")}
        return seg, boot


class CrafterBank:
    """The run's own last CAP decisions, first in first out, in the order their rewards became known."""
    def __init__(self):
        self.buf = []
        self.head = 0                                 # the physical index of the oldest entry once full

    def __len__(self):
        return len(self.buf)

    def add(self, m, lev, cell, a, mu, r, done, life):
        e = (m, lev, cell, a, mu, r, done, life)
        if len(self.buf) < CAP:
            self.buf.append(e)
        else:
            self.buf[self.head] = e
            self.head = (self.head + 1) % CAP

    def at(self, j):
        return self.buf[(self.head + j) % len(self.buf)] if len(self.buf) == CAP else self.buf[j]

    def sample(self, rng):
        while True:
            n = len(self.buf)
            i = int(rng.integers(n))
            items = [self.at(i)]
            j = i
            while len(items) < B3.SEG and not items[-1][6] and j + 1 < n and self.at(j + 1)[7] == items[0][7]:
                j += 1
                items.append(self.at(j))
            if items[-1][6]:
                boot = None
            elif len(items) == B3.SEG and j + 1 < n and self.at(j + 1)[7] == items[0][7]:
                nx = self.at(j + 1)
                boot = (nx[0], nx[1], nx[2])
            else:                                     # the next decision is not stored yet: the last one bootstraps
                if len(items) < 2:
                    continue
                nx = items.pop()
                boot = (nx[0], nx[1], nx[2])
            seg = {"maps": [x[0] for x in items], "levels": [x[1] for x in items], "cells": [x[2] for x in items],
                   "acts": [x[3] for x in items], "mu": [x[4] for x in items], "rews": [x[5] for x in items]}
            return seg, boot


# ----------------------------------------------------------------------------------------------- the learner
class Learner:
    """cx3.Learner's rule (identical updates), with the arm's extra update after each Crafter update."""

    def __init__(self, net, arm, seed):
        self.net, self.arm = net, arm
        self.seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
        self.pend, self.updates, self.replays, self.life = None, 0, 0, 0
        self.rng = np.random.default_rng([V210_SEED, seed, 9])
        self.home = HomeBank(seed) if arm in HOME_ARMS else None
        self.crafter = CrafterBank() if arm == "CRAFTER-REPLAY" else None
        self.diag = {"rho": [], "clip": [], "ess": [], "T": [], "cos": [], "free_like": 0}

    @staticmethod
    def drive(lev):
        return float(lev[0] ** 2 + lev[1] ** 2)

    def decide(self, m, lev, a, v, pi):
        d = self.drive(lev)
        if self.pend is not None:
            self.close(d, v, dead=False, last=False)
        self.pend = (m, lev, a, d, float(lev[2]), pi)

    def close(self, d_now, v_next, dead, last):
        m, lev, a, d0, cur, pi = self.pend
        r = 10.0 * (d0 - (D_MAX if dead else d_now)) + CUR_W * cur
        for k, x in (("maps", m), ("levels", lev), ("cells", (BR.H, BR.H)), ("acts", a), ("rews", r)):
            self.seg[k].append(x)
        if self.crafter is not None:
            self.crafter.add(m, lev, (BR.H, BR.H), a, pi, r, bool(dead or last), self.life)
        self.pend = None
        if len(self.seg["acts"]) >= 64 or dead:
            G = 0.0 if dead else v_next
            self.learn(G)

    def learn(self, G):
        rets = []
        for rr in reversed(self.seg["rews"]):
            G = rr + B3.GAMMA * G
            rets.append(G)
        rets = rets[::-1]
        last = (self.seg["maps"], self.seg["levels"], self.seg["cells"], self.seg["acts"], rets)
        self.net.update(*last)
        self.updates += 1
        self.seg = {k: [] for k in self.seg}
        self.extra(last)

    def extra(self, last):
        if self.arm == "FREE":
            return
        if self.crafter is not None and len(self.crafter) < START:
            self.diag["free_like"] += 1
            return
        bank = self.home if self.home is not None else self.crafter
        seg, boot = bank.sample(self.rng)
        g, dg = segment_grads(self.net, seg, boot, critic_only=self.arm == "CRITIC-REPLAY")
        for k in ("rho", "clip", "ess", "T"):
            self.diag[k].append(dg[k])
        if self.replays % COS_EVERY == 0:
            self.diag["cos"].append(cosine(a2c_grads(self.net, *last), g))
        self.net.apply(g)
        self.replays += 1

    def end_life(self, info, dead):
        if self.pend is not None:
            lev = BR.levels(info["inventory"], np.zeros((5, BR.N, BR.N)))
            self.close(self.drive(lev), 0.0, dead=dead, last=True)
        if self.seg["acts"]:                            # a timeout ends the life too: close the segment (G = 0)
            self.learn(0.0)


class AdaptPlayer(cx2.LearnPlayer):
    """cx3.AdaptPlayer, passing the action probabilities to the learner."""

    def __init__(self, net, rng, learner):
        super().__init__(net, rng, "learn")
        self.L = learner

    def choose(self, m, info):
        lev = BR.levels(info["inventory"], m)
        fw = self.net.plan(m[None], lev[None])
        z, v = self.net.head(fw, np.array([BR.H * BR.N + BR.H]))
        pi = BR.softmax(z[0])
        a = int(self.rng.choice(5, p=pi))
        self.L.decide(m, lev, a, float(v[0]), pi)
        return a


def summary(diag):
    out = {"free_like_updates": diag["free_like"], "replays": len(diag["rho"])}
    for k in ("rho", "clip", "ess", "T", "cos"):
        out[k] = float(np.mean(diag[k])) if diag[k] else None
    return out


def adapt(arm, seed, steps=250_000):
    assert arm in ARMS
    OUT.mkdir(parents=True, exist_ok=True)
    net = cx3.brain("BEST", seed)
    p0 = {k: v.copy() for k, v in net.p.items()}
    name = f"{arm}_{seed}"
    np.savez(OUT / f"{name}_0k.npz", **net.p)
    L = Learner(net, arm, seed)
    path = OUT / f"{name}.jsonl"
    path.unlink(missing_ok=True)
    total, life, next_ck, log, t0 = 0, 0, 1, [], time.time()
    while total < steps:
        life += 1
        L.life = life
        s = cx3.ADAPT_BASE + 10_000 * seed + life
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
            np.savez(OUT / f"{name}_{CKPTS[next_ck] // 1000}k.npz", **net.p)
            log.append({"ckpt": CKPTS[next_ck], "at": total, "updates": L.updates, "replays": L.replays,
                        "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                        "replay": summary(L.diag), "seconds": round(time.time() - t0, 1)})
            print(json.dumps(log[-1]), flush=True)
            next_ck += 1
    np.savez(OUT / f"{name}_final.npz", **net.p)
    (OUT / f"{name}_log.json").write_text(json.dumps({"log": log, "lives": life, "updates": L.updates,
                                                      "replays": L.replays, "replay": summary(L.diag),
                                                      "machine": machine()}))
    print("adapted", name, flush=True)


def evaluate(arm, seed, ck):
    src = cx3.SRC["BEST"] if arm == "BEST" else OUT / f"{arm}_{seed}_{ck}k.npz"
    net = BR.load(str(src).format(s=seed), seed)
    path = OUT / f"eval_{arm}_{seed}_{ck}.jsonl"
    done = {json.loads(x)["seed"] for x in open(path)} if path.exists() else set()
    for s in cx3.EVAL_SEEDS:
        if s in done:
            continue
        rec = cx3.life_rec(crafter.Env(seed=s), cx2.LearnPlayer(net, np.random.default_rng(s), "learn"), s,
                           {"arm": arm, "adapt_seed": seed, "ckpt": ck})
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")
    print("eval", arm, seed, ck, flush=True)


def kl(arm, seed):
    """KL(BEST || arm) on 2,000 home-bank states (drawn with seed 0), and the same for the 0k brain (= 0)."""
    z = np.load(HERE / "output" / f"bank_home_{seed}.npz")
    idx = np.random.default_rng(0).choice(len(z["acts"]), 2000, replace=False)
    best = BR.load(str(cx3.SRC["BEST"]).format(s=seed), seed)
    res = {"arm": arm, "seed": seed}
    for ck in (50, 150, 250):
        net = BR.load(str(OUT / f"{arm}_{seed}_{ck}k.npz"), seed)
        tot = 0.0
        for i in idx:
            m, lv, c = z["maps"][i][None], z["levels"][i][None], z["cells"][i]
            row = np.array([int(c[1]) * B3.N + int(c[0])])
            p = BR.softmax(best.head(best.plan(m, lv), row)[0][0])
            q = BR.softmax(net.head(net.plan(m, lv), row)[0][0])
            tot += float((p * (np.log(p + 1e-12) - np.log(q + 1e-12))).sum())
        res[f"{ck}k"] = tot / len(idx)
    (OUT / f"kl_{arm}_{seed}.json").write_text(json.dumps(res))
    print("kl", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "adapt":
        adapt(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 250_000)
    elif a[1] == "eval":
        evaluate(a[2], int(a[3]), int(a[4]))
    elif a[1] == "kl":
        kl(a[2], int(a[3]))
