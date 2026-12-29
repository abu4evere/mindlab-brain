"""What bounds Bob's picture of the next step? (29 Dec 2026, a check on the check lands 77 to 80 and on Bobs already looked into in inside_v1.md; no study, no new Bobs; before the council is asked.)
  python blur2.py land          grown Bobs of that land (2,000 steps); what they lived through is written down on the way
blur.py showed: learning his picture again and again from his own moments helps little, and an ordinary net foresees no more of it than a straight line does. So: is his life too short, is his picture too poor, or can nobody foresee it?
  own                 as he plans
  practised, by move  as in blur.py
  net, many           an ordinary net, learned from the moments of everybody in the land, seen through his eyes (about ten lives)
  nose, nose many     foreseen are the smells, from the raw smells of this and the last moment and the last move; his picture is then made from them as from real smells; learned from his own life, from everybody's
  worth               nothing is imagined: what he expects of each move, learned from his own moments (what the meal brought and how good the moment after it was to him), one straight line for each move
  worth net, many     the same with an ordinary net; from everybody's moments
  worth nose many     the same from the raw smells of this and the last moment, everybody's
  true1, true         shown (inside.py)"""
import json
import sys
import time
import warnings

import inside as I
import numpy as np
from inside import B, Q, _p, copy, felt, truly, twin

warnings.filterwarnings("ignore")
OUT, was_born, STEPS, FEW = B.OUT.parent / "bob_blur2", B.born, 10_000, 4          # FEW: so many Bobs of a land are looked into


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
    lots = [np.concatenate(x) for x in zip(mine, *(seen(g.log) for g in ALL if g is not ag and len(g.log) > 300))]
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
    zp = adam(joint, his, (mine[0][:, :N], emb[mine[1]]), to(mine), dice, STEPS)
    ways = {"practised": picture(lambda st, a: his(zp, (st[:, :N], emb[a]))), "by move": picture(line(pic, mine, to(mine))), "net": picture(net(pic, mine, to(mine))), "net many": picture(net(pic, lots, to(lots))),
            "nose": smells(net(nose, mine, on(mine))), "nose many": smells(net(nose, lots, on(lots)))}
    Q_ = {"worth": line(pic, mine, worth(mine)), "worth net": net(pic, mine, worth(mine)), "worth net many": net(pic, lots, worth(lots)), "worth nose many": net(nose, lots, worth(lots))}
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
    for way in ("own", *W, *Q_, "true1", "true"):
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
        print(f"  {w:16s} got there " + " ".join(f"{x:5.0f}" for x in got) + (f"   foreseen {np.mean([g[w]['foreseen'] for g in G]):+.2f}" if "foreseen" in G[0][w] else " " * 17) + (f"  best move {100 * np.mean([g[w]['hit'] for g in G]):.0f}" if "hit" in G[0][w] else ""))
