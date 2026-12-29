"""Before a better imagination is built: what makes Bob's picture of the next step so coarse? (29 Dec 2026, 17:45, a check in the check lands 77 to 80, no study; asked before the council is asked.)
  python blur.py land          grown Bobs of that land (2,000 steps); what they lived through is written down on the way
The same Bob, the same expectations; only what makes the picture of a step is exchanged. Everything is learned from his own 2,000 moments and nothing else:
  own        his own, as he plans (three best ways at every step)
  own all    his own, all ways followed (as every one below)
  practised  the same form, begun from his own, learned from his moments again and again until nothing more is gained
  by move    one straight-line map for each move (ridge)
  net        an ordinary net with 128 cells
  smell      he imagines what he would SMELL (a part he already has and uses only for curiosity) and makes his picture of the moment from that, as he does with real smells
  smell practised / smell by move      the same, learned as above
  true       shown (inside.py)
Printed for each: how often he gets there (fruit 3, 5, animal 3, 5, nothing 3, 5; 5 times each), and in the places he came through: how much of what a move changes in his picture is foreseen (1 = all, 0 = nothing), and how often the move that looks best is the truly best of four."""
import json
import sys
import time
import warnings

import inside as I
import numpy as np
from inside import B, Q, _p, copy, felt, truly, twin

warnings.filterwarnings("ignore")
OUT, was_born, STEPS, FEW = B.OUT.parent / "bob_blur", B.born, 10_000, 4          # FEW: so many Bobs of a land are looked into


def born(*a):
    ag = was_born(*a)
    ag.log, learn = [], ag.learn

    def noted(before, a, after):
        ag.log.append((np.array(before.senses, float), np.array(before.needs, float), a, np.array(after.senses, float), np.array(after.needs, float)))
        learn(before, a, after)
    ag.learn = noted
    return ag


def peek(ag, a, s, d, h):
    hn, hs = np.zeros(len(h)), np.zeros(len(h))
    ag._L.pb_act(ag._c, ag._cbody[ag._attached_id], 0, -1 if a is None else a, _p(s), _p(d), _p(h), _p(ag.h_slow if ag.h_slow is not None else np.zeros(len(h))), _p(hn), _p(hs))
    return hn


def adam(P, grads, X, Y, dice, steps, lr=1e-3, size=32):
    """Learned to the end: Adam, moments drawn evenly; a tenth is kept aside and the best is taken. grads(P, x, y) -> gradients; without y -> the answer."""
    P, n = [p.copy() for p in P], len(Y)
    aside = dice.permutation(n)
    test, train = aside[:n // 10], aside[n // 10:]
    M, V, best, kept = [np.zeros_like(p) for p in P], [np.zeros_like(p) for p in P], np.inf, P
    for t in range(1, steps + 1):
        i = train[dice.integers(len(train), size=size)]
        for k, g in enumerate(grads(P, [x[i] for x in X], Y[i])):
            M[k] += .1 * (g - M[k])
            V[k] += .001 * (g * g - V[k])
            P[k] -= lr * (M[k] / (1 - .9 ** t)) / (np.sqrt(V[k] / (1 - .999 ** t)) + 1e-8)
        if t % 250 == 0:
            err = np.square(grads(P, [x[test] for x in X]) - Y[test]).mean()
            if err < best:
                best, kept = err, [p.copy() for p in P]
    return kept


def his(P, X, Y=None):
    """The form of his own picture: what he is in times what he does, and a straight part beside it."""
    z, e = X
    zl, al, za = z @ P[0].T + P[1], e @ P[2].T + P[3], np.hstack([z, e])
    f = zl * al
    y = f @ P[4].T + P[5] + za @ P[6].T + P[7]
    if Y is None:
        return y
    d = 2 * (y - Y) / Y.size
    df = d @ P[4]
    return [(df * al).T @ z, (df * al).sum(0), (df * zl).T @ e, (df * zl).sum(0), d.T @ f, d.sum(0), d.T @ za, d.sum(0)]


def plain(P, X, Y=None):
    """An ordinary net with one row of cells between."""
    h = np.tanh(X[0] @ P[0].T + P[1])
    y = h @ P[2].T + P[3]
    if Y is None:
        return y
    d = 2 * (y - Y) / Y.size
    dh = (d @ P[2]) * (1 - h * h)
    return [dh.T @ X[0], dh.sum(0), d.T @ h, d.sum(0)]


def makers(ag):
    b, dice = ag._bundles[ag._attached_id], np.random.default_rng(1)
    emb, S = b.adapter.act_emb, len(ag.log[0][0])
    h, prev, last, Z = np.zeros(ag.cfg.d_z), None, None, []
    for s, n, a, s2, n2 in ag.log:                                          # his life once more through his present eyes
        h = peek(ag, prev, s, np.zeros(1) if last is None else n - last, h)
        Z.append(h)
        prev, last = a, n
    Z2 = np.array(Z[1:])
    Z, A = np.array(Z[:-1]), np.array([x[2] for x in ag.log[:-1]])
    S2, D = np.array([x[3] for x in ag.log[:-1]]), np.array([x[4] - x[1] for x in ag.log[:-1]])
    par = lambda opt: [p.T.copy() for m in opt.modules for p in m.params.values()]     # each as (to, from)
    own, need, smell = par(b.model.opt), par(b.head.opt), par(b.heads._opt_action)
    glue = lambda W, U: np.vstack([W, U]) if W.ndim == 2 else np.append(W, U)
    joint = [*own[:4], *(glue(x, y) for x, y in zip(own[4:], need))]        # picture and need in one
    zp, sp = adam(joint, his, (Z, emb[A]), np.hstack([Z2, D]), dice, STEPS), adam(smell, his, (Z, emb[A]), np.hstack([S2, D]), dice, STEPS)
    k = len(emb)

    def ridge(Y):
        out = []
        for a in range(k):
            X, y = np.hstack([Z[A == a], np.ones(((A == a).sum(), 1))]), Y[A == a]
            out.append(np.linalg.solve(X.T @ X + 1e-3 * len(X) * np.diag([1e-2] * Z.shape[1] + [0]) + 1e-9 * np.eye(X.shape[1]), X.T @ y))
        return out
    zr, sr = ridge(np.hstack([Z2, D])), ridge(np.hstack([S2, D]))
    one = lambda z, a: np.hstack([z, np.eye(k)[a], (z[:, :, None] * np.eye(k)[a][:, None, :]).reshape(len(z), -1)])
    T = np.hstack([Z2, D])
    mid, wide = T.mean(0), T.std(0) + 1e-9
    W = one(Z, A)
    net = adam([dice.normal(0, W.shape[1] ** -.5, (128, W.shape[1])), np.zeros(128), np.zeros((T.shape[1], 128)), np.zeros(T.shape[1])], plain, (W,), (T - mid) / wide, dice, STEPS)
    N = Z.shape[1]

    def by(f, smells):
        """f(z rows, moves) -> what comes; gives picture and need of the next moment."""
        def go(z, a, needs):
            y = f(z, a)
            if not smells:
                return y[:, :N], np.clip(needs + y[:, N:], 0, 1)
            n2 = np.clip(needs + y[:, S:], 0, 1)
            return np.array([peek(ag, int(m), np.ascontiguousarray(q[:S]), np.ascontiguousarray(q[S:]), np.ascontiguousarray(x)) for q, m, x in zip(y, a, z)]), n2
        return go
    lines = lambda R: lambda z, a: np.einsum("ij,ijk->ik", np.hstack([z, np.ones((len(z), 1))]), np.array(R)[a])
    form = lambda P: lambda z, a: his(P, (z, emb[a]))
    return {"own all": by(form(joint), False), "practised": by(form(zp), False), "by move": by(lines(zr), False), "net": by(lambda z, a: plain(net, (one(z, a),)) * wide + mid, False),
            "smell": by(form(smell), True), "smell practised": by(form(sp), True), "smell by move": by(lines(sr), True)}


def planner(ag, me, go, deep=3):
    """The rule of his planner, all ways followed."""
    V, c = ag._bundles[ag._attached_id].value, ag.cfg
    par = [p.T.copy() for m in V.opt.modules for p in m.params.values()]
    v = lambda z: (np.tanh(z @ par[0].T + par[1]) @ par[2].T + par[3])[:, 0]

    def plan(z, k, *_):
        best, Z, n, first, acc = np.full(k, -np.inf), z[None], np.array([[me.hunger]]), None, np.zeros(1)
        for d in range(deep):
            a = np.tile(np.arange(k), len(Z))
            Zs, ns = np.repeat(Z, k, 0), np.repeat(n, k, 0)
            first = a if first is None else np.repeat(first, k)
            Z, n = go(Zs, a, ns)
            acc = np.repeat(acc, k) + c.gamma ** d * c.reward_scale * (np.square(ns).sum(1) - np.square(n).sum(1))
            np.maximum.at(best, first, acc + c.gamma ** (d + 1) * v(Z))
        return int(best.argmax()), 0
    plan.v = v
    return plan


done = []


def asked(ag, land, b):
    if len(done) >= FEW:
        return None
    done.append(b.k)
    clock = [time.time()]
    was = {k: copy.copy(getattr(ag, k)) for k in ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")}
    dice, plan, out, seen = ag.rng.bit_generator.state, ag.plan_fn, {}, []
    ag.learning = False
    W = makers(ag)
    clock.append(time.time())

    def fresh():
        for k in ("h", "h_slow", "prev_action", "prev_needs"):
            setattr(ag, k, copy.copy(was[k]))

    def mover(way):
        def start(me):
            fresh()
            if way == "own":
                def look(z, k, *r):                                         # beside his own choice: what really comes of each move
                    if len(seen) < 150:
                        true = {}
                        truly(ag, me, 1, true)(z, k)
                        if len(true) == k:
                            n2 = []
                            for a in range(k):
                                m = twin(me)
                                m.land.step([a])
                                n2.append(m.hunger)
                            seen.append((z.copy(), me.hunger, np.array([true[a][1] for a in range(k)]), np.array(n2)))
                    return plan(z, k, *r)
                ag.plan_fn = look
            else:
                ag.plan_fn = truly(ag, me, 3) if way == "true" else planner(ag, me, W[way])
            return ag.act
        return start
    for way in ("own", *W, "true"):
        out[way] = dict(got=Q.reach(land, b, mover(way)))
        clock.append(time.time())
    v = planner(ag, b, None).v
    if abs(v(seen[0][0][None])[0] - ag._bundles[ag._attached_id].value.v(seen[0][0])) > 1e-9:
        raise SystemExit("the scorer in here is not his")
    k, tot, foreseen, hit = 4, 0., dict.fromkeys(W, 0.), dict.fromkeys(W, 0)
    for z, hunger, true, n2 in seen:
        tru = 10 * (hunger ** 2 - n2 ** 2) + .97 * v(true)
        apart = true - true.mean(0)
        tot += np.square(apart).sum()
        for w, go in W.items():
            y, n = go(np.repeat(z[None], k, 0), np.arange(k), np.full((k, 1), hunger))
            foreseen[w] += np.square(y - y.mean(0) - apart).sum()
            hit[w] += int((10 * (hunger ** 2 - n[:, 0] ** 2) + .97 * v(y)).argmax() == tru.argmax())
    for w in W:
        out[w].update(foreseen=1 - foreseen[w] / tot, hit=hit[w] / len(seen))
    print('seconds: made ready, then each way:', np.diff(clock).round(1).tolist(), flush=True)
    ag.plan_fn = plan
    for q, x in was.items():
        setattr(ag, q, x)
    ag.rng.bit_generator.state = dice
    return out


if __name__ == "__main__":
    s, t0 = int(sys.argv[1]), time.time()
    steps = int(sys.argv[2]) if len(sys.argv) > 2 else 2_000
    B.Wild, B.asked, B.AGES, B.born = Q.Still, asked, (steps,), born
    r = B.live("law", s, steps)
    B.long.save(OUT / f"{s}.json", r)
    G = [x["asked"][str(steps)] for x in r["lives"] if x["asked"].get(str(steps))]
    print(f"land {s}: {len(G)} Bobs, {time.time() - t0:.0f} s")
    for w in G[0] if G else ():
        print(f"  {w:16s} got there " + " ".join(f"{100 * np.mean([g[w]['got'][i] for g in G]) / Q.TIMES:5.0f}" for i in range(6)) + (f"   foreseen {np.mean([g[w]['foreseen'] for g in G]):+.2f}  best move {100 * np.mean([g[w]['hit'] for g in G]):.0f}" if "hit" in G[0][w] else ""))
