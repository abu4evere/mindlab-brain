"""Look 9 (24 Dec 2026): the hole. He is home again and lives on, learning. Does he keep what he brought home? Old numbers only, little world of four_foods.py. Not a test, no rule.
  python living_look.py 6 a|b [other]    a = 4024-4047, b = 4000-4023; other = at home V and W are the other way round: what he brought home is wrong

Home 3,000 steps (X, Y), B 6,000 (X, Y the other way round; V, W new), home again 3,000 with V and W there too, learning on. Exams (learning off, 40 rooms) on the first day, after 300, 1,000 and 3,000 steps.
Two voices as in look 8. While they live on, the old self LEARNS from everything he meets, but he only SPEAKS about senses he knows; the helper (the one back from B) speaks about the others and does not learn.
When does the old self know a sense? (At once, after it spoke once at home, is the old self alone: checked, move by move.) Three ways: after 100 of his own moments; when he foretells what he feels better than the helper does; never."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import voices_look as V

K, H, R = V.K, V.H, V.R
OTHER = "other" in sys.argv or os.environ.get("OTHER") == "1"
if OTHER:
    os.environ["OTHER"] = "1"
AGES = (0, 300, 1_000, 3_000)
ARMS = ("the old self alone", "today's Bob, back from B", "helper leaves after 100 moments", "helper leaves when he is less right", "helper never leaves", "never away")


def feels(ag, z, a):
    """What his need head says this move will feel like."""
    p, h, e = (ag.parts(0)[q] for q in ("predictor", "need head", "in-and-out part"))
    e = e["act_emb"][a]
    f = (z @ p["lin_z.W"] + p["lin_z.b"]) * (e @ p["lin_a.W"] + p["lin_a.b"])
    return (f @ h["lin_on.W"] + h["lin_on.b"] + np.r_[z, e] @ h["lin_sn.W"] + h["lin_sn.b"]).item()


class Pair:
    """The old self with a helper. `way`: 1 or 100 = moments until a sense is his own; "right" = the better foreteller; None = never."""

    def __init__(self, L, film, helper, way):
        self.L, self.help, self.way = L, helper, way
        self.me = V.Player(L)
        self.me.wake(), helper.wake()
        self.own = np.array([f[0] != 0 for f in film]).sum(0)  # moments in which each sense spoke, at home
        self.ever, self.n, self.m, self.q = self.own > 0, np.zeros(48), np.zeros(48), np.zeros(48)
        self.pairs = [(a, L.ag.parts(0)[q][n]) for q in H.ALL for n, a in self.me.c.parts(0)[q].items()]
        self.known, self.left, self.two, self.bites = self.ever.copy(), np.full(48, -1), False, []

    def judge(self, t):
        if self.way == "right":
            sd = np.sqrt(np.maximum(self.q / np.maximum(self.n, 1) - (self.m / np.maximum(self.n, 1)) ** 2, 0) / np.maximum(self.n, 1))
            now = (self.n >= 20) & (self.m / np.maximum(self.n, 1) > 2 * sd)
        else:
            now = self.own >= self.way if self.way else np.zeros(48, bool)
        now = self.known | now
        self.left[now & ~self.known] = t
        self.known = now

    def alone(self):
        return not (self.own[~self.known] > 0).any()

    def live(self, steps, t0):
        L, ag, w, n = self.L, self.L.ag, self.L.world, 0
        real = ag.plan_fn

        def both(z, k, emb, m, v, needs, bonus, cfg, rng):
            if self.alone():
                self.help.hear(self.o, ~self.known)
                return real(z, k, emb, m, v, needs, bonus, cfg, rng)
            for a, b in self.pairs:  # the speaker has the weights the old self has now
                a[...] = b
            c, pull = self.me.c, np.array([bonus(a) for a in range(k)])
            s = self.me.hear(self.o, self.known) + pull
            x = self.help.hear(self.o, ~self.known)
            if (self.o.senses * ~self.known).any():
                s = s + x
            return int(s.argmax()), 0

        ag.plan_fn = both
        while n < steps:
            w.look, w.good = L.houses[0]
            k = L.k[2] = L.k.get(2, -1) + 1
            w.twin, w.kinds = False, K.BOTH
            o = w.reset(R.room(L.seed, 2, k))
            while not o.done and n < steps:
                self.o = o
                self.own += o.senses != 0
                self.judge(t0 + n)
                two = not self.alone()
                if not two or not self.two:
                    for q in R.STATE:
                        setattr(self.me.c, q, V.copy.deepcopy(getattr(ag, q)))
                self.two = two
                a = ag.act(o)
                x = w.step(a)
                if two:
                    felt = x.needs[0] - o.needs[0]
                    d = o.senses * ((feels(self.help.c, self.help.c.z, a) - felt) ** 2 - (feels(ag, ag.z, a) - felt) ** 2)
                    self.n += o.senses != 0
                    self.m += d
                    self.q += d * d
                    self.me.c.prev_action = a
                self.help.c.prev_action = a
                ag.learn(o, a, x)
                self.bites.append(-1 if w.ate < 0 else 2 * (w.ate >= 2) + w.right(w.ate))
                o, n = x, n + 1
        ag.plan_fn = real

    def exam(self, kinds):
        p = V.Player(self.L)
        if self.two:
            p.day = {q: V.copy.deepcopy(getattr(self.me.c, q)) for q in R.STATE}, None
        return V.exam(self.L, [p, self.help], [self.known, ~self.known], kinds, None, True)


def bob(seed):
    def young():
        L = K.Life(seed)
        return L, L.live(0, 0, K.HOME, K.OLD)

    def turn(L):
        if OTHER:
            L.world.good_new ^= 1
            L.test.good_new ^= 1
        return L

    def ages(exam, live):
        out = []
        for i, t in enumerate(AGES):
            if t:
                live(t - AGES[i - 1], AGES[i - 1])
            out.append([exam(kinds) for _, kinds in V.ROOMS])
        return out

    def single(L):
        b, w = [], L.world
        out = ages(lambda kinds: V.exam(L, [V.Player(L)], [np.ones(48)], kinds, None), lambda n, _: b.extend(-1 if f[5] < 0 else 2 * (f[5] >= 2) + w.right(f[5]) for f in L.live(0, 2, n, K.BOTH)))
        bites.append(b)
        return out

    res, left, bites = [], [], []
    A, _ = young()
    B, _ = young()
    B.live(1, 1, K.AWAY, K.BOTH)
    N, _ = young()
    N.live(0, 2, K.AWAY, K.BOTH)
    helper = V.Player(B)
    res.append(single(turn(A)))
    res.append(single(turn(B)))
    for way in (100, "right", None):
        L, film = young()
        P = Pair(turn(L), film, helper, way)
        res.append(ages(P.exam, P.live))
        bites.append(P.bites)
        left.append(P.left[[6 * r + f for r in range(8) for f in (4, 5)]])
    res.append(single(turn(N)))
    return np.array(res), np.array(left), np.array(bites)


if __name__ == "__main__":
    seeds = range(4024, 4048) if sys.argv[2] == "a" else range(4000, 4024)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X, left, bites = zip(*ex.map(bob, seeds))
    X, left, bites = np.array(X), np.array(left), np.array(bites)  # Bob, arm, age, kind of room, room, (first bite, steps)
    B = 100 * ((X[..., 0] == 1).mean(-1) - (X[..., 0] == 0).mean(-1))
    print(f"{len(X)} Bobs ({seeds[0]}-{seeds[-1]})" + (", V and W the other way round at home" if OTHER else "") + ". Balance at home, first day / after 300 / 1,000 / 3,000 steps back home.")
    for name, pick in (("middle of old and new foods", lambda b: b[..., :2].mean(-1)), ("old foods", lambda b: b[..., 0]), ("new foods", lambda b: b[..., 1]), ("all four in one room", lambda b: b[..., 2])):
        print(name)
        for i, arm in enumerate(ARMS):
            print(f"   {arm:36s}" + "".join(f"{H.show(H.interval(pick(B[:, i, j]))):24s}" for j in range(4)))
        for i in range(2, 5):
            print(f"      {ARMS[i] + ', minus the old self alone':62s}" + "".join(f"{H.show(H.interval(pick(B[:, i, j]) - pick(B[:, 0, j]))):24s}" for j in range(4)))
    for i, w in ((1, "after 100 moments"), (2, "less right")):
        v = left[:, i - 1]
        print(f"helper leaves, {w}: a sense of the new foods is handed over after (steps, middle) {np.median(v[v >= 0]) if (v >= 0).any() else -1:.0f}; handed over by 3,000: {100 * (v >= 0).mean():.0f}%; by 300: {100 * ((v >= 0) & (v < 300)).mean():.0f}%")
    print("bites of new foods while he lives, good / bad per Bob, in the first 300, 1,000 and 3,000 steps back home")
    for i, arm in enumerate(ARMS):
        print(f"   {arm:36s}" + "".join(f"{(bites[:, i, :t] == 3).sum(1).mean():5.1f} / {(bites[:, i, :t] == 2).sum(1).mean():5.1f}      " for t in AGES[1:]))
