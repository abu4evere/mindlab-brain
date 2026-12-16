"""SHAPE-1 check 3: an independent Python reference of the graph world, written from the rules (world3's body and food,
w3r's meaning table, w3m/w3n's reflexes, W3's parent script, V2-15's O-FED), and its step-by-step comparison with the
C++ engine (fast/graph.cpp). Actions: 0..D-1 = the move along link slot s, D = stay."""
from __future__ import annotations

import math
import sys
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "fast"))
import lands  # noqa: E402

E0, EMAX, E_SET, MEAL = 150.0, 200.0, 150.0, 30.0
F_SHELTER, F_TIRED, F_CAP = 10.0, 100.0, 200.0
LIFE, TAU, REL_FAR = 3000, 200.0, 5
F_LINE, E_HUNGER, H_LINE = 90.0, 40.0, 80.0


class RefWorld:
    def __init__(self, land, code, R):
        self.adj, self.walls, self.clus, self.dist = land["adj"], land["walls"], land["clus"], land["dist"]
        self.P, self.D = self.adj.shape
        self.shelter, self.patches, self.pos = land["shelter"], list(land["patches"]), land["start"]
        self.code, self.R = list(code), R
        self.food = {}                                     # place -> step at which full again
        for c in self.patches:
            for x in self.clus[c]:
                self.food[int(x)] = 0
        self.E, self.F, self.t, self.dead = E0, 0.0, 0, False
        self.sched = list(land["sched"])
        self.reloc = np.random.default_rng(land["reloc_seed"])
        P = self.P
        self.m_wall, self.m_seen = np.zeros(P, bool), np.zeros(P, bool)
        self.m_food, self.m_shelter = np.zeros(P, bool), np.zeros(P, bool)
        self.m_last = np.full(P, -1)
        self.pos_t, self.neg_t = np.zeros((8, 3)), np.zeros((8, 3))
        self.write_view()

    def links(self, p):
        return [(s, int(n)) for s, n in enumerate(self.adj[p]) if n >= 0]

    def full(self, c):
        return c in self.food and self.food[c] <= self.t

    def write_view(self):
        for c in [self.pos] + [n for _, n in self.links(self.pos)]:
            self.m_seen[c] = True
            self.m_wall[c] = bool(self.walls[c])
            self.m_food[c] = self.full(c)
            self.m_shelter[c] = c == self.shelter
            self.m_last[c] = self.t

    def u(self, c):
        if self.m_wall[c]:
            return 0.0
        return 1.0 - math.exp(-(self.t - self.m_last[c]) / TAU) if self.m_seen[c] else 1.0

    def curiosity(self):
        vals = np.array([self.u(c) for c in range(self.P) if not self.m_wall[c]])
        return float(vals.mean())

    def pred(self):
        n = self.pos_t + self.neg_t
        return np.where(n > 0, self.pos_t / np.maximum(n, 1), 0.0)

    def code_at(self, c):
        v = 0
        if self.m_wall[c]:
            v = self.code[0]
        if self.m_food[c]:
            v = self.code[1]
        if self.m_shelter[c]:
            v = self.code[2]
        return v

    def obs(self):
        p = self.pred()
        f = np.zeros((self.P, 5))
        for c in range(self.P):
            k = self.code_at(c)
            if self.m_seen[c]:
                f[c, 0], f[c, 2], f[c, 3] = p[k, 0], p[k, 1], p[k, 2]
            else:
                f[c, 1] = 1.0
            f[c, 4] = self.u(c)
        return f

    def relocate(self, i):
        old = self.patches[i]
        for x in self.clus[old]:
            self.food.pop(int(x), None)
        taken = {self.shelter}
        for j, c in enumerate(self.patches):
            if j != i:
                taken |= set(int(x) for x in self.clus[c])
        cand = [c for c in range(self.P) if self.clus[c, 0] >= 0 and self.dist[old, c] >= REL_FAR
                and self.pos not in set(int(x) for x in self.clus[c])
                and not (set(int(x) for x in self.clus[c]) & taken)]
        new = cand[int(self.reloc.integers(len(cand)))]
        self.patches[i] = new
        for x in self.clus[new]:
            self.food[int(x)] = self.t

    def step(self, a):
        here = self.pos
        tgt = int(self.adj[here, a]) if a < self.D else here
        cm_tgt, cm_here, F0 = self.code_at(tgt), self.code_at(here), self.F
        moved = False
        if a < self.D and not self.walls[tgt]:
            self.pos, moved = tgt, True
        self.E -= 2.0 if (moved and self.F > F_TIRED) else 1.0
        self.F = max(0.0, self.F - F_SHELTER) if self.pos == self.shelter else self.F + 1.0
        self.t += 1
        while self.sched and self.sched[0][0] == self.t:
            self.relocate(self.sched.pop(0)[1])
        ate = False
        if self.full(self.pos) and self.E < EMAX:
            self.E = min(EMAX, self.E + MEAL)
            self.food[self.pos] = self.t + self.R
            ate = True
        cur = self.u(self.pos)
        for _, n in self.links(self.pos):
            cur += self.u(n)
        self.write_view()
        if self.E <= 0:
            self.dead = True
        on = cm_tgt if moved else cm_here
        if a < self.D:
            self.add(cm_tgt, 0, not moved)
        if ate:
            self.add(on, 1, True)
        elif self.E < EMAX:
            self.add(on, 1, False)
        if self.F < F0:
            self.add(on, 2, True)
        elif F0 > 0:
            self.add(on, 2, False)
        return cur, ate

    def add(self, k, j, y):
        (self.pos_t if y else self.neg_t)[k, j] += 1

    def bfs(self, wallmap, goals):
        """First action toward the nearest goal through places not in wallmap; D if on a goal; None if none."""
        if not goals:
            return None
        if self.pos in goals:
            return self.D
        prev = {self.pos: None}
        q = deque([self.pos])
        while q:
            c = q.popleft()
            if c in goals:
                while prev[c] != self.pos:
                    c = prev[c]
                return next(s for s, n in self.links(self.pos) if n == c)
            for _, n in self.links(c):
                if n not in prev and not wallmap[n]:
                    prev[n] = c
                    q.append(n)
        return None

    def shelter_known(self):
        idx = np.flatnonzero(self.m_shelter)
        return int(idx[0]) if len(idx) else None

    def reach(self):
        seen, q = {self.pos}, deque([self.pos])
        while q:
            c = q.popleft()
            for _, n in self.links(c):
                if n not in seen and not self.m_wall[n]:
                    seen.add(n)
                    q.append(n)
        return seen


class RefReflex:
    def __init__(self):
        self.on = self.hungry = False
        self.lastE = None

    def act(self, w, a):
        b = a
        if self.on and (w.F <= 0 or w.E < E_HUNGER):
            self.on = False
        sk = w.shelter_known()
        if not self.on and w.F >= F_LINE and w.E >= E_HUNGER and sk is not None:
            self.on = True
        if self.on:
            if w.pos == sk:
                b = w.D
            else:
                s = w.bfs(w.m_wall, {sk})
                if s is None:
                    self.on, b = False, a
                else:
                    b = s
        if self.hungry and self.lastE is not None and w.E > self.lastE:
            self.hungry = False
        foods = set(np.flatnonzero(w.m_food).tolist())
        if not self.hungry and w.E <= H_LINE and foods:
            self.hungry = True
        if self.hungry:
            s = w.bfs(w.m_wall, foods) if foods else None
            if s is None:
                self.hungry = False
            else:
                self.on = False
                b = s
        self.lastE = w.E
        return b


class RefScript:
    """W3's Script on the map memory."""
    def __init__(self):
        self.resting = False

    def act(self, w):
        rc = w.reach()
        u = {c: w.u(c) for c in range(w.P)}
        sk = w.shelter_known()
        if w.F == 0:
            self.resting = False
        if self.resting and w.pos == sk:
            return w.D
        if w.E < 120:
            foods = set(np.flatnonzero(w.m_food).tolist())
            a = w.bfs(w.m_wall, foods)
            if a is not None:
                return a
            cand = [c for c in rc if c != w.pos and u[c] > 0]
            if cand:
                best = max(u[c] for c in cand)
                a = w.bfs(w.m_wall, {c for c in cand if u[c] >= best - 1e-9})
                if a is not None:
                    return a
        if w.F > 80 and sk is not None:
            self.resting = True
            a = w.bfs(w.m_wall, {sk})
            if a is not None:
                return a
        a = w.bfs(w.m_wall, {c for c in rc if not w.m_seen[c]})
        if a is not None and a != w.D:
            return a
        cand = [c for c in rc if u[c] >= 0.5 and c != w.pos]
        if cand:
            best = max(u[c] for c in cand)
            a = w.bfs(w.m_wall, {c for c in cand if u[c] >= best - 1e-9})
            if a is not None:
                return a
        return w.D


class RefOracle:
    def __init__(self):
        self.resting = False

    def act(self, w):
        if self.resting and (w.F <= 0 or w.E < 50):
            self.resting = False
        if not self.resting and w.F >= 80 and w.E >= 60:
            self.resting = True
        if self.resting:
            if w.pos == w.shelter:
                return w.D
            a = w.bfs(w.walls, {w.shelter})
            if a is not None:
                return a
            self.resting = False
        if w.E >= E_SET:
            return w.D
        full = {c for c in w.food if w.full(c)}
        a = w.bfs(w.walls, full) if full else None
        return w.D if a is None else a


def compare_all(R, codes, lands_per_kind=3):
    """Lock-step on 3 pilot lands per world: random valid actions passed through the reflexes; the parent script and
    the oracle asked every step (their answers compared, not used)."""
    import graphcore as gc
    bad = {"obs": 0, "state": 0, "table": 0, "reflex": 0, "script": 0, "oracle": 0, "cur": 0}
    steps = moves = 0
    for kind in lands.KINDS:
        for ls in list(lands.PILOT_LANDS)[:lands_per_kind]:
            land = lands.make_land(kind, ls)
            code = codes(ls)
            ref = RefWorld(land, code, R)
            tr = gc.Trainer(gc.init_params(1), K=30)
            tr.start(land, code, R)
            rfx, scr, orc = RefReflex(), RefScript(), RefOracle()
            rng = np.random.default_rng(ls)
            while not ref.dead and ref.t < LIFE:
                if float(np.abs(ref.obs() - tr.obs()).max()) > 0.0:
                    bad["obs"] += 1
                bad["script"] += scr.act(ref) != tr.script()
                bad["oracle"] += orc.act(ref) != tr.oracle()
                valid = [s for s, _ in ref.links(ref.pos)] + [ref.D]
                a0 = valid[int(rng.integers(len(valid)))]
                a = rfx.act(ref, a0)
                bad["reflex"] += a != tr.reflex(a0)
                c1, e1 = ref.step(a)
                c2, e2 = tr.step(a)
                bad["cur"] += abs(c1 - c2) > 0.0 or e1 != e2
                s = tr.state()
                py = [ref.t, ref.E, ref.F, ref.pos, float(ref.dead), ref.curiosity()] + list(ref.patches)
                bad["state"] += any(abs(float(x) - float(y)) > 0.0 for x, y in zip(py, s))
                pos, neg = tr.table()
                bad["table"] += not (np.array_equal(pos, ref.pos_t) and np.array_equal(neg, ref.neg_t))
                steps += 1
                moves += ref.t in [t for t, _ in land["sched"]]
    ok = all(v == 0 for v in bad.values()) and steps > 0
    return ok, f"{steps} steps on {lands_per_kind} lands x 6 worlds, food moves {moves}; mismatches {bad}"
