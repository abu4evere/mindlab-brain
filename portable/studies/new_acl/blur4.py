"""Fourth check (29 Dec 2026): what the council proposed in round 1, each learned from the same own 2,000 moments of the same 36 Bobs. Nothing new born.
  python blur4.py land
  practised      his form, learned to the end: every number of the next picture counts alike (as before)
  far 3          three steps in a row imagined from the first, all three compared with what came
  worth 1        besides, what he would expect of the imagined moment has to be what he expects of the real one (V held still)
  worth 3        the same over three steps in a row (ChatGPT)
  only worth 3   that alone, the picture itself does not count
  by error       moments he foresees badly are gone over more often (Grok)
  shared line    one straight line for all moves and what each move adds to it, the second held back more (Gemini: spend it on what the move changes)
  adds ...       (after blur3.py) nothing imagined: what each move adds, one straight line for each move from his own life, out of the smells of this and the last moment and the last move:
                 as logarithm (that is our hand: smells here fall off with the square), raw, as his own wires get them (felt), or as rank: how often in his life it smelled weaker than now
  true1          shown
Each loss is measured against its own spread over his moments, so that no weight has to be picked."""
import json
import sys
import time
import warnings

import inside as I
import numpy as np
from inside import B, Q, _p, copy, felt, truly, twin

warnings.filterwarnings("ignore")
OUT, was_born, STEPS, FEW = B.OUT.parent / "bob_blur4", B.born, 10_000, 4          # FEW: so many Bobs of a land are looked into


def born(*a):
    ag = was_born(*a)
    ag.log, learn = [], ag.learn
    ALL.append(ag)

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


def unroll(P, VP, X, Y, S, K, far, worth):
    """Gradients of: K steps in a row imagined from the first picture. far: does the picture count; worth: does what he expects of it count. S: spreads (each number of the picture and need; of the worth)."""
    z, E, n = X
    B, N, tape, G = len(z), z.shape[1], [], [np.zeros_like(p) for p in P]
    for k in range(K):
        e = E[:, k]
        zl, al, za = z @ P[0].T + P[1], e @ P[2].T + P[3], np.hstack([z, e])
        f = zl * al
        y = f @ P[4].T + P[5] + za @ P[6].T + P[7]
        h = np.tanh(y[:, :N] @ VP[0].T + VP[1])
        tape.append((z, e, zl, al, za, f, y, h))
        z = y[:, :N]
    back = np.zeros((B, N))
    for k in reversed(range(K)):
        z, e, zl, al, za, f, y, h = tape[k]
        t = Y[0][:, k]
        d = 2 * (y - t) / S[0] / (B * y.shape[1] * K) if far else np.zeros_like(y)
        if worth:
            m = n[:, k] + y[:, N:]                                          # hunger after the step, as imagined
            w = 10 * (n[:, k] ** 2 - m ** 2) + .97 * (h @ VP[2].T + VP[3])
            u = 2 * (w - Y[1][:, k]) / S[1] / (B * K)
            d[:, N:] += -20 * m * u
            d[:, :N] += .97 * ((u @ VP[2]) * (1 - h * h)) @ VP[0]
        d[:, :N] += back
        df = d @ P[4]
        for g, x in zip(G, ((df * al).T @ z, (df * al).sum(0), (df * zl).T @ e, (df * zl).sum(0), d.T @ f, d.sum(0), d.T @ za, d.sum(0))):
            g += x
        back = (df * al) @ P[0] + d @ P[6][:, :N]
    return G


def far_adam(P, VP, Z, E, n, T, W, dice, K, far, worth, steps, lr=1e-3, size=32):
    """As adam(), for rows of K moments. The best is taken by the same measure on a tenth of his life that is kept aside, in stretches."""
    P, L = [p.copy() for p in P], len(Z) - K + 1
    aside = np.isin(np.arange(L) // 50, dice.permutation(L // 50 + 1)[:max(1, (L // 50 + 1) // 10)])
    test, train = np.flatnonzero(aside), np.flatnonzero(~aside)
    S = T.var(0) + 1e-9, W.var() + 1e-9
    row = lambda A, i: np.stack([A[i + k] for k in range(K)], 1)
    M, V, best, kept = [np.zeros_like(p) for p in P], [np.zeros_like(p) for p in P], np.inf, P
    for t in range(1, steps + 1):
        i = train[dice.integers(len(train), size=size)]
        for k, g in enumerate(unroll(P, VP, (Z[i], row(E, i), row(n, i)), (row(T, i), row(W, i)), S, K, far, worth)):
            M[k] += .1 * (g - M[k])
            V[k] += .001 * (g * g - V[k])
            P[k] -= lr * (M[k] / (1 - .9 ** t)) / (np.sqrt(V[k] / (1 - .999 ** t)) + 1e-8)
        if t % 250 == 0:
            z, err = Z[test], 0.
            for k in range(K):
                y = his(P, (z, E[test + k]))
                z = y[:, :Z.shape[1]]
                m = n[test + k] + y[:, Z.shape[1]:]
                w = 10 * (n[test + k] ** 2 - m ** 2) + .97 * (np.tanh(z @ VP[0].T + VP[1]) @ VP[2].T + VP[3])
                err += far * (np.square(y - T[test + k]) / S[0]).mean() + worth * (np.square(w - W[test + k]) / S[1]).mean()
            if err < best:
                best, kept = err, [p.copy() for p in P]
    return kept


def by_error(P, X, Y, dice, steps, lr=1e-3, size=32):
    """As adam(), but half of what is gone over is drawn by how badly it was foreseen lately."""
    P, n = [p.copy() for p in P], len(Y)
    aside = dice.permutation(n)
    test, train = aside[:n // 10], aside[n // 10:]
    M, V, best, kept = [np.zeros_like(p) for p in P], [np.zeros_like(p) for p in P], np.inf, P
    for t in range(1, steps + 1):
        if t % 100 == 1:
            c = np.cumsum(np.square(his(P, [x[train] for x in X]) - Y[train]).mean(1))
        i = train[np.r_[dice.integers(len(train), size=size // 2), np.minimum(np.searchsorted(c, dice.random(size // 2) * c[-1]), len(train) - 1)]]
        for k, g in enumerate(his(P, [x[i] for x in X], Y[i])):
            M[k] += .1 * (g - M[k])
            V[k] += .001 * (g * g - V[k])
            P[k] -= lr * (M[k] / (1 - .9 ** t)) / (np.sqrt(V[k] / (1 - .999 ** t)) + 1e-8)
        if t % 250 == 0:
            err = np.square(his(P, [x[test] for x in X]) - Y[test]).mean()
            if err < best:
                best, kept = err, [p.copy() for p in P]
    return kept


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
    emb, S, N = b.adapter.act_emb, len(ag.log[0][0]), ag.cfg.d_z
    k, eye = len(emb), np.eye(len(emb))
    v = planner(ag, None, None).v

    def seen(log):                                                          # a life once more through his present eyes: state = picture, smells now, smells before, move before
        h, prev, last, before, Z = np.zeros(N), None, None, np.zeros(S), []
        for s, n, a, s2, n2 in log:
            h = peek(ag, prev, s, np.zeros(1) if last is None else n - last, h)
            Z.append(np.hstack([h, s, before, np.zeros(k) if prev is None else eye[prev]]))
            prev, last, before = a, n, s
        Z, L = np.array(Z), log[:-1]
        D, n1, n2 = np.array([x[4] - x[1] for x in L]), np.array([x[1] for x in L]), np.array([x[4] for x in L])
        return Z[:-1], np.array([x[2] for x in L]), Z[1:, :N], np.array([x[3] for x in L]), D, 10 * (np.square(n1) - np.square(n2)).sum(1) + ag.cfg.gamma * v(Z[1:, :N])
    mine = seen(ag.log)
    par = lambda opt: [p.T.copy() for m in opt.modules for p in m.params.values()]     # each as (to, from)
    own, need = par(b.model.opt), par(b.head.opt)
    glue = lambda W, U: np.vstack([W, U]) if W.ndim == 2 else np.append(W, U)
    joint = [*own[:4], *(glue(x, y) for x, y in zip(own[4:], need))]        # picture and need in one
    pic = lambda st: st[:, :N]
    soft = lambda s: np.log(np.maximum(s, 0) + 1e-3)
    nose = lambda st: np.hstack([soft(st[:, N:N + 2 * S]), st[:, N + 2 * S:], st[:, N:N + 2 * S]])

    def one(f, st, a):
        x = f(st)
        return np.hstack([x, eye[a], (x[:, :, None] * eye[a][:, None, :]).reshape(len(x), -1)])

    def line(f, data, Y):
        R = []
        for a in range(k):
            w = data[1] == a
            X = np.hstack([f(data[0][w]), np.ones((w.sum(), 1))])
            R.append(np.linalg.solve(X.T @ X + 1e-5 * len(X) * np.diag([1.] * (X.shape[1] - 1) + [1e-4]), X.T @ Y[w]))
        R = np.array(R)
        return lambda st, a: np.einsum("ij,ijk->ik", np.hstack([f(st), np.ones((len(st), 1))]), R[a])

    def net(f, data, Y):
        W = one(f, data[0], data[1])
        m, w, mid, wide = W.mean(0), W.std(0) + 1e-6, Y.mean(0), Y.std(0) + 1e-9
        W = (W - m) / w
        P = adam([dice.normal(0, W.shape[1] ** -.5, (128, W.shape[1])), np.zeros(128), np.zeros((Y.shape[1], 128)), np.zeros(Y.shape[1])], plain, (W,), (Y - mid) / wide, dice, STEPS if data is mine else 2 * STEPS)
        return lambda st, a: plain(P, ((one(f, st, a) - m) / w,)) * wide + mid

    def picture(f):
        def go(st, a, needs):
            y = f(st, a)
            return np.hstack([y[:, :N], st[:, N:]]), np.clip(needs + y[:, N:], 0, 1)
        return go

    def smells(f):
        def go(st, a, needs):
            y = f(st, a)
            s2, n2 = np.maximum(0, st[:, N:N + S] + y[:, :S]), np.clip(needs + y[:, S:], 0, 1)
            z = np.array([peek(ag, int(m), np.ascontiguousarray(q), np.ascontiguousarray(d), np.ascontiguousarray(x)) for q, d, m, x in zip(s2, y[:, S:], a, st[:, :N])])
            return np.hstack([z, s2, st[:, N:N + S], eye[a]]), n2
        return go
    to = lambda d: np.hstack([d[2], d[4]])
    on = lambda d: np.hstack([d[3] - d[0][:, N:N + S], d[4]])
    worth = lambda d: d[5][:, None]
    VP = par(b.value.opt)
    Z, A, T, n = mine[0][:, :N], mine[1], to(mine), np.array([x[1] for x in ag.log[:-1]])
    W = worth(mine)
    go = lambda P: picture(lambda st, a: his(P, (st[:, :N], emb[a])))
    X = np.hstack([Z, np.ones((len(Z), 1))])
    both = np.hstack([X, (X[:, :, None] * eye[A][:, None, :]).reshape(len(X), -1)])
    held = np.r_[np.ones(N) * 1e-5, 1e-9, np.ones((N + 1) * k) * 1e-3] * len(X)      # what each move adds is held back a hundred times more
    R = np.linalg.solve(both.T @ both + np.diag(held), both.T @ T)

    def shared(st, a):
        x = np.hstack([st[:, :N], np.ones((len(st), 1))])
        return np.hstack([x, (x[:, :, None] * eye[a][:, None, :]).reshape(len(x), -1)]) @ R
    if len(done) == 1:                                                      # are the gradients right?
        i, wide, P0 = np.arange(5), (T.var(0) + 1e-9, W.var() + 1e-9), [p.copy() for p in joint]
        rows = lambda M_: np.stack([M_[i + q] for q in range(3)], 1)

        def loss(P):
            z, e = Z[i], 0.
            for q in range(3):
                y = his(P, (z, emb[A[i + q]]))
                z, m = y[:, :N], n[i + q] + y[:, N:]
                w = 10 * (n[i + q] ** 2 - m ** 2) + .97 * v(z)[:, None]
                e += (np.square(y - T[i + q]) / wide[0]).mean() / 3 + (np.square(w - W[i + q]) / wide[1]).mean() / 3
            return e
        g, bad = unroll(P0, VP, (Z[i], rows(emb[A]), rows(n)), (rows(T), rows(W)), wide, 3, 1, 1), 0.
        for q, p in enumerate(P0):
            j = tuple(dice.integers(s) for s in p.shape)
            x = p[j]
            p[j] = x + 1e-5
            up = loss(P0)
            p[j] = x - 1e-5
            bad = max(bad, abs((up - loss(P0)) / 2e-5 - g[q][j]) / (abs(g[q][j]) + 1e-6))
            p[j] = x
        print(f"largest error of a gradient: {bad:.1e}", flush=True)
    more = lambda K, far, worth_: go(far_adam(joint, VP, Z, emb[A], n, T, W, dice, K, far, worth_, STEPS))
    ways = {"practised": go(adam(joint, his, (Z, emb[A]), T, dice, STEPS)), "far 3": more(3, 1, 0), "worth 1": more(1, 1, 1), "worth 3": more(3, 1, 1), "only worth 3": more(3, 0, 1),
            "by error": go(by_error(joint, (Z, emb[A]), T, dice, STEPS)), "shared line": picture(shared)}
    adds = lambda d: (d[5] - v(d[0][:, :N]))[:, None]
    a_ = ag.ways[ag._attached_id]
    feel = lambda s: np.clip((s - a_.felt) @ a_.T.T, -4, 4)                 # as his own wires get the smells
    now, before, move = (lambda st: st[:, N:N + S]), (lambda st: st[:, N + S:N + 2 * S]), (lambda st: st[:, N + 2 * S:])
    known = np.sort(np.array([x[0] for x in ag.log]), 0)
    rank = lambda s: np.stack([np.searchsorted(known[:, j], s[:, j], "right") / len(known) for j in range(S)], 1)      # how often in his life it smelled weaker than this
    two = lambda c: lambda st: np.hstack([c(now(st)), c(before(st)), move(st)])
    raw = lambda s: s
    feats = {"log and raw": nose, "log": two(soft), "log, now only": lambda st: soft(now(st)), "raw": two(raw), "felt": two(feel), "felt, now only": lambda st: feel(now(st)), "rank": two(rank), "rank, now only": lambda st: rank(now(st)),
             "picture and rank": lambda st: np.hstack([pic(st), two(rank)(st)])}
    Q_ = {"adds " + q: line(f, mine, adds(mine)) for q, f in feats.items()}
    return ways, Q_


def planner(ag, me, go, deep=3, state=None):
    """The rule of his planner, all ways followed."""
    V, c = ag._bundles[ag._attached_id].value, ag.cfg
    par = [p.T.copy() for m in V.opt.modules for p in m.params.values()]
    v = lambda z: (np.tanh(z @ par[0].T + par[1]) @ par[2].T + par[3])[:, 0]

    def plan(z, k, *_):
        best, Z, n, first, acc = np.full(k, -np.inf), state(z)[None], np.array([[me.hunger]]), None, np.zeros(1)
        for d in range(deep):
            a = np.tile(np.arange(k), len(Z))
            Zs, ns = np.repeat(Z, k, 0), np.repeat(n, k, 0)
            first = a if first is None else np.repeat(first, k)
            Z, n = go(Zs, a, ns)
            acc = np.repeat(acc, k) + c.gamma ** d * c.reward_scale * (np.square(ns).sum(1) - np.square(n).sum(1))
            np.maximum.at(best, first, acc + c.gamma ** (d + 1) * v(Z[:, :c.d_z]))
        return int(best.argmax()), 0
    plan.v = v
    return plan


done, ALL = [], []


def asked(ag, land, b):
    if len(done) >= FEW:
        return None
    done.append(b.k)
    clock = [time.time()]
    was = {k: copy.copy(getattr(ag, k)) for k in ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")}
    dice, plan, out, seen = ag.rng.bit_generator.state, ag.plan_fn, {}, []
    ag.learning = False
    N, S, eye = ag.cfg.d_z, len(ag.log[0][0]), np.eye(4)
    W, Q_ = makers(ag)
    clock.append(time.time())

    def mover(way):
        def start(me):
            for k in ("h", "h_slow", "prev_action", "prev_needs"):
                setattr(ag, k, copy.copy(was[k]))
            past = [ag.log[-1][0], None, ag.prev_action]                    # smells before, smells now, move before
            state = lambda z: np.hstack([z, past[1], past[0], np.zeros(4) if past[2] is None else eye[past[2]]])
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
                            seen.append((state(z), me.hunger, np.array([true[a][1] for a in range(k)]), np.array(n2)))
                    return plan(z, k, *r)
                ag.plan_fn = look
            elif way in Q_:
                ag.plan_fn = lambda z, k, *_: (int(Q_[way](np.repeat(state(z)[None], k, 0), np.arange(k))[:, 0].argmax()), 0)
            else:
                ag.plan_fn = truly(ag, me, 3 if way == "true" else 1) if way.startswith("true") else planner(ag, me, W[way], 3, state)

            def move(o):
                past[1] = np.array(o.senses, float)
                a = ag.act(o)
                past[0], past[2] = past[1], a
                return a
            return move
        return start
    for way in ("own", *W, *Q_, "true1"):
        out[way] = dict(got=Q.reach(land, b, mover(way)))
        clock.append(time.time())
    v, k, tot, foreseen, hit = planner(ag, None, None).v, 4, 0., dict.fromkeys(W, 0.), dict.fromkeys([*W, *Q_], 0)
    for z, hunger, true, n2 in seen:
        tru = 10 * (hunger ** 2 - n2 ** 2) + .97 * v(true)
        apart = true - true.mean(0)
        tot += np.square(apart).sum()
        st = np.repeat(z[None], k, 0)
        for w, go in W.items():
            y, n = go(st, np.arange(k), np.full((k, 1), hunger))
            y = y[:, :N]
            foreseen[w] += np.square(y - y.mean(0) - apart).sum()
            hit[w] += int((10 * (hunger ** 2 - n[:, 0] ** 2) + .97 * v(y)).argmax() == tru.argmax())
        for w, q in Q_.items():
            hit[w] += int(q(st, np.arange(k))[:, 0].argmax() == tru.argmax())
    for w in hit:
        out[w]["hit"] = hit[w] / len(seen)
    for w in W:
        out[w]["foreseen"] = 1 - foreseen[w] / tot
    print("seconds: made ready, then each way:", np.diff(clock).round(1).tolist(), flush=True)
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
        got = np.mean([g[w]["got"] for g in G], 0) * 100 / Q.TIMES
        print(f"  {w:22s} got there " + " ".join(f"{x:5.0f}" for x in got) + (f"   foreseen {np.mean([g[w]['foreseen'] for g in G]):+.2f}" if "foreseen" in G[0][w] else " " * 17) + (f"  best move {100 * np.mean([g[w]['hit'] for g in G]):.0f}" if "hit" in G[0][w] else ""))
