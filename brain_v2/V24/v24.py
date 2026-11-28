"""V2-4 Forget the right things: selective consolidation in sleep, with importance tags (questions.md, V24-frozen).

The walker (RMS, W3n's DriveVIN) keeps learning as an adult in B = B250 exactly as in V2-3 (same lands, same streams,
same A2C update; V2-3's FROZEN, FREE and SLOW are reused). New: a notebook of 20,000 home states recorded from the frozen
walker before learning (map, levels, cell, its own pi_old and v_old, a surprise tag), and consolidation updates that pull
the walker's choices back toward pi_old (and its critic toward v_old, weight 0.5) on states drawn from the notebook,
one per B update, paid when the walker next sleeps (the sleep reflex holds it at the shelter) or at the life's end,
at most 64 per payment.
Arms: SLEEP (uniform draws), SLEEP-TAG (p ~ (tag + 0.01)^0.6), SHAM-TAG (the same skew, tags permuted).
NOISE check: RMS + Gaussian noise with norm 0.20 (NOISE20) or 0.76 (NOISE76); home test and the Bob Profile only.
  python v24.py train ARM SEED [STEPS]          -> output/net_{ARM}_{SEED}.npz, snapshots, train and sleep logs
  python v24.py test KIND ARM SEED [snap250k|snap500k]   KIND: B | H
  python v24.py bp TEST ARM SEED
  python v24.py noise LEVEL SEED                 -> output/net_NOISE{LEVEL}_{SEED}.npz (LEVEL 20 or 76)
  python v24.py notebook SEED                    -> output/notebook_{SEED}.npz (cached; every training run makes it)
  python v24.py retention SEED                   -> output/retention_{SEED}.json (KL on 2,000 independent home states)
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
V23_DIR = HERE.parent / "V23"
sys.path.insert(0, str(V23_DIR))
import v23  # noqa: E402  (V2-3's frozen code: worlds, the walker, returns, the Bob Profile wiring)
import numpy as np  # noqa: E402

W, R3, B, w3m, w3r = v23.W, v23.R3, v23.B, v23.w3m, v23.w3r
OUT = Path(os.environ.get("V24_OUT", HERE / "output"))
BP_OUT = HERE / "bp_output"
V23_OUT, V23_BP = V23_DIR / "output", V23_DIR / "bp_output"
V23_SEED, V24_SEED = v23.V23_SEED, 20261202
SHAM_SEED, STRAT_SEED, NOISE_SEED = 20261203, 20261204, 20261205
WORLD = "B250"
STEPS = 1_000_000
NB_SIZE, NB_HARD, BATCH, CAP = 20_000, 5_000, 64, 64
E_HUNGER, HUNGRY_E = 40.0, 60.0          # the hard-state line (w3m's E_HUNGER); "hungry" as the Bob Profile's probes
CRITIC_W, TAG_EPS, TAG_ALPHA = 0.5, 0.01, 0.6
RET_N, RET_EVERY = 2_000, 5
NEW_ARMS = ("SLEEP", "SLEEP-TAG", "SHAM-TAG")
REUSED = ("FREE", "SLOW")
NOISE = {"20": 0.20, "76": 0.76}
assert w3m.E_HUNGER == E_HUNGER


def softmax_rows(z):
    e = np.exp(z - z.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


def bfs_len(w, goals):
    """Shortest 4-move path over the remembered map (unknown cells open) from w.pos to any goal; None if none."""
    goals, seen, q, k = set(goals), {w.pos}, [w.pos], 0
    while q:
        if any(c in goals for c in q):
            return k
        nq = []
        for c in q:
            for dx, dy in W.MOVES[:4]:
                n = (c[0] + dx, c[1] + dy)
                if 0 <= n[0] < W.N and 0 <= n[1] < W.N and not w.m_wall[n[1], n[0]] and n not in seen:
                    seen.add(n)
                    nq.append(n)
        q, k = nq, k + 1
    return None


def r2_like(w):
    """Hungry (E <= 60, the probes' level), food in memory, shortest path >= 5 with a detour (path - Manhattan) >= 4."""
    if w.E > HUNGRY_E or not w.m_food.any():
        return False
    foods = [(int(x), int(y)) for y, x in zip(*np.nonzero(w.m_food))]
    p = bfs_len(w, foods)
    if p is None or p < 5:
        return False
    man = min(abs(w.pos[0] - f[0]) + abs(w.pos[1] - f[1]) for f in foods)
    return p - man >= 4


# ── the notebook ────────────────────────────────────────────────────────────────────────────────────────────────────
def walk_home(net, seed, base, key, keep):
    """Frozen-walker home lives (lands base + 1000 x seed + i, i = 0, 1, ...), reflexes acting as in its life; every
    state is passed to keep(rec) with its tag filled in; keep returns True to stop after the current life."""
    i, deaths = 0, {}
    while True:
        v23.configure(seed)
        land, R = v23.world_land(base + 1000 * seed + i, "A")
        rng = np.random.default_rng([V24_SEED, seed, key + i])
        rfx = w3m.Reflex()
        w = W.World(land, R)
        prev, stop = None, False
        while not w.done():
            m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
            a_net, pi, v = net.act(m, lev, cell, rng)
            if prev is not None:
                prev["tag"] = abs(prev["r"] + B.GAMMA * v - prev["v"])
                stop = keep(prev) or stop
            a = rfx.act(w, a_net)
            E0, t0 = w.E, w.t
            rec = {"map": np.array(m, float), "lev": np.asarray(lev, float), "cell": cell, "pi": pi, "v": v,
                   "override": a != a_net, "lowE": E0 < E_HUNGER, "r2": r2_like(w), "t": t0, "land": i}
            d0 = w.drive()
            cur, _ = w.step(a)
            rec["r"] = R3.reward("D3", d0, w.drive(), cur, w.dead)
            rec["meal"] = w.E > E0
            prev = rec
        prev["tag"] = abs(prev["r"] - prev["v"])          # the life is over: the next value is 0 (as W3's returns)
        stop = keep(prev) or stop
        deaths[i] = w.t if w.dead else None
        i += 1
        if stop:
            return i, deaths


def record_notebook(net, seed, size=NB_SIZE, hard_n=NB_HARD):
    """The stratified notebook: lives in order; the first hard_n hard states (a reflex overrode the move, or E < 40)
    are kept; every other state (incl. hard ones past hard_n) enters a uniform reservoir of size - hard_n (seeded
    STRAT_SEED); recording stops after the first life by whose end hard_n hard states are held and size - hard_n other
    states have been seen. Nothing is redrawn."""
    hard, other, seen = [], [], [0]
    rr = np.random.default_rng([STRAT_SEED, seed])
    n_other = size - hard_n

    def keep(rec):
        rec["hard"] = bool(rec["override"] or rec["lowE"])
        if rec["hard"] and len(hard) < hard_n:
            hard.append(rec)
        else:
            k = seen[0]
            seen[0] += 1
            if k < n_other:
                other.append(rec)
            else:
                j = int(rr.integers(0, k + 1))
                if j < n_other:
                    other[j] = rec
        return len(hard) >= hard_n and seen[0] >= n_other
    lives, deaths = walk_home(net, seed, 84_000_000, 1000, keep)
    recs = hard + other
    for r in recs:                                    # Gemini's danger tag, for the footnote: low energy or <= 100 steps
        d = deaths[r["land"]]                         # before a death
        r["danger"] = bool(r["lowE"] or (d is not None and r["t"] >= d - 100))
    nb = {"maps": np.stack([r["map"] for r in recs]), "levels": np.stack([r["lev"] for r in recs]),
          "cells": np.array([r["cell"] for r in recs], int), "pi": np.stack([r["pi"] for r in recs]),
          "v": np.array([r["v"] for r in recs]), "tag": np.array([r["tag"] for r in recs])}
    for k in ("hard", "override", "lowE", "r2", "meal", "danger"):
        nb[k] = np.array([r[k] for r in recs], bool)
    nb["land"] = np.array([r["land"] for r in recs], int)
    nb["t"] = np.array([r["t"] for r in recs], int)
    nb["lives"] = np.array(lives)
    nb["other_seen"] = np.array(seen[0])
    return nb


def notebook(seed):
    """The seed's notebook from the frozen walker, cached (written atomically; deterministic, so any machine agrees)."""
    path = OUT / f"notebook_{seed}.npz"
    if path.exists():
        with np.load(path) as z:
            return {k: z[k] for k in z.files}
    OUT.mkdir(exist_ok=True, parents=True)
    nb = record_notebook(v23.load_rms(seed), seed)
    tmp = OUT / f"notebook_{seed}.{os.getpid()}.tmp.npz"
    np.savez_compressed(tmp, **nb)
    os.replace(tmp, path)
    return nb


def sampling_probs(nb, mode, seed):
    n = len(nb["v"])
    if mode == "SLEEP":
        return np.full(n, 1.0 / n), nb["tag"]
    tags = nb["tag"].copy()
    if mode == "SHAM-TAG":
        tags = tags[np.random.default_rng([SHAM_SEED, seed]).permutation(n)]
    p = (tags + TAG_EPS) ** TAG_ALPHA
    return p / p.sum(), tags


def audit(nb, seed):
    """Reported per seed, chooses nothing: hard share, R2-like share, top-10% make-up (surprise, and danger as a
    footnote), the effective sample size of the tagged sampling."""
    n = len(nb["v"])
    top = np.argsort(-nb["tag"], kind="stable")[: n // 10]
    dtop = np.argsort(-nb["danger"].astype(float), kind="stable")[: n // 10]
    p, _ = sampling_probs(nb, "SLEEP-TAG", seed)

    def makeup(ix):
        return {k: float(nb[k][ix].mean()) for k in ("meal", "override", "lowE", "r2", "danger")}
    return {"seed": seed, "n": n, "lives": int(nb["lives"]), "hard_share": float(nb["hard"].mean()),
            "r2_like_share": float(nb["r2"].mean()), "override_share": float(nb["override"].mean()),
            "lowE_share": float(nb["lowE"].mean()), "danger_share": float(nb["danger"].mean()), "top10_surprise": makeup(top), "top10_danger": makeup(dtop),
            "ess_tag": float(1.0 / (p ** 2).sum()), "ess_fraction": float(1.0 / (p ** 2).sum() / n)}


# ── consolidation ───────────────────────────────────────────────────────────────────────────────────────────────────
def cons_grad(net, nb, idx):
    """The consolidation gradient on notebook states idx: policy part (logit grad pi_now - pi_old) and critic part
    (0.5 (v - v_old)), through DriveVIN's own backprop. Returns (g, g_policy, g_critic, mean KL(pi_old || pi_now))."""
    fw = net.plan(nb["maps"][idx], nb["levels"][idx])
    cells = nb["cells"][idx]
    rows = np.arange(len(idx)) * B.N * B.N + cells[:, 1] * B.N + cells[:, 0]
    z, v = net.head(fw, rows)
    pi = softmax_rows(z)
    po = nb["pi"][idx]
    dl = pi - po
    dv = CRITIC_W * (v - nb["v"][idx])
    kl = float(np.mean((po * (np.log(po + 1e-12) - np.log(pi + 1e-12))).sum(1)))
    g_pol = net.backprop(fw, rows, dl, np.zeros(len(idx)))
    g_cri = net.backprop(fw, rows, np.zeros_like(dl), dv)
    g = {k: g_pol[k] + g_cri[k] for k in g_pol}
    return g, g_pol, g_cri, kl


def gnorm(g):
    return float(np.sqrt(sum(float((x * x).sum()) for x in g.values())))


class Sleep:
    def __init__(self, nb, mode, seed, dose=1):
        self.nb, self.mode, self.dose = nb, mode, dose
        self.p, self.tags = sampling_probs(nb, mode, seed)
        self.rng = np.random.default_rng([V24_SEED, seed, 11])
        self.owed, self.paid, self.payments, self.log = 0, 0, 0, []

    def owe(self):
        self.owed += self.dose

    def pay(self, net, step, where):
        n = min(self.owed, CAP)
        if n <= 0:
            return
        norms, kls = [], []
        for _ in range(n):
            idx = self.rng.choice(len(self.p), BATCH, replace=True, p=self.p)
            g, _, _, kl = cons_grad(net, self.nb, idx)
            norms.append(gnorm(g))
            kls.append(kl)
            net.apply(g)
        self.log.append({"step": step, "where": where, "owed": self.owed, "paid": n, "gnorm": float(np.mean(norms)),
                         "kl": float(np.mean(kls))})
        self.owed -= n
        self.paid += n
        self.payments += 1


# ── training (V2-3's loop exactly, plus the sleep payments) ─────────────────────────────────────────────────────────
def life_train(net, seed, ls, learn, rng, sl):
    v23.configure(seed)
    land, R = v23.world_land(ls, WORLD)
    rfx = w3m.Reflex()
    w = W.World(land, R)
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
    was_asleep = False
    while not w.done() and learn["total"] < learn["steps"]:
        m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
        a = rfx.act(w, net.act(m, lev, w.pos, rng)[0])
        asleep = bool(rfx.on and w.pos == land["shelter"])   # the sleep reflex holds it at the shelter
        if sl is not None and asleep and not was_asleep:
            sl.pay(net, learn["total"], "sleep")
        was_asleep = asleep
        d0 = w.drive()
        cur, _ = w.step(a)
        r = R3.reward("D3", d0, w.drive(), cur, w.dead)
        for k, v in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r)):
            seg[k].append(v)
        learn["count"] += 1
        learn["total"] += 1
        snap = learn["total"] in v23.SNAPS
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or snap:
            net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], v23.returns(net, seg, w, rng))
            learn["updates"] += 1
            if sl is not None:
                sl.owe()
            seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
        if snap and learn["total"] < learn["steps"]:
            np.savez(OUT / f"snap{learn['total'] // 1000}k_{learn['name']}.npz", **net.p)
    if sl is not None:
        sl.pay(net, learn["total"], "end")


def train(arm, seed, steps=STEPS, dose=1, name=None):
    assert arm in NEW_ARMS
    OUT.mkdir(exist_ok=True, parents=True)
    name = name or f"{arm}_{seed}"
    nb = notebook(seed)                               # recorded from a separate copy of the frozen walker
    net = v23.load_rms(seed)
    p0 = {k: v.copy() for k, v in net.p.items()}
    v23.configure(seed)
    sl = Sleep(nb, arm, seed, dose)
    learn = {"arm": arm, "name": name, "total": 0, "count": 0, "updates": 0, "steps": steps, "life": 0}
    rng = np.random.default_rng([V23_SEED, seed, 7])  # V2-3's training stream: FREE and every new arm see the same lands
    log, t0, next_log = [], time.time(), v23.LOG_EVERY
    while learn["total"] < steps:
        learn["life"] += 1
        life_train(net, seed, 80_000_000 + 1000 * seed + learn["life"], learn, rng, sl)
        if learn["total"] >= next_log or learn["total"] >= steps:
            row = {"step": learn["total"], "life": learn["life"], "updates": learn["updates"], "paid": sl.paid,
                   "owed": sl.owed, "payments": sl.payments,
                   "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                   "seconds": round(time.time() - t0, 1)}
            log.append(row)
            print(json.dumps(row), flush=True)
            next_log += v23.LOG_EVERY
    np.savez(OUT / f"net_{name}.npz", **net.p)
    (OUT / f"trainlog_{name}.json").write_text(json.dumps({"log": log, "machine": v23.machine(), "world": WORLD,
                                                           "audit": audit(nb, seed)}))
    (OUT / f"sleeplog_{name}.json").write_text(json.dumps(sl.log))
    print("trained", arm, seed, steps, flush=True)
    return net


# ── loading, tests, the Bob Profile, NOISE, retention ───────────────────────────────────────────────────────────────
def load(arm, seed, tag=""):
    net = v23.load_rms(seed)
    if arm in ("FROZEN", "RMS"):
        return net
    d = V23_OUT if arm in REUSED else OUT
    f = f"{tag[1:]}_{arm}_{seed}.npz" if tag.startswith("_snap") else f"net_{arm}_{seed}{tag}.npz"
    with np.load(d / f) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    return net


def test(kind, arm, seed, tag="", lands=None):
    net = load(arm, seed, tag)
    lands, w = {"B": (v23.B_TEST, WORLD), "H": (v23.HOME_TEST, "A")}[kind] if lands is None else (lands, WORLD)
    path = OUT / f"{kind}_{arm}_{seed}{tag}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in lands:
            if ls in done:
                continue
            m = v23.life(net, seed, ls, w)
            m.update({"land": ls, "arm": arm, "seed": seed, "world": w, "machine": v23.machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("tested", kind, arm, seed, tag, flush=True)


def bob_profile(test_name, arm, seed):
    sys.path.insert(0, str(v23.W3R))
    sys.argv = ["bp_w3r.py", test_name, "RM", str(seed)]
    import bp_w3r
    T = bp_w3r.T

    def load_brain(_arm, s):
        w3r.configure("RM", s)
        return load(arm, s)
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


def noise_net(level, seed):
    """RMS + Gaussian noise on every learnable weight (Wv's masked corners and any fixed rows stay as they are, since
    learning never moves them), scaled so the distance from RMS is exactly the level."""
    net = v23.load_rms(seed)
    rng = np.random.default_rng([NOISE_SEED, seed, int(level)])
    eps = {}
    for k in sorted(net.p):
        e = rng.normal(0.0, 1.0, net.p[k].shape)
        if k == "Wv":
            e = e * net.mask
        if k in net.frozen:
            e = np.zeros_like(e)
        eps[k] = e
    s = NOISE[level] / gnorm(eps)
    for k in net.p:
        net.p[k] = net.p[k] + s * eps[k]
    OUT.mkdir(exist_ok=True, parents=True)
    np.savez(OUT / f"net_NOISE{level}_{seed}.npz", **net.p)
    return net


def retention_states(seed):
    path = OUT / f"retstates_{seed}.npz"
    if path.exists():
        with np.load(path) as z:
            return {k: z[k] for k in z.files}
    recs = []

    def keep(rec):
        if rec["t"] % RET_EVERY == 0 and len(recs) < RET_N:
            recs.append(rec)
        return len(recs) >= RET_N
    walk_home(v23.load_rms(seed), seed, 85_000_000, 3000, keep)
    st = {"maps": np.stack([r["map"] for r in recs]), "levels": np.stack([r["lev"] for r in recs]),
          "cells": np.array([r["cell"] for r in recs], int), "pi": np.stack([r["pi"] for r in recs]),
          "v": np.array([r["v"] for r in recs])}
    OUT.mkdir(exist_ok=True, parents=True)
    tmp = OUT / f"retstates_{seed}.{os.getpid()}.tmp.npz"
    np.savez_compressed(tmp, **st)
    os.replace(tmp, path)
    return st


def kl_on(net, st):
    tot = 0.0
    for i in range(0, len(st["v"]), 250):
        idx = np.arange(i, min(i + 250, len(st["v"])))
        tot += cons_grad(net, st, idx)[3] * len(idx)
    return tot / len(st["v"])


def retention(seed):
    st = retention_states(seed)
    res = {"seed": seed, "lands": "85,000,000 + 1000 x seed + i, every 5th step", "n": len(st["v"])}
    for arm in ("FROZEN",) + REUSED + NEW_ARMS:
        for tag in ("", "_snap250k", "_snap500k"):
            if arm == "FROZEN" and tag:
                continue
            try:
                res[arm + tag] = kl_on(load(arm, seed, tag), st)
            except FileNotFoundError:
                res[arm + tag] = None
    (OUT / f"retention_{seed}.json").write_text(json.dumps(res, indent=1))
    print("retention", seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else STEPS)
    elif a[1] == "test":
        test(a[2], a[3], int(a[4]), "_" + a[5] if len(a) > 5 else "")
    elif a[1] == "bp":
        bob_profile(a[2], a[3], int(a[4]))
    elif a[1] == "noise":
        noise_net(a[2], int(a[3]))
    elif a[1] == "notebook":
        nb = notebook(int(a[2]))
        print(json.dumps(audit(nb, int(a[2]))))
    elif a[1] == "retention":
        retention(int(a[2]))
