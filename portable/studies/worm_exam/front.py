"""Ways the brain could treat its senses before it thinks (design/portable_brain/mixed_smells_looks_v1.md). For ALL senses alike: none of them knows what a smell or a food is, none sees hunger, none is told what matters. They learn from what comes in, nothing else, all life long.
  Used    every sense is felt against its own usual: its middle and its spread over his whole life so far
  Known   he keeps 24 patterns he has met and feels how much the present one is like each of them (added to the senses)
  Parts   he keeps 12 patterns that, laid over each other, make up what he feels, and feels how much of each is there now (added to the senses)
  White   like Used, but senses that always move together are taken apart as well"""
import numpy as np


class Used:
    def __init__(self, n, dice):
        self.n, self.m, self.v, self.extra = 10, np.zeros(n), np.ones(n), 0

    def __call__(self, x, learn):
        if learn:
            self.n += 1
            d = x - self.m
            self.m = self.m + d / self.n
            self.v = self.v + (d * (x - self.m) - self.v) / self.n
        return np.clip((x - self.m) / np.maximum(np.sqrt(self.v), .02), -4, 4)


class Known:
    K = 24

    def __init__(self, n, dice):
        self.P, self.won, self.wide, self.extra, self.t = np.zeros((0, n)), np.zeros(0), 1.0, self.K, 0

    def __call__(self, x, learn):
        out = np.zeros(self.K)
        if len(self.P):
            d = np.sqrt(((self.P - x) ** 2).sum(1))
            out[:len(d)] = np.exp(-.5 * (d / self.wide) ** 2)
        if learn:
            self.t += 1
            if len(self.P) < self.K and self.t % 10 == 1:                   # his first patterns: moments early in life
                self.P, self.won = np.vstack([self.P, x]), np.append(self.won, 1.0)
            else:
                k = int(np.argmin(d * (self.won / self.won.mean()) ** .25))  # the most alike wins; who wins all the time holds back a little
                self.won[k] += 1
                self.P[k] += (x - self.P[k]) / min(self.won[k], 500)
                self.wide += .005 * (max(d.min(), .02) - self.wide)
        return np.append(x, out)


class Parts:
    K, SPARE = 12, .02

    def __init__(self, n, dice):
        D = dice.random((n, self.K))
        self.D, self.extra, self.n = D / np.sqrt((D ** 2).sum(0)), self.K, 0

    def __call__(self, x, learn):
        G, b, a = self.D.T @ self.D, self.D.T @ x - self.SPARE, np.zeros(self.K)
        L = np.linalg.norm(G, 2)
        y, t = a, 1.0
        for _ in range(25):                                                 # which patterns, and how much of each, make up this moment
            new = np.maximum(0, y - (G @ y - b) / L)
            t2 = (1 + np.sqrt(1 + 4 * t * t)) / 2
            y, a, t = new + (t - 1) / t2 * (new - a), new, t2
        if learn:
            self.n += 1
            self.D += max(.02, 1 / (1 + self.n / 20)) * np.outer(x - self.D @ a, a) / (a @ a + .1)
            self.D /= np.maximum(1e-6, np.sqrt((self.D ** 2).sum(0)))
        return np.append(x, a)


class White:
    def __init__(self, n, dice):
        self.n, self.m, self.C, self.W, self.extra = 10, np.zeros(n), np.eye(n), np.eye(n), 0

    def __call__(self, x, learn):
        if learn:
            self.n += 1
            d = x - self.m
            self.m = self.m + d / self.n
            self.C += (np.outer(d, x - self.m) - self.C) / self.n
            if self.n % 50 == 0:
                e, V = np.linalg.eigh(self.C)
                self.W = V @ np.diag(1 / np.sqrt(np.maximum(e, 0) + 1e-3)) @ V.T
        return np.clip(self.W @ (x - self.m), -4, 4)


class Both:
    """Used first, then Known or Parts."""
    def __init__(self, second):
        self.second = second

    def __call__(self, n, dice):
        a, b = Used(n, dice), self.second(n, dice)
        f = lambda x, learn: b(a(x, learn), learn)
        return type("Both", (), {"extra": b.extra, "__call__": lambda s, x, learn: f(x, learn)})()
