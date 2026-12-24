"""Tools for look 15 to 17 (24 Dec 2026, asked by the council on fly_surprise_draft_v1.md): when he notices that something is wrong, can only the lessons that fail rest?
He notices as in look 13 (his own body, his own surprise). Then he compares his old big moments with the new ones that surprised him. Foods, walls, good and bad are never named to him; `food` in the notes below is only for us."""
import ctypes as C
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "wrong_rule")]
import mixing as M  # noqa: E402

X = M.X
H, T, B = X.H, X.T, M.B
LIB = HERE.parents[1] / "output" / "failing_lessons_engine" / H.build.LIB.name
H.HERE, H.LIB, B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
K, LIMIT, USUAL, BIG, REST, LATELY = 5, 2.0, 60, 10, 1_000, 20
P = lambda a: a.ctypes.data


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    H.build.HERE = HERE
    return H.build.build(LIB)


class Bob:
    """A Bob with the fly's cells (or today's) who looks at his own surprise. way: what rests when he notices
    never   nothing
    all     every moment before the first of the 5 (draft 1), 1,000 steps
    drop    the same, for ever (what is not relived any more teaches nothing: as good as thrown away)
    alike   an old big moment rests when the most alike of his new big moments went the other way; compared again at every new big moment; 1,000 steps
    five    the same, compared once, with the 5 moments only
    dice    as many old big moments rest as `alike` would choose, but dice say which (each Bob has one order of the dice for all his moments)
    told    like all, but WE say the moving day (help from outside, a mark)
    lately  no noticing and no 1,000 steps: at every big moment he compares all his older big moments with his last 20; one rests as long as the most alike of these went the other way"""

    def __init__(self, seed, kind="fly", way="never", like="view"):
        self.l = L = M.life(seed, kind)
        L.L.pb_rest.restype, L.L.pb_rest.argtypes = None, [C.c_void_p, C.c_void_p, C.c_int64]
        L.L.pb_big.restype, L.L.pb_big.argtypes = C.c_int64, [C.c_void_p, C.c_double, C.c_int64] + [C.c_void_p] * 5
        self.ag, self.way, self.like, self.learn, self.seed = L.ag, way, like, L.ag.learn, seed
        self.W, self.b, self.k = M.cells("fly", 200, seed) if kind == "fly" else (np.zeros((24, 0)), np.zeros(0), 0)
        self.did, self.food, self.late, self.when, self.noticed, self.until, self.first, self.log = [], [], [], [], [], None, None, []
        self.ag.learn = self.step

    def cells(self, z):
        if not self.k:
            return z
        g = z @ self.W + self.b
        cut = np.partition(g, -self.k, axis=-1)[..., -self.k][..., None]
        return np.concatenate([z, np.maximum(g - cut, 0)], -1)

    def factors(self, z, a):
        m, e = self.ag.model.params, self.ag._bundles[0].adapter.act_emb[a]
        return (self.cells(z) @ m["lin_z.W"] + m["lin_z.b"]) * (e @ m["lin_a.W"] + m["lin_a.b"])

    def expects(self, z, a):
        h, e = self.ag._bundles[0].head.params, self.ag._bundles[0].adapter.act_emb[a]
        return (self.factors(z, a) @ h["lin_on.W"] + h["lin_on.b"] + np.concatenate([self.cells(z), e], -1) @ h["lin_sn.W"] + h["lin_sn.b"])[..., 0]

    def line(self):
        return BIG * self.usual

    def big(self):
        """His big moments that he still has, oldest first: number, what his need did, move, picture as he sees it today, what his senses said."""
        n, line = 5_000, self.line()
        q, d, a, z = np.zeros(n, np.int64), np.zeros(n), np.zeros(n, np.int32), np.zeros((n, 24))
        v = np.zeros((n, self.l.world.n_senses))
        n = self.l.L.pb_big(self.ag._c, line, n, P(q), P(d), P(a), P(z), P(v))
        i = np.argsort(q[:n])
        return q[i], d[i], a[i], z[i], v[i]

    def alike(self, z, a, v, z2, a2, v2):
        """How alike two sets of moments are, for him: factors = the angle between what his need head hears; cells = how many speaking cells they share, same move only; view = the angle between what his senses said, same move only."""
        far = 1_000 * (a[:, None] != a2[None])
        if self.like == "view":
            return v @ v2.T / (np.linalg.norm(v, axis=1)[:, None] * np.linalg.norm(v2, axis=1)[None]) - far
        if self.like == "factors":
            f, g = self.factors(z, a), self.factors(z2, a2)
            return f @ g.T / (np.linalg.norm(f, axis=1)[:, None] * np.linalg.norm(g, axis=1)[None] + 1e-12)
        s, t = self.cells(z)[:, 24:] > 0, self.cells(z2)[:, 24:] > 0
        return s.astype(float) @ t.T.astype(float) - far

    def failing(self):
        """Which of his old big moments rest: number and yes/no."""
        q, d, a, z, v = self.big()
        old = q < (self.when[-LATELY] if self.way == "lately" else self.first)
        new = ~old if self.way in ("alike", "lately", "dice") else ~old & np.isin(q, self.five)
        if not old.any() or not new.any():
            return q[old], np.zeros(old.sum(), bool)
        s = self.alike(z[old], a[old], v[old], z[new], a[new], v[new])
        return q[old], np.sign(d[old]) != np.sign(d[new][s.argmax(1)])

    def let_rest(self):
        q, r = self.failing()
        if self.way == "dice" and r.any():
            u = np.random.default_rng([self.seed, 66]).random(20_000)[q]
            r = u <= np.sort(u)[r.sum() - 1]
        f = np.zeros(self.now + 1, np.uint8)
        f[q[r]] = 1
        self.l.L.pb_rest(self.ag._c, P(f), len(f))
        self.log.append((self.now, len(q), int(r.sum())))

    def step(self, o, a, x):
        want = float(self.expects(self.ag._pending["z"], a))
        did = float((np.asarray(x.needs) - np.asarray(o.needs))[0])
        self.learn(o, a, x)
        self.now = len(self.did)
        self.did.append(did)
        self.food.append(self.l.world.ate)
        if self.now == 999:
            self.usual = float(np.median(np.abs(self.did)))
            for t, (d, u) in enumerate(zip(self.did, self.early)):
                self.moment(t, d, u)
        elif self.now > 999:
            self.moment(self.now, did, abs(did - want))
        else:
            self.early = getattr(self, "early", []) + [abs(did - want)]
        if self.until is not None and self.now + 1 >= self.until:
            self.wake()

    def moment(self, t, d, u):
        if abs(d) <= self.line():
            return
        self.late.append(u)
        self.when.append(t)
        hit = len(self.late) >= K + 30 and np.mean(self.late[-K:]) > LIMIT * np.mean(self.late[-K - USUAL:-K])
        if hit:
            self.noticed.append(t)
        if self.way == "lately":
            if self.now >= 1_000 and len(self.when) > LATELY:
                self.let_rest()
            return
        if hit and self.until is None and self.way != "told":  # while old moments rest, he does not start again
            self.first, self.five, self.until = self.when[-K], np.array(self.when[-K:]), t + REST
            if self.way == "drop":
                self.until = 10**9
            if self.way in ("all", "drop"):
                self.l.L.pb_since(self.ag._c, self.first)
            if self.way in ("alike", "five", "dice"):
                self.let_rest()
        elif self.until is not None and self.way in ("alike", "dice"):
            self.let_rest()

    def tell(self):
        """WE tell him: today everything is different."""
        self.first, self.until = self.now + 1, self.now + 1 + REST
        self.l.L.pb_since(self.ag._c, self.first)

    def wake(self):
        self.until = None
        self.l.L.pb_since(self.ag._c, 0)
        f = np.zeros(1, np.uint8)
        self.l.L.pb_rest(self.ag._c, P(f), 1)
