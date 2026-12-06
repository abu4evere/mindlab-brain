"""V2-11: Learning Crafter with a Separate Action Head ("Room") (questions.md, V211-frozen). Runs in exam_crafter/.venv.

Three training arms (8 seeds each, BEST copies 1-8, 250k Crafter steps, CX3's ADAPT rule, no replay):
  FREE           standard MoveVIN (236 params), all unfrozen
  CAPACITY-CTRL  MoveVIN + linear residual actor + separate critic, all unfrozen (planner + head)
  SEP-HEAD       MoveVIN + linear residual actor + separate critic, planner (228) + home head (8) FROZEN

Four evaluation paths:
  Crafter evals (0/50k/150k/250k, 200 lives 300001-300200): FREE, CAPACITY-CTRL, SEP-HEAD (uses Crafter head)
  Home evals (250k, v211_home.py): FREE, CAPACITY-CTRL, SEP-HEAD (original home head), FROZEN-SHARED (SEP-HEAD's adapted Crafter head)

  python v211.py adapt ARM SEED [STEPS] -> output/{ARM}_{SEED}_{K}k.npz, {ARM}_{SEED}.jsonl, {ARM}_{SEED}_log.json
  python v211.py eval ARM SEED CKPT     -> output/eval_{ARM}_{SEED}_{CKPT}.jsonl  (ARM BEST: CKPT 0 = BEST copy s)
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
import brain_mv as M  # noqa: E402

OUT = HERE / "output"
ARMS = ("FREE", "CAPACITY-CTRL", "SEP-HEAD")
CKPTS = cx3.CKPTS
N, K = M.N, M.K


def machine():
    return {"platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__,
            "node": platform.node()}


class RoomMoveVIN(M.MoveVIN):
    """MoveVIN with a linear residual actor over [q(pos), v(pos), levels] and a separate Crafter critic.

    mode:
      'sep_crafter'   : planner + home head frozen; forward & backward use Crafter head
      'sep_home'      : forward uses original home head (for SEP-HEAD home eval)
      'frozen_shared' : forward uses adapted Crafter head (for FROZEN-SHARED home eval on SEP-HEAD checkpoint)
      'capacity_ctrl' : all weights unfrozen; forward & backward use expanded head
    """

    def __init__(self, seed, mode="sep_crafter"):
        super().__init__(seed)
        self.mode = mode
        self.p["Wr"] = np.zeros((5, 9))
        self.p["br_a"] = np.zeros(5)
        self.p["wv_c"] = self.p["wv"].copy()
        self.p["bv_c"] = self.p["bv"].copy()
        self.p["wc_l"] = np.zeros(9)
        if mode == "sep_crafter":
            self.frozen = {"W0", "br", "Ws", "Wf", "Wc", "Wp", "bp", "g", "lb", "bo", "wv", "bv"}
        else:
            self.frozen = set()

    @classmethod
    def from_best(cls, net, mode="sep_crafter"):
        obj = cls(1, mode=mode)
        for k in net.p:
            obj.p[k] = net.p[k].copy()
        obj.p["wv_c"] = net.p["wv"].copy()
        obj.p["bv_c"] = net.p["bv"].copy()
        return obj

    def head(self, fw, rows):
        q, v, lev_cells = fw[8], fw[9], fw[2]
        qr = q.reshape(5, -1)[:, rows].T                                      # (R, 5)
        vr = v.reshape(-1)[rows]                                              # (R,)
        if self.mode == "sep_home":
            z = np.exp(self.p["lb"][0]) * qr + self.p["bo"]
            val = self.p["wv"][0] * vr + self.p["bv"][0]
            return z, val
        lev = lev_cells[rows, 1:]                                             # (R, 3)
        feat = np.concatenate([qr, vr[:, None], lev], axis=1)                 # (R, 9)
        z = np.exp(self.p["lb"][0]) * qr + self.p["bo"] + feat @ self.p["Wr"].T + self.p["br_a"]
        val = self.p["wv_c"][0] * vr + feat @ self.p["wc_l"] + self.p["bv_c"][0]
        return z, val

    def backprop(self, fw, rows, dl, dv):
        p = self.p
        T, c_x, lev_cells, r, pas, pn, gam, trace, q, v = fw
        g = {k: np.zeros_like(x) for k, x in p.items()}
        qr = q.reshape(5, -1)[:, rows].T
        vr = v.reshape(-1)[rows]
        lev = lev_cells[rows, 1:]
        feat = np.concatenate([qr, vr[:, None], lev], axis=1)

        g["Wr"] += dl.T @ feat
        g["br_a"] += dl.sum(0)
        g["wv_c"] += float(dv @ vr)
        g["bv_c"] += float(dv.sum())
        g["wc_l"] += feat.T @ dv

        if self.mode == "sep_crafter":
            return g

        beta = np.exp(p["lb"][0])
        g["bo"] += dl.sum(0)
        g["lb"] += float((dl * qr).sum()) * beta

        d_feat = dl @ p["Wr"] + dv[:, None] * p["wc_l"][None, :]
        d_qr = beta * dl + d_feat[:, :5]
        d_vr = p["wv_c"][0] * dv + d_feat[:, 5]

        dq = np.zeros((5, T * N * N))
        np.add.at(dq.T, rows, d_qr)
        dvn = np.zeros(T * N * N)
        np.add.at(dvn, rows, d_vr)
        dq, dvn = dq.reshape(5, T, N, N), dvn.reshape(T, N, N)
        dr, dpas, dgam = np.zeros((T, N, N)), np.zeros((T, N, N)), 0.0
        for k in range(K - 1, -1, -1):
            v_prev, m, am = trace[k]
            dq_k = dq if k == K - 1 else np.zeros((5, T, N, N))
            np.put_along_axis(dq_k, am[None], np.take_along_axis(dq_k, am[None], 0) + dvn[None], 0)
            dr += dq_k.sum(0)
            dgam += float(sum((dq_k[a] * m[a]).sum() for a in range(5)))
            dm = gam * dq_k
            dvp = dm[4].copy()
            vpp = np.pad(v_prev, ((0, 0), (1, 1), (1, 1)))
            for a, (dx, dy) in enumerate(M.MOVES):
                dvp += dm[a] * (1 - pn[a])
                M.add_shifted(dvp, dm[a] * pn[a], dx, dy)
                M.add_shifted(dpas, dm[a] * (vpp[:, 1 + dy:1 + dy + N, 1 + dx:1 + dx + N] - v_prev), dx, dy)
            dvn = dvp
        dr += dvn
        g["g"] += dgam * gam * (1 - gam)
        du = (dpas * pas * (1 - pas)).reshape(-1)
        g["Wp"] += (c_x.T @ du).reshape(1, B3.C, 3, 3)
        g["bp"] += du.sum()
        drf = dr.reshape(-1)
        g["br"] += drf.sum()
        gW = c_x.T @ (drf[:, None] * lev_cells)
        for j, kk in enumerate(("W0", "Ws", "Wf", "Wc")):
            g[kk] += gW[:, j].reshape(1, B3.C, 3, 3)
        return g


def build_net(arm, seed):
    best = cx3.brain("BEST", seed)
    if arm == "FREE":
        return best
    if arm == "CAPACITY-CTRL":
        return RoomMoveVIN.from_best(best, mode="capacity_ctrl")
    if arm == "SEP-HEAD":
        return RoomMoveVIN.from_best(best, mode="sep_crafter")
    raise ValueError(f"Unknown arm: {arm}")


def load_ckpt(path, arm, seed, home_mode=None):
    if arm == "BEST":
        return BR.load(str(cx3.SRC["BEST"]).format(s=seed), seed)
    if arm == "FREE":
        return BR.load(str(path), seed)
    if arm == "CAPACITY-CTRL":
        mode = "capacity_ctrl"
    elif arm in ("SEP-HEAD", "FROZEN-SHARED"):
        mode = home_mode if home_mode is not None else ("frozen_shared" if arm == "FROZEN-SHARED" else "sep_crafter")
    else:
        raise ValueError(f"Unknown arm: {arm}")
    d = np.load(path)
    net = RoomMoveVIN(seed, mode=mode)
    for k in net.p:
        net.p[k] = d[k].copy()
    return net


def adapt(arm, seed, steps=250_000):
    assert arm in ARMS
    OUT.mkdir(parents=True, exist_ok=True)
    net = build_net(arm, seed)
    p0 = {k: v.copy() for k, v in net.p.items()}
    name = f"{arm}_{seed}"
    np.savez(OUT / f"{name}_0k.npz", **net.p)
    L = cx3.Learner(net)
    path = OUT / f"{name}.jsonl"
    path.unlink(missing_ok=True)
    total, life, next_ck, log, t0 = 0, 0, 1, [], time.time()
    while total < steps:
        life += 1
        s = cx3.ADAPT_BASE + 10_000 * seed + life
        env = crafter.Env(seed=s)
        player = cx3.AdaptPlayer(net, np.random.default_rng(s), L)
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
            log.append({"ckpt": CKPTS[next_ck], "at": total, "updates": L.updates,
                        "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                        "seconds": round(time.time() - t0, 1)})
            print(json.dumps(log[-1]), flush=True)
            next_ck += 1
    np.savez(OUT / f"{name}_final.npz", **net.p)
    (OUT / f"{name}_log.json").write_text(json.dumps({"log": log, "lives": life, "updates": L.updates,
                                                      "machine": machine()}))
    print("adapted", name, flush=True)


def evaluate(arm, seed, ck):
    src = cx3.SRC["BEST"] if arm == "BEST" else OUT / f"{arm}_{seed}_{ck}k.npz"
    net = load_ckpt(src, arm, seed)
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


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "adapt":
        adapt(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 250_000)
    elif a[1] == "eval":
        evaluate(a[2], int(a[3]), int(a[4]))
