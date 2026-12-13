"""V2-21: the mind reader (questions.md, V221-frozen). Read-only: saved brains live new lives; at every 10th step (and at
every Q1b step) the planner is re-run with one change at a time, and the effect on the brain's own policy is recorded.
  python v221.py run BRAIN SEED WORLD   -> output/read/{WORLD}_{BRAIN}_{SEED}.jsonl  (one line per life, resumable)
BRAIN: FROZEN, FREE, ANTIC2, ANTIC2R. WORLD: W (V2-15's warned winters), HOME (no autumns, no winters).
"""
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V217"))
import v217  # noqa: E402  (V2-17's memory and loading; V2-15's worlds underneath)
import numpy as np  # noqa: E402
from v217 import v215, W, R3, w3m, machine  # noqa: E402

bm = v215.brain_mv
OUT = HERE / "output"
BRAINS = ("FROZEN", "FREE", "ANTIC2", "ANTIC2R")
LANDS = {"W": v215.TEST_W, "HOME": range(993001, 993051)}
EVERY, TOP = 10, 0.10
N, MOVES = bm.N, bm.MOVES
CH_WALL, CH_UNSEEN, CH_FOOD, CH_SHELTER, CH_UNC = range(5)
KEYS = v215.LEV_KEYS                                   # W0, Ws, Wf, Wc, Wa


# ---------------------------------------------------------------- the planner, read in pieces
def pieces(net, m, lev):
    """The wanting map's pieces (exact): dict name -> (N, N), plus 'br'. lev = (s', f, c, a)."""
    cx = bm.B.cols(m[None])
    out = {}
    for k, l in zip(KEYS, (1.0,) + tuple(lev)):
        out[k] = l * (cx @ net.p[k].reshape(-1)).reshape(N, N)
    w0 = net.p["W0"].reshape(-1)
    out["W0+"] = (cx @ np.where(w0 > 0, w0, 0.0)).reshape(N, N)
    out["W0-"] = (cx @ np.where(w0 < 0, w0, 0.0)).reshape(N, N)
    out["br"] = float(net.p["br"][0])
    return out, cx


def policy(net, m, r, cell):
    """Value iteration from a given wanting map r, then the actor: MoveVINA.plan from r onwards, and head()."""
    p = net.p
    cx = bm.B.cols(m[None])
    pas = bm.sig(cx @ p["Wp"].reshape(-1) + p["bp"][0]).reshape(1, N, N)
    gam = float(bm.sig(p["g"][0]))
    pn = [bm.shift_in(pas, dx, dy) for dx, dy in MOVES]
    qn = [1 - x for x in pn]
    r = r.reshape(1, N, N)
    v = r
    vp = np.zeros((1, N + 2, N + 2))
    for _ in range(bm.K):
        vp[:, 1:-1, 1:-1] = v
        mm = [pn[a] * vp[:, 1 + dy:1 + dy + N, 1 + dx:1 + dx + N] + qn[a] * v
              for a, (dx, dy) in enumerate(MOVES)] + [v]
        q = np.empty((5, 1, N, N))
        for a in range(5):
            np.multiply(gam, mm[a], out=q[a])
            q[a] += r
        v = q.max(0)
    row = cell[1] * N + cell[0]
    z = np.exp(p["lb"][0]) * q.reshape(5, -1)[:, row] + p["bo"]
    z = z - z.max()
    e = np.exp(z)
    return e / e.sum()


def total(pc, drop=(), add=None):
    r = sum(v for k, v in pc.items() if k in KEYS and k not in drop) + pc["br"]
    if "W0+" in drop:
        r = r - pc["W0+"]
    if "W0-" in drop:
        r = r - pc["W0-"]
    return r if add is None else r + add


def rnd(o):
    """Round floats for the record (5 decimals)."""
    if isinstance(o, float):
        return round(o, 5)
    if isinstance(o, dict):
        return {k: rnd(v) for k, v in o.items()}
    if isinstance(o, list):
        return [rnd(v) for v in o]
    return o


def kl(p, q):
    return float((p * (np.log(p + 1e-12) - np.log(q + 1e-12))).sum())


# ---------------------------------------------------------------- the map's geometry
def dist_from(m, targets):
    """Walking distance to the nearest target cell through non-wall cells (unseen cells passable), BFS."""
    wall = m[CH_WALL] > 0.5
    d = np.full((N, N), 10**6, int)
    dq = deque()
    for y, x in zip(*np.nonzero(targets)):
        d[y, x] = 0
        dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dx, dy in MOVES:
            yy, xx = y + dy, x + dx
            if 0 <= yy < N and 0 <= xx < N and not wall[yy, xx] and d[yy, xx] > d[y, x] + 1:
                d[yy, xx] = d[y, x] + 1
                dq.append((yy, xx))
    return d


def ward(pi, d, cell):
    """Summed probability of the moves that bring Bob one step closer; None if no target is reachable."""
    x, y = cell
    if d[y, x] >= 10**6 or d[y, x] == 0:
        return None
    s = 0.0
    for a, (dx, dy) in enumerate(MOVES):
        xx, yy = x + dx, y + dy
        if 0 <= yy < N and 0 <= xx < N and d[yy, xx] < d[y, x]:
            s += pi[a]
    return float(s)


def open_cells(m):
    return (m[CH_WALL] < 0.5) & (m[CH_UNSEEN] < 0.5)


def l2_random(delta, m, rng):
    """The same change's L2 size, spatially permuted over the open remembered cells (one draw)."""
    op = open_cells(m)
    out = np.zeros((N, N))
    vals = delta[op]
    out[op] = rng.permutation(vals)
    nd, no = np.linalg.norm(delta), np.linalg.norm(out)
    if no > 1e-12 and nd > 1e-12:
        out *= nd / no
    return out


def near(mask):
    """mask or any of its 4 neighbours."""
    out = mask.copy()
    for dx, dy in MOVES:
        out |= bm.shift_in(mask[None].astype(float), dx, dy)[0] > 0.5
    return out


# ---------------------------------------------------------------- the brains
def load(brain, seed):
    if brain in ("FROZEN", "FREE"):
        return v215.load(brain, seed), None
    return v217.load(brain, seed)


def configure(seed, world):
    v215.configure(seed, "W")
    if world == "HOME":
        v215.SEASON["probe"] = "HOME"


_schedule = v215.schedule


def schedule(ls, world, L, probe=None):
    if probe == "HOME":
        return [], []
    return _schedule(ls, world, L, probe)


v215.schedule = schedule


# ---------------------------------------------------------------- one life, read
def read_step(net, w, m, lev, cell, s, h, rng, q1b):
    """Every variant at one step; returns a dict of readings (None where undefined)."""
    pc, _ = pieces(net, m, lev)
    r = total(pc)
    pi = policy(net, m, r, cell)
    op = open_cells(m)
    rec = {"t": w.t, "s": s, "h": h, "lev": [float(x) for x in lev], "E": float(w.E), "phase": v217.phase(w)}
    food = m[CH_FOOD] > 0.5
    dfood = dist_from(m, food) if food.any() else None
    if dfood is not None:
        rec["fw"] = ward(pi, dfood, cell)
        # Q1a: the hunger share at remembered food cells
        tot = sum(np.abs(pc[k]) for k in KEYS)
        rec["hshare"] = float(np.mean(np.abs(pc["Ws"])[food] / np.maximum(tot[food], 1e-12)))
        if lev[0] > 0.5:                                           # positive control: hunger piece removed
            rec["pos_ctrl"] = rec["fw"] - ward(policy(net, m, total(pc, drop=("Ws",)), cell), dfood, cell) \
                if rec["fw"] is not None else None
        if q1b:
            pc_u, _ = pieces(net, m, (s,) + tuple(lev[1:]))
            r_u = total(pc_u)
            delta = r_u - r
            fw_u = ward(policy(net, m, r_u, cell), dfood, cell)
            fw_c = ward(policy(net, m, r + l2_random(delta, m, rng), cell), dfood, cell)
            r_off = total(pieces(net, m, (0.0, 0.0, 0.0, 0.0))[0])
            fw_off = ward(policy(net, m, r_off, cell), dfood, cell)
            rec["q1b"] = {"d_unplug": None if fw_u is None or rec["fw"] is None else rec["fw"] - fw_u,
                          "d_ctrl": None if fw_c is None or rec["fw"] is None else rec["fw"] - fw_c,
                          "d_off": None if fw_off is None or rec["fw"] is None else rec["fw"] - fw_off}
    # Q2: W0+ target, C1, C2 and secondaries
    vals = pc["W0+"][op]
    if vals.size >= 5:
        thr = np.quantile(vals, 1 - TOP)
        tgt = op & (pc["W0+"] >= thr)
        dt = dist_from(m, tgt)
        pi_z = policy(net, m, total(pc, drop=("W0+",)), cell)
        pi_c = policy(net, m, r + l2_random(-pc["W0+"], m, rng), cell)
        rec["c1"] = kl(pi, pi_z) - kl(pi, pi_c)
        rec["c1_dpi"] = float(np.abs(pi - pi_z).sum() - np.abs(pi - pi_c).sum())
        rec["tw"] = ward(pi, dt, cell)
        rec["tw_z"] = ward(pi_z, dt, cell)
        need = near((m[CH_FOOD] > 0.5) | (m[CH_SHELTER] > 0.5))
        unseen = m[CH_UNSEEN] > 0.5
        stale_hi = m[CH_UNC] >= np.median(m[CH_UNC][op]) if op.any() else np.zeros((N, N), bool)
        rec["tgt_need"] = float(need[tgt].mean())
        rec["tgt_curious"] = float((near(unseen) | stale_hi)[tgt].mean())
        sated = w.E >= W.E_SET and lev[0] == 0 and lev[1] == 0
        rec["sated"] = bool(sated)
        if sated:
            for cv in (0.0, 1.0):                                  # C4 (ii): curiosity clamped
                lc = (lev[0], lev[1], cv, lev[3])
                pcc, _ = pieces(net, m, lc)
                rr = total(pcc)
                a1, a0 = ward(policy(net, m, rr, cell), dt, cell), ward(policy(net, m, total(pcc, drop=("W0+",)), cell), dt, cell)
                rec[f"c2_c{int(cv)}"] = None if a1 is None or a0 is None else a1 - a0
            # secondaries: the constraint piece, centre vs ring, value geometry and bo
            pi_m = policy(net, m, total(pc, drop=("W0-",)), cell)
            rec["w0m_kl"] = kl(pi, pi_m)
            cen = net.p["W0"].reshape(5, 3, 3).copy()
            ring = cen.copy()
            ring[:, 1, 1] = 0.0
            cen[:, :, :] = 0.0
            cen[:, 1, 1] = net.p["W0"].reshape(5, 3, 3)[:, 1, 1]
            cx = bm.B.cols(m[None])
            for name, f in (("centre", cen), ("ring", ring)):
                f = f.reshape(-1)
                part = (cx @ np.where(f > 0, f, 0.0)).reshape(N, N)
                a0 = ward(policy(net, m, r - part, cell), dt, cell)
                rec[f"c2_{name}"] = None if rec["tw"] is None or a0 is None else rec["tw"] - a0
            pi_geo = policy(net, m, np.zeros((N, N)), cell)
            pi_w0b = policy(net, m, pc["W0+"] + pc["br"], cell)
            rec["geo_tw"] = ward(pi_geo, dt, cell)
            rec["w0b_tw"] = ward(pi_w0b, dt, cell)
            x, y = cell
            straight = [(x + dx, y + dy) for dx, dy in MOVES if 0 <= y + dy < N and 0 <= x + dx < N
                        and dt[y + dy, x + dx] < dt[y, x]]
            rec["blocked"] = bool(dt[y, x] < 10**6 and not straight)
    return rec


def run(brain, seed, world):
    configure(seed, world)
    net, mem = load(brain, seed)
    d = OUT / "read"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{world}_{brain}_{seed}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    for ls in LANDS[world]:
        if ls in done:
            continue
        land, R = W.make_land(ls), R3.regrowth()
        w = W.World(land, R)
        rng, rfx = np.random.default_rng(ls), w3m.Reflex()
        vrng = np.random.default_rng([20261213, seed, ls])
        steps = []
        n_q1b = 0
        while not w.done():
            if mem is not None:
                s, s_eff = mem.observe(w)
                h = mem.h(v217.features(w, peek=True))
                lev = v217.lev(w, s_eff)
            else:
                s = float(w.deficits()[0])
                h = 0.0
                lev = v215.levels(w)
            m, cell = w.obs_map(), w.pos
            q1b = (brain == "ANTIC2R" and world == "W" and w.season() > 0 and s == 0.0 and h > 0.0)
            if w.t % EVERY == 0 or q1b:
                rec = read_step(net, w, m, lev, cell, s, h, vrng, q1b)
                rec["sampled"] = w.t % EVERY == 0
                steps.append(rnd(rec))
                n_q1b += q1b
            a = rfx.act(w, net.act(m, lev, cell, rng)[0])
            w.step(a)
        if mem is not None:
            mem.prev = None
        line = {"land": ls, "brain": brain, "seed": seed, "world": world, "lifespan": int(w.t),
                "died": bool(w.dead), "n_q1b": n_q1b, "steps": steps, "machine": machine()["node"]}
        with open(path, "a") as f:
            f.write(json.dumps(line) + "\n")
    print("read", world, brain, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "run":
        run(a[2], int(a[3]), a[4])
