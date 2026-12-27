"""Look 46, a check BEFORE anything is built, with the creator's yes (26 Dec, about 23:20). Nothing in Bob is changed.
The idea (Claude's, made better by the creator's: "it changes depends on situation", and emotion helps to decide): every way of sensing makes its own guess of what comes next, and the one that guesses better gets louder.
It can only work if the way that guesses better is also the way that helps him to live. Known (looks 40 and 44): taken apart helps with smells; plain helps in Snake, in Button World and with eyes.
  python look46.py run 6
  python look46.py show
24 old Bobs (4096-4119), the main Bob as he is, newborn in each world, 6,000 steps: the worm's home of his own practice world, Snake, Button World, house A with eyes. Two watch every life, one gets the senses plain, the other taken apart ("white"):
  LITTLE GUESSERS, as they would be built: a small net (32) each, the same start, the same relived moments, the same thing to guess: all plain senses of the next step (each against its own spread) and the change of his hunger.
     Share explained = 1 - error / error of always guessing the average; the whole number is half senses, half hunger. Steps 1,001 to 6,000, every guess is made before he learns from that step.
  WHOLE BRAINS (a second opinion): two new brains like his, made to do what he did; who guesses the change of his hunger better, by his own predictor?
THE RULE (little guessers, the whole number, taken apart minus plain; 95% intervals over the 24 Bobs):
  THE IDEA LIVES   if it is above 0 with smells and below 0 in Snake, in Button World and with eyes, each with its whole interval.
  THE IDEA FALLS   if in one or more of the four it is on the wrong side with its whole interval.
  OPEN             else. The parts (senses, hunger) and the whole brains are told, they do not decide.
GUESSES (26 Dec, 23:21, before the first life): with smells taken apart guesses better 80%; plain better in Snake 35%, Button World 40%, eyes 35%. Lives 12%, falls 65%, open 23%. What I fear: a small net learns faster from numbers that are taken apart, everywhere."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import look36 as L  # first: it sets the threads
import look38
import worm as W
from dial import Dial, by_dice
from front import White
from portable.agent import _ModelView
from portable.body import Obs, check_obs
from portable.config import Config
from portable.fast.engine import FastAgent
from portable.worlds.buttons import ButtonWorld
from portable.worlds.snake import SnakeWorld
from portable.worlds.two_houses import TwoHouses

OUT, SEEDS, STEPS, FROM = L.OUT.with_name("worm_look_guess"), range(4096, 4120), 6_000, 1_000
WORLDS, VIEWS, HELPS = ("smells", "Snake", "Button World", "eyes"), ("plain", "taken apart"), {"smells": 1, "Snake": -1, "Button World": -1, "eyes": -1}
file = lambda name, seed: OUT / f"{name.replace(' ', '_')}_{seed}.json"


def world(name, seed):
    if name == "smells":
        w = Dial(seed, by_dice(seed)[0])
        w.place = W.HOME
        return w, seed * 10 * 1_000_000
    if name == "eyes":
        return TwoHouses(0, seed % 2), seed * 10 * 1_000_000
    return (SnakeWorld(life=600) if name == "Snake" else ButtonWorld()), seed * 1_000_000


def tape(name, seed, steps):
    """What he lived: (life, observation, move, next observation), one row a step; and his good bites of 1,000 steps at the end (smells)."""
    (w, first), rows, good, k = world(name, seed), [], [], 0
    ag = FastAgent(Config(), np.random.default_rng(seed))
    ag.attach(w)
    while len(rows) < steps:
        o, k = check_obs(w.reset(first + k), w), k + 1
        while not o.done and len(rows) < steps:
            a = ag.act(o)
            x = check_obs(w.step(a), w)
            ag.learn(o, a, x)
            rows.append((k, o, a, x))
            good.append(name == "smells" and w.ate == w.good)
            o = x
    return w, rows, 1_000 * np.mean(good[-2_000:])


def seen(rows, n):
    """The same observations as the one with "white" gets them; every one passes once, in order."""
    f, out, last = White(n, None), [], None
    for k, o, a, x in rows:
        if k != last:
            v, last = f(o.senses, True), k
        y = f(x.senses, True)
        out.append((v, y))
        v = y
    return out


def little(X, Y, dice):
    """One small net lives through X -> Y once: a guess first, then it learns from this step and 16 relived ones. Its errors, step by step."""
    n, d, h, lr, b1, b2 = len(X), dice, 32, 1e-3, .9, .999
    P = [d.normal(size=(X.shape[1], h)) / np.sqrt(X.shape[1]), np.zeros(h), d.normal(size=(h, Y.shape[1])) * .1 / np.sqrt(h), np.zeros(Y.shape[1])]
    M, V, E = [np.zeros_like(p) for p in P], [np.zeros_like(p) for p in P], np.empty_like(Y)
    for t in range(n):
        i = np.append(t, d.integers(max(0, t - 5_000), t + 1, size=16))
        H = np.tanh(X[i] @ P[0] + P[1])
        e = H @ P[2] + P[3] - Y[i]
        E[t] = e[0]
        g = e / len(i)
        b = (g @ P[2].T) * (1 - H * H)
        for p, m, v, q in zip(P, M, V, (X[i].T @ b, b.sum(0), H.T @ g, g.sum(0))):
            m += (1 - b1) * (q - m)
            v += (1 - b2) * (q * q - v)
            p -= lr * (m / (1 - b1 ** (t + 1))) / (np.sqrt(v / (1 - b2 ** (t + 1))) + 1e-8)
    return E


def explained(E, Y):
    E, Y = E[FROM:], Y[FROM:]
    return float(1 - (E ** 2).sum() / ((Y - Y.mean(0)) ** 2).sum())


def whole(w, rows, views, seed):
    """A new brain that has to do what he did: how well does his own predictor guess the change of hunger?"""
    ag, now = FastAgent(Config(), np.random.default_rng([seed, 46])), [0]
    ag.attach(w)
    ag.plan_fn = lambda *a: (now[0], 0)
    b, guess = ag._bundles[ag._attached_id], []
    for (k, o, a, x), (v, y) in zip(rows, views):
        now[0] = a
        assert ag.act(Obs(v, o.needs, o.done)) == a
        guess.append(float(_ModelView(b.model, b.head).predict(ag.z, b.adapter.act_emb[a])[1][0]))
        ag.learn(Obs(v, o.needs, o.done), a, Obs(y, x.needs, x.done))
    return np.array(guess)


def one(name, seed, steps=STEPS):
    w, rows, good = tape(name, seed, steps)
    if name == "smells" and steps == STEPS:
        assert abs(good - json.loads(look38.file("worm", seed).read_text())["home"][0]) < 1e-9     # it is the life of look 38
    S, S2 = np.array([o.senses for _, o, _, _ in rows]), np.array([x.senses for *_, x in rows])
    dn = np.array([x.needs[0] - o.needs[0] for _, o, _, x in rows])[:, None]
    move, need = np.eye(w.n_actions)[[a for _, _, a, _ in rows]], np.array([o.needs[0] for _, o, _, _ in rows])[:, None]
    live = S2.std(0) > 1e-9
    senses, hunger = ((S2 - S2.mean(0)) / np.maximum(S2.std(0), 1e-9))[:, live], (dn - dn.mean()) / dn.std()
    V, out = {"plain": [(o.senses, x.senses) for _, o, _, x in rows], "taken apart": seen(rows, w.n_senses)}, {}
    for v, pairs in V.items():
        E = little(np.hstack([np.array([p[0] for p in pairs]), move, need]), np.hstack([senses, hunger]), np.random.default_rng([seed, 45]))
        s, h = explained(E[:, :-1], senses), explained(E[:, -1:], hunger)
        g = (whole(w, rows, pairs, seed)[:, None] - dn) / dn.std()
        out[v] = {"the whole number": (s + h) / 2, "the next senses": s, "his hunger": h, "his hunger, whole brain": explained(g, hunger)}
    if steps == STEPS:
        p = file(name, seed)
        p.with_suffix(".part").write_text(json.dumps(out))
        p.with_suffix(".part").replace(p)
    return out


def show():
    I, side = np.random.default_rng(0).integers(len(SEEDS), size=(10_000, len(SEEDS))), {}
    print("share explained, 100 = every guess right, 0 = always guessing the average; taken apart minus plain, 95% interval")
    for what in ("the whole number", "the next senses", "his hunger", "his hunger, whole brain"):
        print(what)
        for name in WORLDS:
            D = [json.loads(file(name, s).read_text()) for s in SEEDS]
            p, t = (100 * np.array([d[v][what] for d in D]) for v in VIEWS)
            lo, hi = np.percentile((t - p)[I].mean(1), [2.5, 97.5])
            s = 1 if lo > 0 else -1 if hi < 0 else 0
            print(f"   {name:14s}plain {p.mean():6.1f}   taken apart {t.mean():6.1f}   {L.interval(t - p):26s}{('not clear', 'taken apart guesses better', 'plain guesses better')[s]:28s}helps him: {'taken apart' if HELPS[name] > 0 else 'plain'}")
            if what == "the whole number":
                side[name] = s * HELPS[name]
    print("THE IDEA", "FALLS" if min(side.values()) < 0 else "LIVES" if min(side.values()) > 0 else "is OPEN", side)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs, t = [(n, s) for s in SEEDS for n in WORLDS if not file(n, s).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                f.result()
                if i % 24 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show()
