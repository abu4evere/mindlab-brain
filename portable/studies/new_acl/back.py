"""If he wished to be back at a moment of his own life, could he get there? (design/portable_brain/back_v1.md). A look into grown Bobs; nothing is changed in them. What line and steps know is laid by us through what he lived.
The lives are those of the hunting Bobs of "law" (bob_hunts.py). At 1,600, 1,680, 1,760, 1,840, 1,920 and 2,000 steps a copy of him goes on in a copy of his land, from where he stands and as he is; the others and the animals stand still there. A moment he lived 1, 2, 3, 5 or 10 steps ago
is named by a smell and by nothing else: "then" what he smelled then; "now" what he would smell there now, if he stood there as he stood then (the others have moved on since, so it is not the same). He takes the move after which, three steps deep, he would smell most nearly the same. There = he stands on the cell where he stood then. Time: three times the shortest way.
  own       he imagines what he would smell with the picture he has (he uses it only for his curiosity)
  line      the picture is one straight line for each move, laid through his own life
  steps     no picture: one straight line for each move, laid through his own life, says how many steps it still was from a smell to another smell he came to within 10 steps; he takes the move with the fewest
  true      he is shown what he would smell
  wrong     (own, line, steps) he is given the smell of some other moment of his life; counted is still the first place
  dice      moves by dice
He is asked only at ages that are a multiple of 16: every 16 steps his senses part has learned from what it had gathered; asked in between, he would lose what is gathered and not yet learned.
  python back.py check        python back.py run workers 900 948        python back.py show 900 948"""
import json
import sys
import time

import inside as I
import numpy as np
from blur import his, peek
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from inside import B, Q, copy, twin

OUT, AGES, AGO, WAYS = B.OUT.parent / "bob_back", (1_600, 1_680, 1_760, 1_840, 1_920, 2_000), (1, 2, 3, 5, 10), (
    "own then", "line then", "steps then", "true then", "own now", "line now", "steps now", "true now", "own wrong", "line wrong", "steps wrong", "dice")
file, was_born, KEEP = lambda s: OUT / f"{s}.json", B.born, ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")


def born(*a):
    """He, and somebody who writes down what he lives through."""
    ag = was_born(*a)
    ag.log, learn, attach = [], ag.learn, ag.attach

    def noted(before, a, after):
        ag.log.append((np.array(before.senses, float), a, np.array(after.senses, float), ag.me.at, ag.me.heading))
        learn(before, a, after)

    def known(b):
        ag.me = b
        return attach(b)
    ag.learn, ag.attach = noted, known
    return ag


def pictures(ag):
    """Two pictures of what a move brings to his nose. Each takes rows of (inner state, smells, smells before, move before) and a move for each, and gives the next rows."""
    b, S = ag._bundles[ag._attached_id], len(ag.log[0][0])
    par = [p.T.copy() for m in b.heads._opt_action.modules for p in m.params.values()]
    emb, k = b.adapter.act_emb, len(b.adapter.act_emb)
    X, A, Y = np.array([x[0] for x in ag.log]), np.array([x[1] for x in ag.log]), np.array([x[2] for x in ag.log])
    P, W = np.vstack([X[:1], X[:-1]]), np.append(-1, A[:-1])
    m = X.mean(0) + 1e-9
    f = lambda x: x / (x + m)
    see = lambda x, p, w: np.hstack([f(x), f(p), np.vstack([np.eye(k), np.zeros(k)])[w], np.ones((len(x), 1))])
    F, T, R = see(X, P, W), f(Y), []
    mid, wide = F[:, :-1].mean(0), F[:, :-1].std(0) + 1e-6
    std = lambda F: np.hstack([(F[:, :-1] - mid) / wide, F[:, -1:]])
    F = std(F)
    for a in range(k):
        x, y = F[A == a], T[A == a] - f(X[A == a])                          # what the move changes
        R.append(np.linalg.solve(x.T @ x + np.diag(np.r_[np.full(x.shape[1] - 1, 1e-4 * len(x)), 1e-9]) + 1e-9 * np.eye(x.shape[1]), x.T @ y))
    R = np.array(R)

    def own(rows, a):
        y = his(par, (rows[0], emb[a]))
        s = np.maximum(y[:, :S], 0)
        z = np.array([peek(ag, int(i), np.ascontiguousarray(q), np.ascontiguousarray(d), np.ascontiguousarray(x)) for i, q, d, x in zip(a, s, y[:, S:], rows[0])])
        return z, s, rows[1], a

    def line(rows, a):
        t = np.clip(f(rows[1]) + np.einsum("ij,ijk->ik", std(see(rows[1], rows[2], rows[3])), R[a]), 0, 1 - 1e-6)
        return rows[0], m * t / (1 - t), rows[1], a

    def apart(x, p, g):
        """What there is to go by: the smells, how they just changed, how the wished one differs, and that difference beside the one between his nostrils and the last change."""
        u, v, w = f(x)[:, :-2], f(p)[:, :-2], f(g)[:, :-2]
        n = u.shape[1] // 2
        side, off = u[:, n:] - u[:, :n], (w - u)[:, :n] + (w - u)[:, n:]
        return np.hstack([u, u - v, w - u, off * side, off * (u - v)[:, :n], off * (u - v)[:, n:], off * off, np.ones((len(u), 1))])
    pairs = [(np.arange(len(X) - j), j) for j in range(1, 11)]
    i, g, y = np.concatenate([q for q, _ in pairs]), np.concatenate([q + j for q, j in pairs]), np.concatenate([np.full(len(q), float(j)) for q, j in pairs])
    G = apart(X[i], P[i], X[g])
    mid2, wide2 = G[:, :-1].mean(0), G[:, :-1].std(0) + 1e-6
    std2 = lambda G: np.hstack([(G[:, :-1] - mid2) / wide2, G[:, -1:]])
    G, C = std2(G), []
    for a in range(k):
        x, q = G[A[i] == a], y[A[i] == a]
        C.append(np.linalg.solve(x.T @ x + np.diag(np.r_[np.full(x.shape[1] - 1, 1e-3 * len(x)), 1e-9]) + 1e-9 * np.eye(x.shape[1]), x.T @ q))
    C = np.array(C)
    steps = lambda s, p, goal: int((C @ std2(apart(s[None], p[None], goal[None]))[0]).argmin())
    return own, line, f, steps


def there(nose, f, goal, deep, k, start):
    """The first move of the way that comes nearest to the smell; of equal ways the shorter one."""
    best, rows, first, g = np.full(k, np.inf), start, None, f(goal)[:-2]
    for d in range(deep):
        a = np.tile(np.arange(k), len(rows[1]))
        first = a if first is None else np.repeat(first, k)
        rows = nose(tuple(np.repeat(x, k, 0) for x in rows), a)
        np.minimum.at(best, first, np.square(f(rows[1])[:, :-2] - g).sum(1) + 1e-7 * d)
    return int(best.argmin())


def shown(me, f, goal, deep, k):
    best, g = np.full(k, np.inf), f(goal)[:-2]

    def go(m, first, d):
        for a in range(k):
            t = twin(m)
            o = t.land.step([a])
            if t.ended:
                continue
            i = a if first is None else first
            best[i] = min(best[i], np.square(f(o[0].senses[None])[0, :-2] - g).sum() + 1e-7 * d)
            if d + 1 < deep:
                go(t, i, d + 1)
    go(me, None, 0)
    return int(best.argmin())


def still(land, b, dice):
    """A copy of him in a copy of the land in which everybody else stands still: the others are put there as things that smell as they do."""
    f, me = copy.copy(land), copy.copy(b)
    f.__dict__.update({q: v.copy() for q, v in land.__dict__.items() if isinstance(v, np.ndarray)})
    f.frozen, f._dice, f._dice2, f._life, f.wild = True, *(np.random.default_rng([*dice, j]) for j in range(4))
    f._noses, f._near, f.buried, f.was, f.gone, f.beasts = None, None, dict(land.buried), {}, dict(land.gone), [copy.copy(x) for x in land.beasts]
    rest = [x for x in land.bodies if x is not b and not x.ended]
    if rest:
        f.stones = np.vstack([land.stones, [x.at for x in rest]])
        f.stone_smell = np.vstack([land.stone_smell, [land.laws.scent * x.scent for x in rest]])
    f.laws = replace(land.laws, birth=np.inf)                               # nobody is born in the copy
    me.land, me.belly, me._dice, f.bodies = f, list(b.belly), np.random.default_rng([*dice, 9]), [me]
    return me


def asked(ag, land, b):
    was, dice, plan = {q: copy.copy(getattr(ag, q)) for q in KEEP}, ag.rng.bit_generator.state, ag.plan_fn
    ag.learning, k, out = False, b.n_actions, []
    own, line, f, steps = pictures(ag)
    d = np.random.default_rng([land.seed, 78, b.k, b.t])
    # moment i of the log: what he smelled before move i; where he stood then = where move i - 1 had brought him
    n = len(ag.log)
    for ago in AGO:
        i = n - ago
        at, head, goal = ag.log[i - 1][3], ag.log[i - 1][4], ag.log[i][0]
        if at == b.at:
            out.append(None)
            continue
        other = ag.log[int(d.integers(1, n - 20))][0]
        me = still(land, b, [land.seed, 79, b.k, b.t, ago])
        if ago == 1 and not np.allclose(me._obs().senses, b._obs().senses, rtol=1e-9):
            raise SystemExit("in the copy it does not smell as in the land")
        me.at, me.heading = at, head
        row, far, fresh = {}, None, np.array(me._obs().senses, float)
        for way in WAYS:
            me = still(land, b, [land.seed, 79, b.k, b.t, ago])
            f_, me.goal = me.land, at
            far = far or I.far(me)[0]
            for q in KEEP[:4]:
                setattr(ag, q, copy.copy(was[q]))
            o, last, got, g = me._obs(), ag.log[-1][0], 0, np.random.default_rng([land.seed, 81, b.k, b.t, ago])
            for t in range(3 * far):
                s = np.array(o.senses, float)
                if way == "dice":
                    a = int(g.integers(k))
                else:
                    how, what = way.split()
                    want = {"then": goal, "now": fresh, "wrong": other}[what]
                    if how == "true":
                        ag.plan_fn = lambda z, *_: (shown(me, f, want, 3, k), 0)
                    elif how == "steps":
                        ag.plan_fn = lambda z, *_: (steps(s, last, want), 0)
                    else:
                        nose = line if how == "line" else own
                        ag.plan_fn = lambda z, *_: (there(nose, f, want, 3, k, (z[None].copy(), s[None], last[None], np.array([-1 if ag.prev_action is None else ag.prev_action]))), 0)
                    a = ag.act(o)
                last, o = s, f_.step([a])
                if me.at == at:
                    got = t + 1
                    break
                if me.ended:
                    break
                o = o[0]
            row[way] = got
        out.append(dict(far=far, got=row))
    ag.plan_fn = plan
    for q, x in was.items():
        setattr(ag, q, x)
    ag.rng.bit_generator.state = dice
    return out


def lives(s, steps=2_000, ages=AGES):
    B.Wild, B.asked, B.AGES, B.born = Q.Still, asked, ages, born
    return B.live("law", s, steps)


def one(s):
    r = lives(s)
    B.long.save(file(s), r)
    return s, r


def check(part):
    if part == "1":                                                         # he and his land are left as they were: the life goes on as if nobody had asked
        paths, step = [], Q.Still.step

        def noted(self, moves):
            o = step(self, moves)
            if not self.frozen:
                paths[-1].append([(b.k, b.at, b.hunger, b.fat) for b in self.bodies])
            return o
        Q.Still.step = noted
        for ages in ((), (160, 208)):
            paths.append([])
            lives(79, 260, ages=ages)
        print("asked at 160 and 208, he lives on as if not asked, 260 steps:", paths[0] == paths[1], len(paths[0]))
    else:
        s, t0 = int(sys.argv[3]), time.time()
        r = lives(s, 1_120, ages=(1_040, 1_120))
        G = [q for x in r["lives"] for a in x["asked"].values() for q in [a]]
        print(f"land {s}, 1,120 steps: {time.time() - t0:.0f} s, asked {len(G)} times")
        table([G])


def table(L):
    """L: for each land the answers. Of 100: how often he got there."""
    print(f"{'steps ago':12s}{'times':>7s}{'the way':>9s}" + "".join(f"{w:>12s}" for w in WAYS))
    for i, ago in enumerate(AGO):
        q = [g[i] for G in L for g in G if g[i]]
        if q:
            print(f"{ago:<12d}{len(q):7d}{np.mean([x['far'] for x in q]):9.1f}" + "".join(f"{100 * np.mean([x['got'][w] > 0 for x in q]):12.0f}" for w in WAYS))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check(a[1])
    elif a[0] == "run":
        jobs, t0 = [s for s in range(int(a[2]), int(a[3])) if not file(s).exists()], time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, s) for s in jobs]), 1):
                s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} land {s}: {r['alive']} alive, {r['seconds']:.0f} s; {i} of {len(jobs)}, about {(time.time() - t0) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("BACK DONE", flush=True)
    else:
        L = [[g for x in json.loads(file(s).read_text())["lives"] for g in x["asked"].values()] for s in range(int(a[1]), int(a[2])) if file(s).exists()]
        print(f"{len(L)} lands, {sum(map(len, L))} times asked\n\nof 100 times he got there")
        table(L)
        pick = np.vstack([np.arange(len(L)), np.random.default_rng(0).integers(len(L), size=(10_000, len(L)))])

        def of(way, i):
            """Rows: lands thrown again (first the true ones). i: which of the five, None: all together."""
            q = [[x["got"][way] > 0 for g in G for x in (g if i is None else g[i:i + 1]) if x] for G in L]
            return 100 * np.array([sum(x) for x in q], float)[pick].sum(1) / np.array([len(x) for x in q], float)[pick].sum(1)

        def line(name, x, y):
            print(f"{name:62s}" + "".join(f"{v[0]:+6.1f} [{np.percentile(v[1:], .5):+5.1f}, {np.percentile(v[1:], 99.5):+5.1f}]" + ("*" if np.percentile(v[1:], .5) > 0 else " ") for v in (of(x, i) - of(y, i) for i in (*range(5), None))))
        print(f"\n{'steps ago':62s}" + "".join(f"{str(x):>23s}" for x in (*AGO, 'all')))
        for q in (("HE CAN GET BACK: his picture, then, minus wrong", "own then", "own wrong"), ("  the same against dice", "own then", "dice"), ("  his picture, now, minus wrong", "own now", "own wrong"),
                  ("THE SMELL NAMES THE PLACE: true then minus dice", "true then", "dice"), ("THE MEMORY IS STALE: true now minus true then", "true now", "true then"), ("HIS PICTURE IS TOO COARSE: true now minus own now", "true now", "own now"),
                  ("THE SAME LIFE COULD TEACH MORE: line now minus own now", "line now", "own now"), ("  steps now minus own now", "steps now", "own now"), ("  line now minus line wrong", "line now", "line wrong"), ("  steps now minus steps wrong", "steps now", "steps wrong")):
            line(*q)
