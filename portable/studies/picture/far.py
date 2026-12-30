"""A curiosity that looks ahead (design/portable_brain/own_eyes_v1.md, step b). PRACTICE ONLY: check lands 77 to 81, never counted. Bob himself is not changed.
All three kinds live by the exact learner of own_eyes.py, "both alone again need": lines on his senses and his own inner state, once plain and once times his felt hunger.
  near    his curiosity pulls at the move of this moment, as always
  far     besides, what his curiosity would pull now in each kind of moment he has lived gets a worth in the long run, by the same learner, .9 a step, beside relief; worked out anew every 50 steps, no old pull is kept
  false   as far, just as strong and just as steady, but the pulls have changed places by dice (once, at birth): he is drawn to what does NOT interest him more than anything else
  new     (added 30 December, after the first three) near, and besides the long-run worth of how UNLIKE anything he tried a moment and move are: x (X'X + hold)^-1 x, with all his own tries of that move as X. As strong, on the mean of his moments, as his own pulls are in far, no stronger
  nothing the very same numbers of unlikeness at every moment of his life, but handed to his moments in the order of a direction thrown by dice at birth: as strong, as steady, fading as fast, only that it says nothing about what he knows (the council, 3 of 3)
THE JUDGE: how well moments he never lived can be foretold: 12 bodies that wander by dice (each move held for 1 to 4 steps) for 400 steps in another copy of his land. Squared error of all senses and needs together / their spread; less is better, 100 = no better than always saying the usual. Told by his own forecasts, and by plain lines laid through the moments he lived (how much his life has to teach).
  python far.py check land        python far.py run workers first last        python far.py show first last"""
import json
import sys
import time

import numpy as np

import own_eyes as O
from concurrent.futures import ProcessPoolExecutor, as_completed

W, A = O.W, O.A
W.KEEP = W.KEEP + ("Reg",) if "Reg" not in W.KEEP else W.KEEP
KINDS, OUT, FORM, ASKED = ("near", "far", "false", "new", "nothing"), O.OUT / "far", "both alone again need held", (480, 1_008, 2_016)
file = lambda arm, s: OUT / arm / f"{s}.json"


class Far(O.Exact):
    long, swap, W2, Reg, kind, course = False, None, None, None, None, None

    def learn(self, before, a, after):
        if self.n == 0:
            self.Reg = np.zeros(2 * A.ROOM, np.int64)
        if self.n == 2 * A.ROOM:
            self.Reg[:A.ROOM] = self.Reg[A.ROOM:].copy()
        self.Reg[self.n if self.n < 2 * A.ROOM else A.ROOM] = self.ag._pending["region"]
        super().learn(before, a, after)

    def pulls(self):
        """What his curiosity would pull now, for each kind of moment and move."""
        lp = self.ag._bundles[self.ag._attached_id].lp
        T = np.array([[lp.bonus(r, a) for a in range(self.k)] for r in range(self.ag.cfg.lp_protos)])
        return T if self.swap is None else T.ravel()[self.swap].reshape(T.shape)

    def solve(self, X, a, g, nxt, live, at):
        """As own_eyes.worths, with two pays side by side; the best move is the best of the sum."""
        k, d = self.k, X.shape[1]
        pay = np.c_[g, self.pulls()[self.Reg[at], a] if self.long else np.zeros(len(g))]
        if self.kind in ("new", "nothing"):
            pay[:, 1] = self.unlike(at, a) * (pay[:, 1].mean() or 0.0)
        own = [np.flatnonzero(a == q) for q in range(k)]
        hold = O.HOLD
        while True:
            w = self.once(X, own, pay, nxt * live[:, None], k, d, hold)
            if hold > 10 or np.abs(X @ w.sum(1).reshape(k, d).T).max() <= np.abs(pay.sum(1)).max() / (1 - O.FAR) + 1e-9:
                break
            hold *= 10
        self.W2 = w.T.reshape(2, k, d)                                      # relief, curiosity
        return self.W2.sum(0)

    def unlike(self, at, a):
        """For each of his moments: how unlike all his tries of that move it is, seen from now; its mean is 1. (nothing: the very same numbers, but handed to his moments in the order in which they lie along a direction thrown by dice at birth.)"""
        X, u = np.c_[self.see(self.S[at], self.B[at], self.P[at])[:, :-1], np.ones(len(at))], np.empty(len(at))
        for q in range(self.k):
            i = a == q
            x = X[i]
            u[i] = np.einsum("ij,jk,ik->i", x, np.linalg.inv(x.T @ x + np.eye(x.shape[1]) * 1e-2 * max(1, len(x))), x)
        if self.kind == "nothing":
            Z = (X[:, :-1] - X[:, :-1].mean(0)) / (X[:, :-1].std(0) + 1e-6)
            u = np.sort(u)[np.argsort(np.argsort((Z * self.course[a][:, :Z.shape[1]]).sum(1)))]
        return u / u.mean()

    @staticmethod
    def once(X, own, pay, nxt, k, d, hold):
        FF, b = np.eye(k * d) * hold * len(X), np.zeros((k * d, 2))
        for q, i in enumerate(own):
            FF[q * d:q * d + d, q * d:q * d + d] += X[i].T @ X[i]
            b[q * d:q * d + d] = X[i].T @ pay[i]
        w, best = np.linalg.solve(FF, b), None
        for _ in range(O.ROUNDS):
            new = np.argmax(nxt @ w.sum(1).reshape(k, d).T, 1)
            if best is not None and (new == best).all():
                break
            best, M = new, FF.copy()
            for q, i in enumerate(own):
                for r in np.unique(best[i]):
                    j = i[best[i] == r]
                    M[q * d:q * d + d, r * d:r * d + d] -= O.FAR * X[j].T @ nxt[j]
            w = np.linalg.solve(M, b)
        return w

    def plan(self, z, k, emb, model, value, needs, pull, cfg, rng):
        c = super().plan(z, k, emb, model, value, needs, pull, cfg, rng)
        if self.ag.learning and self.R is not None:                         # only counted: how often does curiosity choose the move, hungry and full
            R, b = self.R, np.array([pull(a) for a in range(k)])
            self.R = self.W2[0]
            food = self.gain()
            self.R = R
            both = self.gain() + b
            h = int(np.digitize(self.felt.max(), (.05, .3)))
            self.count[h] += (1, np.argmax(food) != np.argmax(both), np.ptp(food), np.ptp(both - food))
        return c


def unseen(s, steps=400):
    """Moments that no Bob of the test lived: bodies that wander by dice in another copy of land s."""
    N = nose()
    N.prey.BEASTS.update(N.B.NUMBERS, first=20)
    land, d = N.Q.Still(s, N.B.FIRST, N.B.More()), np.random.default_rng([s, 95])
    first, runs, hold = [b.k for b in land.bodies], {}, {}
    now = {b.k: b._obs() for b in land.bodies}
    was = {k: (None, None) for k in now}
    for _ in range(steps):
        who, moves = list(land.bodies), []
        for b in who:
            a, left = hold.get(b.k, (0, 0))
            a, left = (a, left - 1) if left else (int(d.integers(4)), int(d.integers(4)))
            hold[b.k] = a, left
            moves.append(a)
        land.step(moves)
        nxt = {b.k: b._obs() for b in land.bodies}
        for b, a in zip(who, moves):
            if b.k in first and b.k in nxt:
                o, o2, (pa, pn) = now[b.k], nxt[b.k], was.get(b.k, (None, None))
                n, n2 = np.array(o.needs, float), np.array(o2.needs, float)
                runs.setdefault(b.k, []).append((np.array(o.senses, float), n - pn if pn is not None else np.zeros_like(n), -1 if pa is None else pa, a, np.r_[np.array(o2.senses, float), n2 - n]))
                was[b.k] = a, n
        now = nxt
    return [tuple(np.array(x) for x in zip(*r)) for r in runs.values()]


def nose():
    new = str(A.HERE.parent / "new_acl")
    if new not in sys.path:
        sys.path.insert(0, new)
    import nose as N
    if not hasattr(N, "plain"):
        N.plain, N.own = N.exam, N.B.born
    return N


def foretells(ag, moments):
    """Squared error of what he expects to sense and need next, all senses and needs together, over their spread. Three: by his own forecasts; by straight lines laid through the moments HE lived (one for each move, from his senses now and a moment ago and the move between): how much his life has to teach, whoever reads it; if everything just stayed as it is."""
    b, p = ag._bundles[ag._attached_id], ag.adds
    q, Y, mine, stay, U, n, k = lambda x: x.ctypes.data, [], [], [], [], p.n, p.k
    hot = np.vstack([np.eye(k), np.zeros(k)])
    look = lambda S, P: np.c_[S, np.vstack([np.zeros(S.shape[1]), S[:-1]]), hot[P], np.ones(len(S))]
    for S, D, P, a, y in moments:
        S, D, P = (np.ascontiguousarray(x) for x in (S, D, P.astype(np.int64)))
        m = len(S)
        Z, v, h = np.zeros((m, len(ag.h))), np.zeros(m), np.zeros(len(ag.h))
        ag._L.pb_through(ag._c, ag._cbody[ag._attached_id], m, q(S), q(D), q(P), q(h), q(Z), q(v))
        w, e = b.heads.action.params, b.adapter.act_emb[a]
        f = (Z @ w["lin_z.W"] + w["lin_z.b"]) * (e @ w["lin_a.W"] + w["lin_a.b"])
        mine.append(f @ w["lin_o.W"] + w["lin_o.b"] + np.hstack([Z, e]) @ w["lin_s.W"] + w["lin_s.b"])
        assert np.allclose(mine[-1][0], b.heads.action.forward(Z[0], e[0]))
        Y.append(y)
        stay.append(np.hstack([S, D]))
        U.append(look(S, P))
    Y, U, a = np.vstack(Y), np.vstack(U), np.concatenate([x[3] for x in moments])
    X, T, A_, f = look(p.S[:n], p.P[:n])[:-1], np.c_[p.S[1:n], p.N[1:n] - p.N[:n - 1]], p.A[:n - 1], np.zeros_like(Y)
    for r in range(k):
        x = X[A_ == r]
        if len(x):
            f[a == r] = U[a == r] @ np.linalg.solve(x.T @ x + np.eye(X.shape[1]) * 1e-2 * len(x), x.T @ T[A_ == r])
    v = Y.var(0).sum()
    return [float(np.square(x - Y).mean(0).sum() / v) for x in (np.vstack(mine), f, np.vstack(stay))]


def live(arm, s, steps=2_016):
    A.engine()
    N, made, told, copies = nose(), [], [], []
    moments = unseen(s)

    def born(parent, seed):
        made.append(seed)
        ag = N.own(parent, seed)
        p = Far(ag, "alone", "usual", 0.0)
        p.what, p.again, p.need, p.long, p.count = "both", True, True, arm != "near", np.zeros((3, 4))
        p.swap = np.random.default_rng([seed, 76]).permutation(ag.cfg.lp_protos * 4) if arm == "false" else None
        p.kind, p.course = arm, np.random.default_rng([seed, 78]).standard_normal((4, 64))
        copies.append(p)
        return ag

    def exam(ag, l, b):
        p = ag.adds
        was = {q: getattr(p, q, None) for q in ("last", "now", "prev", "held", "z", "felt")}
        r = N.plain(ag, l, b)
        p.__dict__.update(was)
        if b.t in ASKED:
            told.append([b.k, b.t] + foretells(ag, moments))
        return r
    N.exam, N.B.born = exam, born
    r, alive, sec = N.live("law", s, steps)
    e, m = r["exams"], r["book"]
    return dict(told=told, exams=e.tolist(), lived=r["lives"].tolist(), children=len(made) - len(r["lives"]), by_need=O.by_need(m), count=np.sum([p.count for p in copies], 0).tolist(), ate=[int((m[:, 8] == q).sum()) for q in (1, 0)], seconds=sec)


def job(arm, s):
    r, p = live(arm, s), file(arm, s)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(r))
    return arm, s, r["seconds"]


def show(lands):
    print(f"{'':8s}{'unforetold by him: 480':>24s}{'1,008':>8s}{'2,016':>8s}{'from his life: 480':>20s}{'1,008':>8s}{'2,016':>8s}{'(all stays)':>12s}{'score late':>12s}{'good':>6s}{'bad':>5s}{'children':>9s}{'alive':>7s}   curiosity chose the move, of 100: full / a little hungry / hungry;  spread of food, of curiosity when full")
    for arm in KINDS:
        R = [json.loads(file(arm, s).read_text()) for s in lands if file(arm, s).exists()]
        if not R:
            continue
        T = [np.array(r["told"]) for r in R]
        at = lambda t, j: 100 * np.mean([x[x[:, 1] == t, j].mean() for x in T if (x[:, 1] == t).any()])
        e = [np.array(r["exams"]) for r in R]
        late = np.mean([100 / 16 * (x[x[:, 1] >= 1_008, 2] - x[x[:, 1] >= 1_008, 3]).mean() for x in e])
        c = np.sum([r["count"] for r in R], 0)
        n = sum(len(r["lived"]) for r in R)
        print(f"{arm:8s}{at(480, 2):24.1f}{at(1_008, 2):8.1f}{at(2_016, 2):8.1f}{at(480, 3):20.1f}{at(1_008, 3):8.1f}{at(2_016, 3):8.1f}{at(2_016, 4):12.1f}{late:12.1f}{sum(r['ate'][0] for r in R) / n:6.1f}{sum(r['ate'][1] for r in R) / n:5.1f}{sum(r['children'] for r in R):9d}{sum(x[1] >= 2_016 for r in R for x in r['lived']):4d}/{n}   " + " / ".join(f"{100 * x[1] / x[0]:.1f}" for x in c) + f";  {c[0][2] / c[0][0]:.2f}, {c[0][3] / c[0][0]:.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        s = int(a[1])
        for arm in a[2:] or KINDS:
            r = live(arm, s, 500)
            print(arm, "told", np.round(np.mean([x[2:] for x in r["told"]], 0), 3), "count", np.round(r["count"], 1).tolist(), "children", r["children"], round(r["seconds"]), "s", flush=True)
    elif a[0] == "run":
        jobs, t = [(w, s) for s in range(int(a[2]), int(a[3])) for w in KINDS if not file(w, s).exists()], time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=4) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                w, s, sec = q.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {s}: {sec:.0f} s; {n} of {len(jobs)}", flush=True)
        print("FAR DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
