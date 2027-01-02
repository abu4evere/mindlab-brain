"""Much bigger networks for the plain learner (design/bigger_networks_v1.md): the same learner, the same rooms; only the width of both hidden layers changes, and for the big ones how fast they learn.
An arm is a kind and a size: one (one network), bank (up to six, it notices by itself), told (one network for each rule, and it is told which rule holds), onetold (ONE network that is told the same through two more inputs, with a store of 10,000, as much as the two of told have together).
  python big.py same | check | rate WORKERS | choose | run WORKERS"""
import ctypes
import json
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import plain
import steps
from count_mend import measures

OUT, TRY = steps.fair.ROOT / "portable/output/bigger_networks", steps.fair.ROOT / "portable/output/bigger_networks_rate"
CHOSEN, BOBS, PRACTICE = Path(__file__).with_name("big_rates.json"), range(71_000_288, 71_000_312), range(71_900_050, 71_900_056)
SIZES, ARMS = (64, 256, 1024), ("one64", "bank64", "told64", "onetold64", "one256", "bank256", "one1024", "bank1024", "told1024", "onetold1024")
RATES = {64: [.003, .001, .0003], 256: [.001, .0003, .0001], 1024: [.001, .0003, .0001]}
CUT = 16384


def quick():
    """Numbers below 1.2e-38 become zero in this process.  The memories of units that are silent for long shrink to such numbers, and a processor is many times slower with them.  `python big.py same` checks that stored lives stay the same to the last bite."""
    if sys.platform == "win32":
        assert ctypes.CDLL("ucrtbase")._controlfp_s(ctypes.byref(ctypes.c_uint()), 0x01000000, 0x03000000) == 0


class Big(plain.Net):
    """plain.Net, number for number, but the big tables are mended in place and piece by piece, which is several times faster."""

    def __init__(self, n_in, hidden, rng, store=plain.STORE, rate=plain.LR):
        super().__init__(n_in, hidden, rng, store)
        self.rate, self.w1, self.w2 = rate, np.empty(CUT, np.float32), np.empty(CUT, np.float32)

    def learn(self):
        B = plain.BATCH
        if self.k < B:
            return
        i, n = self.rng.integers(0, min(self.k, self.store), B), np.arange(B)
        best = self.out(self.T[i])[:, :3].argmax(1)
        goal = self.R[i] + plain.GAMMA * (1 - self.D[i]) * self.out(self.T[i], self.old)[n, best]
        x, y = self.S[i], self.out(self.S[i])
        g = np.zeros_like(y)
        g[n, self.A[i]] = np.clip(y[n, self.A[i]] - goal, -1, 1) / B
        g[n, 3 + self.A[i]] = np.clip(y[n, 3 + self.A[i]] - self.R[i], -1, 1) / B
        g2 = (g @ self.p[4].T) * (self.h2 > 0)
        g1 = (g2 @ self.p[2].T) * (self.h1 > 0)
        self.n += 1
        c1, c2 = 1 - .9 ** self.n, 1 - .999 ** self.n
        for j, d in enumerate((x.T @ g1, g1.sum(0), self.h1.T @ g2, g2.sum(0), self.h2.T @ g, g.sum(0))):
            P, M, V, D = (z.reshape(-1) for z in (self.p[j], self.m[j], self.v[j], d))
            for a in range(0, P.size, CUT):
                p, m, v, e = P[a:a + CUT], M[a:a + CUT], V[a:a + CUT], D[a:a + CUT]
                s, t = self.w1[:p.size], self.w2[:p.size]
                np.subtract(e, m, out=s); s *= .1; m += s
                np.multiply(e, e, out=s); s -= v; s *= .001; v += s
                np.divide(v, c2, out=s); np.sqrt(s, out=s); s += 1e-8
                np.divide(m, c1, out=t); t *= self.rate; t /= s; p -= t
        if self.n % plain.TARGET == 0:
            for o, x in zip(self.old, self.p):
                o[...] = x


def rate_of(kind, size):
    """told and onetold take the rate that one network of their size chose."""
    return json.loads(CHOSEN.read_text())["bank" if kind == "bank" else "one"][str(size)]


class Large(plain.Plain):
    """plain.Plain with networks of any size."""

    def __init__(self, arm, w, bob):
        self.name = arm
        self.kind, size, rate = re.fullmatch(r"(one|bank|told|onetold)(\d+)(?:@(.+))?", arm).groups()
        self.size, self.tag = int(size), None
        self.rate = float(rate) if rate else rate_of(self.kind, self.size)
        super().__init__({"bank": "bank", "told": "told"}.get(self.kind, "single"), w, bob)

    def born(self, k):
        more = self.kind == "onetold"
        return Big(self.n_in + 2 * more, self.size, np.random.default_rng([self.bob, 1, k]), plain.STORE * (1 + more), self.rate)

    def see(self, o):
        x = super().see(o)
        return x if self.tag is None else np.append(x, self.tag).astype(np.float32)

    def told(self, name):
        if self.kind == "onetold":
            self.tag = np.eye(2)[self.names.setdefault(name, len(self.names))]

    def act(self, obs, phase_char="H"):
        self.told(phase_char)
        return super().act(obs, phase_char)

    def learn(self, before, a, after, phase_char="H"):
        self.told(phase_char)
        super().learn(before, a, after, phase_char)


_old = steps.unseen.mend.make_bob
steps.unseen.mend.make_bob = lambda arm, w, bob: Large(arm, w, bob) if arm[-1].isdigit() else _old(arm, w, bob)


def left():
    """GB of memory that Windows can still promise to programs."""
    if sys.platform != "win32":
        return 99.0
    m = (ctypes.c_uint64 * 8)()
    ctypes.cast(m, ctypes.POINTER(ctypes.c_uint32))[0] = 64
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(m)
    return m[4] / 2 ** 30


def job(x):
    """One life.  If memory is short it waits, and if the life breaks off for want of memory it is lived again from the start: the same life."""
    while True:
        while left() < .7:
            time.sleep(60)
        try:
            return lived(x)
        except MemoryError:
            time.sleep(60)


def lived(x):
    where, level, arm, bob = x
    quick()
    f = Path(where) / level / arm / f"{bob}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        r = steps.live((level, bob, steps.SIDE), arm, bob)
        him = plain.Plain.last
        f.write_text(json.dumps(dict(r, switched=him.promotions, rate=him.rate, weights=sum(x.size for x in him.bank[0].p), learned=[n.n for n in him.bank]), default=int))
    return x


def go(todo, workers):
    todo, t0, n = [x for x in todo if not (Path(x[0]) / x[1] / x[2] / f"{x[3]}.json").exists()], time.time(), 0
    print(len(todo), "to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for f in as_completed([ex.submit(job, x) for x in todo]):
            n += 1
            x = f.result()
            if n % 20 == 0:
                print(time.strftime("%H:%M"), n, "of", len(todo), *x[1:], flush=True)
    print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)


def practice(kind, size, rate):
    """How a rate did on the practice lives: the mean of survive over none, half and all."""
    f = [TRY / v / f"{kind}{size}@{rate}" / f"{b}.json" for v in ("none", "half", "all") for b in PRACTICE]
    return float(np.mean([measures(json.loads(x.read_text()))["survive"] for x in f])) if all(x.exists() for x in f) else None


if __name__ == "__main__":
    if sys.argv[1] == "same":
        rng = np.random.default_rng(0)
        for h in (64, 256):
            a, b = plain.Net(73, h, np.random.default_rng(3)), Big(73, h, np.random.default_rng(3))
            for _ in range(400):
                r = (rng.normal(size=73).astype(np.float32), int(rng.integers(3)), float(rng.normal() * .1), rng.normal(size=73).astype(np.float32), float(rng.random() < .02))
                a.keep(*r); b.keep(*r)
            for _ in range(600):
                a.learn(); b.learn()
            assert all((x == y).all() for x, y in zip(a.p, b.p))
        print("the faster learning gives the same weights, to the last digit")
        quick()
        for arm in sys.argv[2:]:  # practice lives that were lived without quick(), once more with it
            for v, b in (("half", 71_900_050), ("all", 71_900_051)):
                old = json.loads((TRY / v / arm / f"{b}.json").read_text())
                new = json.loads(json.dumps(steps.live((v, b, steps.SIDE), arm, b), default=int))
                assert all(new[k] == old[k] for k in new if k != "sec"), (arm, v, b)
                print(arm, v, b, "the same life;", old["sec"], "s before,", new["sec"], "s now", flush=True)
    if sys.argv[1] == "left":
        print(round(left(), 2), "GB")
    if sys.argv[1] == "check":  # practice life 71,900,045 (the first one's check), 3,000 steps with one change: at 64 units and the published rate every arm is the published one, bite for bite; then the sizes
        for new, old in (("one64@.001", "single"), ("bank64@.001", "bank"), ("told64@.001", "told")):
            a, b = (steps.live(("all", 71_900_045, steps.SIDE), x, 71_900_045, 3000) for x in (new, old))
            assert a["bites"] == b["bites"] and a["deaths"] == b["deaths"] and len({x[1] for x in a["bites"]}) == 2, new
        for arm, n, store in (("one64@.001", 9286, 5000), ("one256@.001", 86278, 5000), ("one1024@.001", 1131526, 5000), ("onetold64@.001", 9414, 10000), ("onetold1024@.001", 1133574, 10000)):
            steps.live(("all", 71_900_045, steps.SIDE), arm, 71_900_045, 5)
            him = plain.Plain.last
            assert (sum(x.size for x in him.bank[0].p), len(him.bank[0].A)) == (n, store), arm
        r = steps.live(("all", 71_900_045, steps.SIDE), "onetold64@.001", 71_900_045, 3000)
        him = plain.Plain.last
        k = him.bank[0].k
        tags = him.bank[0].S[:k, -2:]
        assert r["brains"] == 1 and (tags[:r["ends"][0]] == [1, 0]).all() and (tags[r["ends"][0]:] == [0, 1]).all() and k == 3000
        print("the arms are what the plan says")
    if sys.argv[1] == "rate":
        more = [tuple(x.split(":")) for x in sys.argv[3:]]  # one step further, as in one:1024:.003
        R = [(k, s, r) for s in SIZES for r in RATES[s] for k in ("one", "bank")] + [(k, int(s), float(r)) for k, s, r in more]
        go([(str(TRY), v, f"{k}{s}@{r}", b) for k, s, r in R for b in PRACTICE for v in ("none", "half", "all")], int(sys.argv[2]))
    if sys.argv[1] == "choose":
        best = {"one": {}, "bank": {}}
        for s in SIZES:
            for k in best:
                T = {r: practice(k, s, r) for r in (.01, .003, .001, .0003, .0001, .00003)}
                T = {r: v for r, v in T.items() if v is not None}
                best[k][str(s)] = max(T, key=T.get)
                print(f"{k}{s}", {r: round(v, 1) for r, v in T.items()}, "->", best[k][str(s)], "AT THE EDGE" if best[k][str(s)] in (max(T), min(T)) else "")
        if sys.argv[2:] == ["write"]:
            CHOSEN.write_text(json.dumps(best, indent=1) + "\n")
    if sys.argv[1] == "run":
        go([(str(OUT), v, a, b) for b in BOBS for v in steps.TURN for a in ARMS], int(sys.argv[2]))
