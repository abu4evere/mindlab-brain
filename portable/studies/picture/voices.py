"""A look on practice Bobs (990,000 and up; never counted): could he know by himself which of his two voices to trust?
"both" lives as in worlds.py. At every step each voice says how much better than the other moves the move he takes is: his imagination (scores, curiosity left out) and the new part (gain).
50 steps later it is known what the move added (the same number the new part learns from; nobody tells him anything). A straight line through the last 1,000 steps, added = c + i x imagination + g x new part, says how much each voice was worth.
g / i is the trust that would have foretold best. Nothing is changed by it here: he goes on one to one.
  python voices.py one 990000        python voices.py show        python voices.py land 77        python voices.py sure
  sure: trust = how sure he is, from his last 1,000 steps in this body, that the new part's words are worth more than nothing (0 to 1); how would it have gone?"""
import json
import sys
import time

import numpy as np

import worlds
import everywhere as W

OUT = worlds.OUT.parent / "picture_voices"


class Heard(W.Everywhere):
    """Everywhere, and he writes down what the voices said."""
    book, place = [], ""

    def plan(self, z, k, emb, model, value, needs, pull, cfg, rng):
        g, q = self.gain(), self.scores(z, needs, [0.0] * k)
        a, r = super().plan(z, k, emb, model, value, needs, pull, cfg, rng)
        g = np.zeros(k) if np.isscalar(g) else np.asarray(g)
        q = np.asarray(q, float)
        self.said = (float(q[a] - q.mean()), float(g[a] - g.mean()), float(q.std()), float(g.std()), int(np.argmax(q) == np.argmax(g)))
        return a, r

    def learn(self, before, a, after):
        self.talk = getattr(self, "talk", {})
        i = self.n if self.n < 2 * W.A.ROOM else W.A.ROOM
        if i == W.A.ROOM and self.n == 2 * W.A.ROOM:
            self.talk = {j - W.A.ROOM: x for j, x in self.talk.items() if j >= W.A.ROOM}
        self.talk[i] = getattr(self, "said", None)
        super().learn(before, a, after)

    def lines(self, X, y, A):
        if self.R is not None and len(self.where) == len(y):
            for j, d in list(zip(self.where, y))[-W.A.EVERY:]:
                if self.talk.get(j) and j >= self.n - W.A.EVERY:
                    self.book.append((self.place, *self.talk[j], float(d)))
        self.talk = {j: x for j, x in self.talk.items() if j >= self.n}
        return super().lines(X, y, A)

    def lay(self):
        lo = max(0, self.n - W.A.ROOM)
        E, F = self.E[lo:self.n], self.F[lo:self.n]
        use = E == 1
        use[np.flatnonzero((E[:-1] == 0) & ~F[1:])] = True
        self.where = (lo + np.flatnonzero(use)).tolist()
        super().lay()


def one(i):
    W.Everywhere = Heard
    t0, was = time.time(), Heard.attach

    def attach(self, body):
        self.talk = {}
        type(self).place = type(body).__name__
        return was(self, body)
    Heard.attach = attach
    r = worlds.one("both", i, 0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{i}.json").write_text(json.dumps(dict(book=Heard.book, apples=worlds.apples(r["exam"]), buttons=float(np.mean(r["buttons"])))))
    print(i, f"apples {worlds.apples(r['exam']):.2f}, buttons {np.mean(r['buttons']):.2f}, {len(Heard.book)} moments, {time.time() - t0:.0f} s", flush=True)


def land(s):
    """12 newborns who live as "both" in the growing land, on a check land."""
    sys.path.insert(0, str(W.A.HERE.parent / "growing"))
    import trust
    W.Everywhere, books = Heard, []

    class Own(Heard):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.book, self.place = [], "GrowingLand"
            books.append(self.book)
    W.Everywhere = Own
    t0 = time.time()
    trust.live(s, 1_500, [1.0] * 12, 9_100_000 + 10_000 * s, step=0.0)
    OUT.mkdir(parents=True, exist_ok=True)
    for j, b in enumerate(books[:12]):
        (OUT / f"land_{s}_{j}.json").write_text(json.dumps(dict(book=b)))
    print(s, [len(b) for b in books], f"{time.time() - t0:.0f} s", flush=True)


def sure():
    from math import erf, sqrt
    phi = np.vectorize(lambda x: .5 * (1 + erf(x / sqrt(2))))
    for place in ("SnakeWorld", "ButtonWorld", "GrowingLand"):
        rows = []
        for p in sorted(OUT.glob("*.json")):
            B = np.array([b[1:] for b in json.loads(p.read_text())["book"] if b[0] == place], float)
            if len(B) < 700:
                continue
            path = []
            for e in range(100, len(B), 100):
                b = B[max(0, e - 1_000):e]
                X, y = np.c_[np.ones(len(b)), b[:, 0], b[:, 1]], b[:, -1]
                C = np.linalg.pinv(X.T @ X)
                w = C @ X.T @ y
                r = y - X @ w
                path.append(phi(w[1:] / np.sqrt(np.maximum(1e-12, r @ r / max(1, len(b) - 3) * np.diag(C)[1:]))))
            rows.append([np.mean(q, 0) for q in np.array_split(np.array(path), 5)] + [np.mean(path, 0)])
        if rows:
            M = np.array(rows)                                              # Bobs, parts of the stay, voices
            for v, who in enumerate(("imagination", "new part")):
                print(f"{place}, {who}: {len(M)} Bobs; how sure he would be that its words come true, by fifths of the stay {np.round(M[:, :5, v].mean(0), 2).tolist()}, all {M[:, 5, v].mean():.2f} (Bob by Bob {np.round(np.sort(M[:, 5, v]), 2).tolist()})")


def show():
    was = {int(p.stem): json.loads(p.read_text()) for p in (worlds.OUT / "both").glob("99*.json")}
    R = {int(p.stem): json.loads(p.read_text()) for p in OUT.glob("99*.json")}
    R |= {900 + i: json.loads(p.read_text()) for i, p in enumerate(sorted(OUT.glob("land*.json")))}
    print(len(R), "practice Bobs; the same lives as in the practice of worlds_v1:", all(np.isclose(worlds.apples(was[i]["exam"]), r["apples"]) for i, r in R.items() if i in was and "apples" in r))
    for place in sorted({b[0] for r in R.values() for b in r["book"]}):
        got = []
        for r in R.values():
            B = np.array([b[1:] for b in r["book"] if b[0] == place], float)[-6_000:]
            if len(B) < 500:
                continue
            X, y = np.c_[np.ones(len(B)), B[:, 0], B[:, 1]], B[:, -1]
            w = np.linalg.lstsq(X, y, rcond=None)[0]
            cor = lambda x: np.corrcoef(x, y)[0, 1]
            got.append([w[1], w[2], cor(B[:, 0]), cor(B[:, 1]), B[:, 2].mean(), B[:, 3].mean(), B[:, 4].mean()])
        G = np.array(got)
        print(f"{place}: {len(G)} Bobs; worth of imagination {np.median(G[:, 0]):+.3f}, of the new part {np.median(G[:, 1]):+.3f} (middle Bob; new part above 0 in {(G[:, 1] > 0).sum()}, above imagination in {(G[:, 1] > G[:, 0]).sum()}); goes with what came: imagination {G[:, 2].mean():+.3f}, new part {G[:, 3].mean():+.3f}; how loud: {G[:, 4].mean():.2f}, {G[:, 5].mean():.2f}; same move {G[:, 6].mean():.2f}")


if __name__ == "__main__":
    dict(show=show, sure=sure, land=lambda: land(int(sys.argv[2])), one=lambda: one(int(sys.argv[2])))[sys.argv[1]]()
