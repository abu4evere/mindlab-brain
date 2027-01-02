"""Another kind of learner in the rooms of the steps in between (design/plain_learner_v1.md): a plain Q-network. It has no model of the world, no imagination, no curiosity and no memory of the last steps;
it learns what each move is worth from the change of hunger (Mnih et al. 2015, double as in van Hasselt et al. 2016), from a store of 5,000 moments.
  python plain.py try ARM LEVEL N | check | run WORKERS"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import steps
from count_mend import measures

OUT, BOBS = steps.fair.ROOT / "portable/output/plain_learner", range(71_000_240, 71_000_288)
ARMS = ("single", "wide", "wide_store", "bank", "told")
HIDDEN, STORE, BATCH, GAMMA, LR, EPS, TARGET = 64, 5000, 32, .95, 1e-3, .05, 250


class Net:
    """Two hidden layers. Out come the worth of each move and, beside it, the change of hunger it expects at once (only the bank uses that)."""

    def __init__(self, n_in, hidden, rng, store=STORE):
        sizes = [n_in, hidden, hidden, 6]
        self.p = [x for a, b in zip(sizes, sizes[1:]) for x in (rng.normal(0, np.sqrt(2 / a), (a, b)).astype(np.float32), np.zeros(b, np.float32))]
        self.p[4] *= .1
        self.m, self.v, self.n = [np.zeros_like(x) for x in self.p], [np.zeros_like(x) for x in self.p], 0
        self.old, self.rng, self.k, self.store = [x.copy() for x in self.p], rng, 0, store
        self.S, self.A, self.R, self.T, self.D = np.zeros((store, n_in), np.float32), np.zeros(store, int), np.zeros(store, np.float32), np.zeros((store, n_in), np.float32), np.zeros(store, np.float32)

    def out(self, x, p=None):
        p = p or self.p
        self.h1 = np.maximum(x @ p[0] + p[1], 0)
        self.h2 = np.maximum(self.h1 @ p[2] + p[3], 0)
        return self.h2 @ p[4] + p[5]

    def keep(self, s, a, r, t, d):
        i = self.k % self.store
        self.S[i], self.A[i], self.R[i], self.T[i], self.D[i] = s, a, r, t, d
        self.k += 1

    def learn(self):
        if self.k < BATCH:
            return
        i, n = self.rng.integers(0, min(self.k, self.store), BATCH), np.arange(BATCH)
        best = self.out(self.T[i])[:, :3].argmax(1)
        goal = self.R[i] + GAMMA * (1 - self.D[i]) * self.out(self.T[i], self.old)[n, best]
        x, y = self.S[i], self.out(self.S[i])
        g = np.zeros_like(y)
        g[n, self.A[i]] = np.clip(y[n, self.A[i]] - goal, -1, 1) / BATCH
        g[n, 3 + self.A[i]] = np.clip(y[n, 3 + self.A[i]] - self.R[i], -1, 1) / BATCH
        g2 = (g @ self.p[4].T) * (self.h2 > 0)
        g1 = (g2 @ self.p[2].T) * (self.h1 > 0)
        self.n += 1
        for j, d in enumerate((x.T @ g1, g1.sum(0), self.h1.T @ g2, g2.sum(0), self.h2.T @ g, g.sum(0))):
            self.m[j] += .1 * (d - self.m[j])
            self.v[j] += .001 * (d * d - self.v[j])
            self.p[j] -= LR * (self.m[j] / (1 - .9 ** self.n)) / (np.sqrt(self.v[j] / (1 - .999 ** self.n)) + 1e-8)
        if self.n % TARGET == 0:
            self.old = [x.copy() for x in self.p]


class Plain:
    """single: one network. wide: one network, both hidden layers twice as wide. wide_store: wide, and a store of 10,000, as much as two networks have together. told: one network for each rule, and it is told which rule holds.
    bank: one network at a time lives and learns. At every meal that is clearly felt (hunger moves by .08 or more, the line of the first bank) it is noted whether each network expected good or bad. If the one that lives was right at 9 of its last 10 meals or more and is then wrong
    at 3 of 4, the network that was right at most of these 4 takes over if that is at least 3, and otherwise a new one is born (at most 6)."""

    def __init__(self, arm, w, bob):
        self.arm, self.n_in, self.bob = arm, w.n_senses + 1, bob
        Plain.last = self
        self.rng, self.bank, self.now, self.names = np.random.default_rng([bob, 2]), [self.born(0)], 0, {}
        self.right, self.sure, self.step_count, self.promotions = [[]], False, 0, []

    def born(self, k):
        return Net(self.n_in, HIDDEN * (2 if self.arm[:4] == "wide" else 1), np.random.default_rng([self.bob, 1, k]), STORE * (2 if self.arm == "wide_store" else 1))

    def see(self, o):
        return np.append(o.senses, o.needs).astype(np.float32)

    def act(self, obs, phase_char="H"):
        if self.arm == "told":
            self.now = self.names.setdefault(phase_char, len(self.names))
            if self.now == len(self.bank):
                self.bank.append(self.born(self.now))
        y = self.bank[self.now].out(self.see(obs)[None])[0, :3]
        return int(self.rng.integers(3)) if self.rng.random() < EPS else int(y.argmax())

    def learn(self, before, a, after, phase_char="H"):
        s, t, change = self.see(before), self.see(after), float(after.needs[0] - before.needs[0])
        if self.arm == "bank" and abs(change) >= .08:
            self.meal(s, a, change < 0)
        me = self.bank[self.now]
        me.keep(s, a, -change, t, float(after.needs[0] >= 1 - 1e-9))
        me.learn()
        self.step_count += 1

    def meal(self, s, a, good):
        for n, r in zip(self.bank, self.right):
            r.append(bool((n.out(s[None])[0, 3 + a] > 0) == good))
            del r[:-10]
        r = self.right[self.now]
        self.sure = self.sure or (len(r) == 10 and sum(r) >= 9)
        if self.sure and sum(r[-4:]) <= 1:
            late = [sum(x[-4:]) for x in self.right]
            if max(late) >= 3:
                self.now = int(np.argmax(late))
            elif len(self.bank) < 6:
                self.now = len(self.bank)
                self.bank.append(self.born(self.now))
                self.right.append([])
            self.right[self.now], self.sure = [], False
            self.promotions.append(self.step_count)


_old = steps.unseen.mend.make_bob
steps.unseen.mend.make_bob = lambda arm, w, bob: Plain(arm, w, bob) if arm in ARMS else _old(arm, w, bob)


def job(x):
    level, arm, bob = x
    f = OUT / level / arm / f"{bob}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        r = steps.live((level, bob, steps.SIDE), arm, bob)
        f.write_text(json.dumps(dict(r, switched=Plain.last.promotions), default=int))
    return x


if __name__ == "__main__":
    if sys.argv[1] == "try":  # 71,900,040 on, never counted
        R = [steps.live((sys.argv[3], b, steps.SIDE), sys.argv[2], b) for b in range(71_900_040, 71_900_040 + int(sys.argv[4]))]
        M = [measures(r) for r in R]
        print(*sys.argv[2:4], "survive", [round(m["survive"]) for m in M], "back", [round(m["back"]) for m in M], "food", [round(m["food"]) for m in M], "brains", [m["brains"] for m in M], "sec", [r["sec"] for r in R])
    if sys.argv[1] == "check":  # 300 steps of every arm, nothing shown of how they live; before the first change the bank is the single network, step for step
        R = {a: steps.live(("all", 71_900_045, steps.SIDE), a, 71_900_045, 300) for a in ARMS}
        assert R["single"]["bites"] == R["bank"]["bites"] == R["told"]["bites"] and Plain.last.arm == "told"
        for a, n in (("single", 9286), ("wide", 26758), ("wide_store", 26758)):
            steps.live(("all", 71_900_045, steps.SIDE), a, 71_900_045, 5)
            assert sum(x.size for x in Plain.last.bank[0].p) == n and len(Plain.last.bank[0].A) == (10000 if a == "wide_store" else 5000)
        rng = np.random.default_rng(0)  # the gradient, against small steps
        net = Net(7, 8, rng)
        net.p = [x.astype(np.float64) + rng.normal(size=x.shape) * .1 for x in net.p]; net.old = [x.copy() for x in net.p]
        for _ in range(BATCH):
            net.keep(rng.normal(size=7), int(rng.integers(3)), float(rng.normal() * .1), rng.normal(size=7), 0)
        i, n = np.random.default_rng(5).integers(0, BATCH, BATCH), np.arange(BATCH)
        best = net.out(net.T[i])[:, :3].argmax(1)
        goal = net.R[i] + GAMMA * net.out(net.T[i], net.old)[n, best]

        def loss():
            y = net.out(net.S[i])
            return sum(np.where(abs(e) < 1, e * e / 2, abs(e) - .5).mean() for e in (y[n, net.A[i]] - goal, y[n, 3 + net.A[i]] - net.R[i]))
        slow = []
        for j in range(6):
            x = net.p[j].reshape(-1); k = len(x) // 2; o = x[k]
            x[k] = o + 1e-5; up = loss(); x[k] = o - 1e-5; slow.append((up - loss()) / 2e-5); x[k] = o
        net.rng = np.random.default_rng(5); net.learn()
        assert all(abs(net.m[j].reshape(-1)[net.m[j].size // 2] / .1 - slow[j]) < 1e-5 for j in range(6)), [(net.m[j].reshape(-1)[net.m[j].size // 2] / .1, slow[j]) for j in range(6)]
        print("the arms are what the plan says, and the gradient is right")
    if sys.argv[1] == "run":
        todo = [(v, a, b) for b in BOBS for v in steps.TURN for a in ARMS if not (OUT / v / a / f"{b}.json").exists()]
        t0, n = time.time(), 0
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for f in as_completed([ex.submit(job, x) for x in todo]):
                n += 1
                if n % 48 == 0:
                    print(time.strftime("%H:%M"), n, "of", len(todo), *f.result(), flush=True)
        print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)
