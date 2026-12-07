"""Pure-numpy V2-11 model (RoomMoveVIN) shared by v211.py (Crafter venv) and v211_home.py (Mind Lab venv, no crafter)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
EXAM = MIND / "exam_crafter"
if str(EXAM) not in sys.path:
    sys.path.insert(0, str(EXAM))

import numpy as np  # noqa: E402
import brains3 as B3  # noqa: E402
import brain_mv as M  # noqa: E402

N, K = M.N, M.K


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


def load_room(path, seed, mode):
    d = np.load(path)
    net = RoomMoveVIN(seed, mode=mode)
    for k in net.p:
        net.p[k] = d[k].copy()
    return net


def load_plain(path, seed):
    d = np.load(path)
    net = M.MoveVIN(seed)
    for k in net.p:
        net.p[k] = d[k].copy()
    return net
