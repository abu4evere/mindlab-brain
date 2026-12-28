"""Step 2 of the plan (papers/forgetting_research_plan_v3_2026-12-28.md): is the separate copy built right? No new Bob: practice seeds (1900 on) and old Bobs whose lives are saved.

  python check_build.py old 6     the copied engine with the new switches off lives saved lives of the big test again: every move, hunger, end and the last weights
  python check_build.py new       the new parts against a slow Bob in plain Python that is written from the formulas, copies, frozen copies, removed memories
Any difference stops the study."""
import copy
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
good = []


def say(name, ok, more=""):
    good.append(bool(ok))
    print("ok   " if ok else "WRONG", name, more, flush=True)


# --------------------------------------------------------------------------------------------------------------------- old lives with the switches off
def old(job):
    arm, seed = job
    import bob
    sys.path.insert(0, str(HERE.parent / "half"))
    import run_half as H
    from portable.config import Config, before_here
    from portable.fast import engine

    class Main(engine.FastAgent):
        def __init__(self, kind, seed):
            super().__init__({"here": Config, "today": before_here}[kind](), np.random.default_rng(seed))
        mine = property(lambda s: s._bundles)

        def parts(self, i):
            b = self._bundles[i]
            return {"senses": self.encoder.gru.params, "predictor": b.model.params, "scorer": b.value.params, "need head": b.head.params, "in-and-out part": b.adapter.params}
    engine.LIB, engine._lib, H.K.B.Bob = bob.LIB, None, Main
    out = bob.LIB.parents[1] / "keep_and_return_check" / hashlib.sha256(bob.LIB.read_bytes()).hexdigest()[:12]  # every engine lives them itself
    if not H.R.done(H.R.path(out, arm, seed)):
        H.K.trips(arm, seed, out, H.ROUNDS)
    assert engine._lib is None or Path(engine._lib._name) == bob.LIB
    with np.load(H.R.path(out, arm, seed)) as x, np.load(H.R.path(H.OUT, arm, seed)) as y:
        return arm, seed, all(np.array_equal(x[q], y[q]) for q in ("lives", "moves", "need")), json.loads(str(x["info"]))["weights"] == json.loads(str(y["info"]))["weights"], len(x["moves"])


# --------------------------------------------------------------------------------------------------------------------- the slow Bob, from the formulas
def slow(seed, rule, alpha, beta, eps, share=(.5, .5), dial=False):
    from portable.agent import Agent
    from portable.config import Config
    import dataclasses

    class Slow(Agent):
        """Today's Bob in plain Python; his memory is a list of every moment; surprise p = last error + eps; P = p^alpha / sum; weight = (N P)^-beta / the largest in the batch."""
        def __init__(self):
            super().__init__(dataclasses.replace(Config(), relive="even", replay_size=10 ** 9), np.random.default_rng(seed))
            self.rule, self.first, self.p, self.steps, self.relM, self.relV, self.sumw = rule, 0, [], [], [], [], []
            bob = self

            class Book:                                                                       # takes the place of `replay`
                def add(self, step, priority):
                    bob.steps.append(copy.deepcopy(step)), bob.p.append(bob.err + eps), bob.relM.append(0), bob.relV.append(0), bob.sumw.append(0.0)

                def _moment(self, i):
                    return {**bob.steps[i], "moment": i}

                def sample(self, n):
                    N, dice = len(bob.steps) - bob.first, bob.rng
                    is_old = dice.random(n) < bob.part()
                    m = int(is_old.sum())
                    u = iter(dice.random(m)) if m else iter(())
                    recent = min(500, N)
                    rec = iter(dice.integers(0, recent, size=n - m)) if m < n else iter(())
                    chance = np.array(bob.p[bob.first:]) ** alpha
                    chance /= chance.sum()
                    pick, w = [], np.ones(n)
                    for k in range(n):
                        if not is_old[k]:
                            pick.append(len(bob.steps) - recent + int(next(rec)))
                        elif bob.rule in "EKL":
                            pick.append(bob.first + int(next(u) * N))
                        else:
                            v, cum = next(u), np.cumsum(chance)
                            j = int(np.searchsorted(cum, v, side="right"))
                            w[k] = (N * chance[j]) ** -beta
                            if bob.rule == "X":                                                # what is left of the dice, spread evenly over all moments
                                j = int((v - (cum[j - 1] if j else 0.0)) / chance[j] * N)
                            pick.append(bob.first + j)
                    if bob.rule in "SX" and m:
                        w[is_old] /= w[is_old].max()
                    return [{**self._moment(i), "w": w[k]} for k, i in enumerate(pick)]

                def sample_uniform(self, n):
                    if dial:                                                                  # the same share of old and new for the scorer
                        N, q, out = len(bob.steps) - bob.first, bob.part(), []
                        for u in bob.rng.integers(0, N, size=n):
                            v = (int(u) + 0.5) / N
                            last = min(500, N)
                            out.append(bob.first + int(v / q * N) if v < q else len(bob.steps) - last + int((v - q) / (1 - q) * last))
                        return [self._moment(i) for i in out]
                    return [self._moment(bob.first + int(i)) for i in bob.rng.integers(0, len(bob.steps) - bob.first, size=n)]

                def inner_state(self, i):
                    return bob.steps[i]["h_prev"]

                def refresh_next(self, i, h):
                    if i + 1 < len(bob.steps) and bob.steps[i + 1]["body"] == bob.steps[i]["body"]:
                        bob.steps[i + 1]["h_prev"] = h.copy()
            self.replay = Book()

        def part(self):
            return share["ESKLX".index(self.rule) % 2] if self.rule != "X" else share[1]

        def attach(self, body):
            i = super().attach(body)
            real = self._bundles[i].model
            if not hasattr(real, "first_error"):
                real.first_error, learn = True, real.learn

                def keep(*a):
                    self.err = learn(*a)
                    return self.err
                real.learn = keep
            return i

        def _replay_model_update(self, step):
            b, z, z1, dn = self._replay_encode(step)
            i, a = step["moment"], step["action"]
            err = b.model._grad_pass(z, b.adapter.act_emb[a], z1, dn, b.head)                  # the slope of the squared error; the weight makes it smaller
            for q in (b.model.grads, b.head.grads):
                for g in q.values():
                    g *= step["w"]
            b.model.opt.step(), b.head.opt.step()
            was = b.head._reliability.get(a)
            b.head._reliability[a] = err if was is None else 0.98 * was + 0.02 * err
            self.p[i], self.relM[i], self.sumw[i] = err + eps, self.relM[i] + 1, self.sumw[i] + step["w"]

        def _replay_value_update(self, step):
            super()._replay_value_update(step)
            self.relV[step["moment"]] += 1
    return Slow()


def numbers(ag):
    out = [ag.encoder.gru.params, *ag.encoder.slow.values()]
    for b in ag._bundles.values():
        out += [b.model.params, b.value.params, b.adapter.params, b.head.params, b.heads.action.params, b.heads.blind.params, b.adapter.slow_inp]
    return [a for q in out for a in q.values()]


class Life:
    """Snake and a house, one endless line of boards; `go` lets one Bob live n steps from where this line stands."""
    def __init__(self, seed):
        from portable.worlds.snake import SnakeWorld
        from portable.worlds.two_houses import TwoHouses
        self.w, self.seed, self.k = {"snake": SnakeWorld(size=10, n_apples=2, life=600), "house": TwoHouses()}, seed, 0

    def go(self, bobs, where, n, look=None):
        """Every Bob lives in a world of his own; the same boards. Gives back each one's moves."""
        from portable.body import check_obs
        out = []
        for b in bobs:
            w, k, o, moves = copy.deepcopy(self.w[where]), 0, None, []
            b.attach(self.w[where])
            for t in range(n):
                if o is None or o.done:
                    o, k = check_obs(w.reset(self.seed * 100_000 + self.k * 1000 + k), w), k + 1
                a = b.act(o)
                x = check_obs(w.step(a), w)
                if b.learning:
                    b.learn(o, a, x)
                moves.append(a), look and look(b, t)
                o = x
            out.append(moves)
        self.k += 1
        return out


def new():
    import bob
    from bob import Bob
    A, B, E = 0.7, 0.5, 1e-4
    for rule, share, dial in (("E", (.5, .5), False), ("S", (.3, .8), False), ("X", (.5, .5), False), ("K", (.9, 0.), True), ("L", (1., .1), True)):  # 1. the fast Bob against the slow one; the rule changes on the way
        f, s, L = Bob(1900, rule, A, B, E, share, dial), slow(1900, rule, A, B, E, share, dial), Life(1900)
        same = []
        for where, n, r in (("snake", 900, rule), ("house", 500, rule), ("snake", 400, {"E": "S", "S": "E", "X": "X", "K": "L", "L": "K"}[rule])):
            f.rule = s.rule = r
            x, y = L.go([f, s], where, n)
            same.append(x == y)
        m, w, p = f.notes()
        far = max(float(np.abs(x - y).max()) for x, y in zip(numbers(f), numbers(s)))
        say(f"{rule} {share}, then the other rule: 1,800 moves of the fast and the slow Bob", all(same))
        say("  how often each moment was relived (predictor, scorer)", np.array_equal(m, s.relM) and np.array_equal(f.memory()[1], s.relV), f"{m.sum()} and {f.memory()[1].sum()} times")
        say("  surprise notes, summed weights, all learned numbers", np.abs(p - s.p).max() < 1e-9 and np.abs(w - s.sumw).max() < 1e-6 and far < 1e-9, f"farthest apart {np.abs(p - s.p).max():.0e} {np.abs(w - s.sumw).max():.0e} {far:.0e}")
    for rule, after in (("E", "E"), ("E", "S"), ("S", "E"), ("S", "S"), ("K", "L"), ("L", "K")):  # 2. two copies live the same life, also when the rule changes at the split
        b, L = Bob(1901, rule, share=(.9, .1) if rule in "KL" else (.5, .5), dial=rule in "KL"), Life(1901)
        L.go([b], "snake", 1500), L.go([b], "house", 700)
        c, d = b.twin(), b.twin()
        was = b.fingerprint(), b.notes()[0].sum()
        c.rule = d.rule = after
        x, y = L.go([c, d], "snake", 1200)
        say(f"copies {rule} then {after}: the same moves, notes and last brain", x == y and c.fingerprint() == d.fingerprint() and all(np.array_equal(p, q) for p, q in zip(c.notes(), d.notes())))
        say("  the Bob they were copied from did not change", was == (b.fingerprint(), b.notes()[0].sum()))
        b.rule = after
        L.k -= 1
        z, = L.go([b], "snake", 1200)
        say("  he himself then lives the life of his copies", z == x and b.fingerprint() == c.fingerprint())
    b, L = Bob(1902), Life(1902)                                                              # 3. a copy that does not learn: brain and curiosity's records stay; his curiosity still pulls
    L.go([b], "snake", 2500)
    lp = lambda q: repr([(i, sorted(v._visits.items()), sorted(v._tried_at.items()), v.max_felt, [None if p is None else p.tolist() for p in v._protos]) for i, v in ((i, u.lp) for i, u in q._bundles.items())])
    c, was, pulls = b.twin(), lp(b), []
    c.learning, w0 = False, [a.copy() for a in c.arrays]
    plain = c.plan_fn
    c.plan_fn = lambda z, n, e, m, v, nd, pull, cfg, rng: (pulls.append([pull(a) for a in range(n)]), plain(z, n, e, m, v, nd, pull, cfg, rng))[1]
    L.go([c], "snake", 600)
    say("a frozen copy: no learned number and no record of curiosity moved in 600 steps", all(np.array_equal(p, q) for p, q in zip(w0, c.arrays)) and lp(c) == was)
    say("  his curiosity pulls", np.abs(pulls).max() > 0 and len(pulls) == 600, f"in {np.mean(np.abs(pulls).max(1) > 0):.0%} of the steps")
    d = b.twin(memory=False)
    d.learning = d.curious = False
    L.k -= 1
    seen, plain = [], d.plan_fn
    d.plan_fn = lambda z, n, e, m, v, nd, pull, cfg, rng: (seen.append([pull(a) for a in range(n)]), plain(z, n, e, m, v, nd, pull, cfg, rng))[1]
    L.go([d], "snake", 600)
    say("an exam copy: no learning, no curiosity", np.abs(seen).max() == 0 and all(np.array_equal(p, q) for p, q in zip(w0, d.arrays)))
    for rule in "ES":                                                                         # 4. a copy without his school memories never relives one
        b, L = Bob(1903, rule), Life(1903)
        L.go([b], "snake", 1200), L.go([b], "house", 800)
        c = b.twin()
        c.forget_before(1200)
        before = c.notes()[0], c.memory()[1]
        L.go([c], "snake", 600)
        gone = [int((x[:1200] - y[:1200]).sum()) for x, y in zip((c.notes()[0], c.memory()[1]), before)]
        kept = [int((x[1200:2000] - y[1200:2000]).sum()) for x, y in zip((c.notes()[0], c.memory()[1]), before)]
        say(f"school memories taken away under {rule}: relived again", gone == [0, 0] and min(kept) > 0, f"{gone} from school, {kept} from the time away")
    b, L = Bob(1904, "K", share=(1., 0.), dial=True), Life(1904)                              # 5. a gap: a copy without the memories of the time away; the others come evenly
    L.go([b], "snake", 1200), L.go([b], "house", 800)
    c, d, e = b.twin(), b.twin(), b.twin()
    c.forget_between(1200, 2000), d.forget_between(2000, 2000), e.forget_before(2000)
    before = c.notes()[0], c.memory()[1]
    L.go([b, c, d, e], "snake", 900)
    say("a gap of no length changes nothing", b.fingerprint() == d.fingerprint() and b.fingerprint() != c.fingerprint())
    for name, x, y in zip(("predictor", "scorer"), (c.notes()[0], c.memory()[1]), before):
        x = x.astype(float)
        x[:len(y)] -= y
        n = np.array([x[:400].sum(), x[400:800].sum(), x[800:1200].sum()])
        say(f"memories of the time away taken away, {name}: relived again", x[1200:2000].sum() == 0 and x[2000:].sum() > 0 and abs(n / n.mean() - 1).max() < .1, f"{int(x[1200:2000].sum())} from away; three parts of school {n.astype(int).tolist()}, home {int(x[2000:].sum())}")
    x = e.notes()[0].astype(float)
    x[:2000] -= before[0]
    say("without both: only what he lives from now on", x[:2000].sum() == 0 and x[2000:].sum() == 900 * 16, f"{int(x[2000:].sum())}")
    b, L = Bob(1905, "K", share=(1., 0.), dial=True), Life(1905)                              # 6. passed over: the others are relived as often as with all memories
    L.go([b], "snake", 1200), L.go([b], "house", 800)
    c, d, e = b.twin(), b.twin(), b.twin()
    c.forget_between(1200, 2000, skip=True), d.forget_between(2000, 2000, skip=True)
    before = c.notes()[0], c.memory()[1]
    L.go([b, c, d], "snake", 900)
    say("passed over, a gap of no length changes nothing", b.fingerprint() == d.fingerprint() and b.fingerprint() != c.fingerprint())
    for name, x, y, z in zip(("predictor", "scorer"), (c.notes()[0], c.memory()[1]), (b.notes()[0], b.memory()[1]), before):
        x, y = x.astype(float), y.astype(float)
        x[:len(z)] -= z
        y[:len(z)] -= z
        say(f"memories of the time away passed over, {name}: none of them, the others exactly as with all", x[1200:2000].sum() == 0 and y[1200:2000].sum() > 0 and abs(x[:1200].sum() - y[:1200].sum()) == 0 and x[2000:].sum() == y[2000:].sum(),
            f"with all {[int(y[i:j].sum()) for i, j in ((0, 1200), (1200, 2000), (2000, 2900))]}, passed over {[int(x[i:j].sum()) for i, j in ((0, 1200), (1200, 2000), (2000, 2900))]}")
    f, g = e.twin(), e.twin()                                                                 # 7. exchanged: two copies who lived apart exchange the moments of that time, and only those
    f.rule = g.rule = "L"
    L.go([f], "house", 700), L.go([g], "house", 700)
    x, y, w = [f.moment(i) for i in range(2700)], [g.moment(i) for i in range(2700)], (f.fingerprint(), g.fingerprint())
    f1, g1 = f.twin(), g.twin()
    f1.swap_moments(g1, 2000, 2700)
    say("exchanged: each has the other's moments of that time and his own of before; weights and short-term state as they were", [f1.moment(i) for i in range(2700)] == x[:2000] + y[2000:] and [g1.moment(i) for i in range(2700)] == y[:2000] + x[2000:]
        and x[:2000] == y[:2000] and x[2000:] != y[2000:] and w == (f1.fingerprint(), g1.fingerprint()) and [f.moment(i) for i in range(2700)] == x)
    f2, g2 = f1.twin(), g1.twin()
    f2.swap_moments(g2, 2000, 2700)
    for q in (f, g, f1, g1, f2, g2):
        q.rule = "K"
    L.go([f, f1, f2], "snake", 600), L.go([g, g1, g2], "snake", 600)
    say("  exchanged twice: he lives the life of one who never exchanged; exchanged once: another life", f.fingerprint() == f2.fingerprint() != f1.fingerprint() and g.fingerprint() == g2.fingerprint() != g1.fingerprint())


if __name__ == "__main__":
    if sys.argv[1] == "old":
        S = [int(s) for s in np.random.default_rng(28).choice(np.arange(4336, 5056), 6, replace=False)]
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for a, s, x, y, n in ex.map(old, [("here", s) for s in S] + [("today", s) for s in S[:3]]):
                say(f"old Bob {s} ({a}), {n} steps: moves, hunger and ends; last weights", x and y)
    else:
        new()
    print("ALL OK" if all(good) else f"{good.count(False)} WRONG")
