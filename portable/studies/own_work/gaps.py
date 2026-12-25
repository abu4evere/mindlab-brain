"""The gaps of the check "is it Bob's own work?" (25 Dec 2026, afternoon). AUDIT_own_work_2026-12-25.md, "Not covered": Snake, Button World, and the smell and hearing lives. Only Bobs whose numbers were used before. What counts as "something is given" is written here before the first run.
  python gaps.py run [workers]
  python gaps.py show
A BLIND, smell and hearing: two lives of every way (food by smell, room by smell, a sound that comes and goes), drawn by lot, lived again; his brain gets a body of which only three numbers can be read, and every door through which we can reach into his brain is walled up. GIVEN if one file does not come out the same, every number.
B SNAKE ON TRIAL, the 24 practice Bobs of look 26 (1908-1931), the newest Bob and today's Bob, 40 lives of school, then 22 exam boards with learning off. The exam is always the true Snake. Counted: apples a life.
  as he is        the files of look 26 (three of them lived again here, to show that this program lives the same life)
  newborn         the 22 boards on the day of his birth
  lying hunger    in school an apple eases his hunger or makes it worse, by dice, and a crash feels like nothing (his life ends, his hunger stays what it was). Everything we built is there, only his own feeling is worth nothing
  mixed wires     his 24 senses come in an order thrown by dice and his 3 moves are dealt anew, once for his whole life, exam too
  random          random moves (the files of look 26)
  GIVEN if the lying Bob eats clearly more than BOTH the newborn and random moves (whole 95% intervals of the differences above 0). Or if mixed wires eat clearly less than as he is (whole interval below 0).
  A lying Bob still has his curiosity in school, and what it taught his scorer stays in the exam. So if he is above both, the next question is whether that is curiosity (his own) or a gift; then it is open, not clean.
  A newborn is not random: his untaught wires can like one move best and he then walks in a circle. So newborn against random says nothing about gifts by itself; it is only shown.
C BUTTON WORLD: no trial possible, and that is said here and not hidden. Random presses survive every life there, so no score can tell a Bob who learned from one who did not; and the buttons are dealt anew in every life, so his wires are mixed anyway.
GUESSES (12:45): A all the same. B newborn 0.4, lying hunger 0.6 (above random 0.3 with 40%, above both with 25%), mixed wires as good as straight (5, not clear)."""
import importlib
import json
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import own_work as O

HERE, OUT = O.HERE, O.OUT / "gaps"
BOBS, WAYS = range(1908, 1932), ("today", "alone, clear")
ARMS = {"room": ("eyes", "nose", "quiet nose", "both", "nothing"), "food": ("eyes tell", "nose tells", "both tell", "wrong nose", "nothing tells"), "sound": ("1 in 5", "1 in 20", "at the door")}


def lot():
    g = np.random.default_rng(2512202612)
    return [(p, a, int(s)) for p in ARMS for a in ARMS[p] for s in g.choice(np.arange(4000, 4048), 2, replace=False)]


def blind(j):
    part, arm, seed = j
    sys.path.insert(0, str(HERE.parent / "room_smell"))
    Q = importlib.import_module("sound_look" if part == "sound" else "smell_look")
    import smell as S
    seen, real = [], S.B.Bob.attach

    def attach(self, body):
        seen.append(O.Sizes(body))
        return real(self, seen[-1])
    S.B.Bob.attach = attach
    L, walled = S.H.lib(), []
    for d in O.DOORS:
        if hasattr(L, d):
            def door(*a, d=d):
                raise RuntimeError(f"we reached into his brain: {d}{a[1:]}")
            door.restype = door.argtypes = None
            setattr(L, d, door)
            walled.append(d)
    old = Q.OUT
    with tempfile.TemporaryDirectory() as t:
        Q.OUT = Path(t)
        Q.life(arm, seed) if part == "sound" else Q.life(part, arm, seed)
        new, = Path(t).glob("*.json")
        same = json.loads(new.read_text()) == json.loads((old / new.name).read_text())
    assert len(seen) == 2, "his brain did not meet the walled body twice (life and exam)"
    return {"same": same, "walled": walled}


def snake(j):
    way, kind, seed = j
    sys.path.insert(0, str(HERE.parent / "head"))
    import worlds_look as Q
    from portable.body import check_obs
    from portable.worlds.snake import SnakeWorld
    g = np.random.default_rng([seed, 2513])
    order, deal = (g.permutation(24), g.permutation(3)) if kind == "mixed wires" else (np.arange(24), np.arange(3))

    class World(SnakeWorld):
        lies = False

        def reset(self, s):
            self.lie = np.random.default_rng([s, 7])
            return super().reset(s)

        def step(self, a):
            was, ate = self._hunger, self.apples_eaten
            o = super().step(int(deal[a]))
            if self.lies and self.death_reason in ("wall", "self"):           # a crash feels like nothing
                self._hunger = was + self.hunger_rate
                return self._obs()
            if self.lies and self.apples_eaten > ate and not self._done:      # an apple feels good or bad by dice
                self._hunger = max(0.0, was + self.hunger_rate + (self.meal if self.lie.random() < 0.5 else -self.meal))
                if self._hunger >= 1.0 - 1e-9:
                    self._hunger, self._done, self.death_reason = 1.0, True, "hunger"
                return self._obs()
            return o

        def _obs(self):
            o = super()._obs()
            return o._replace(senses=o.senses[order])
    w = World(size=10, n_apples=2, life=600)
    Q.born(way, seed)
    ag, rows = Q.M.Bob("today", seed), []
    ag.attach(w)

    def live(k, exam):
        o, t = check_obs(w.reset(seed * 1_000 + 500 * exam + k), w), 0
        while not o.done:
            a = ag.act(o)
            x = check_obs(w.step(a), w)
            if not exam:
                ag.learn(o, a, x)
            o, t = x, t + 1
        rows.append((int(exam), t, int(float(np.max(o.needs)) >= 1 - 1e-9), w.apples_eaten))
    if kind != "newborn":
        w.lies = kind == "lying hunger"
        for k in range(Q.SCHOOL):
            live(k, False)
    w.lies = ag.learning = False
    for k in range(Q.EXAM):
        live(k, True)
    r = {"rows": rows}
    if kind == "as he is":
        r["same"] = [list(x) for x in rows] == json.loads(Q.file("snake", way, seed).read_text())["rows"]
    return r


def one(j):
    p = OUT / (j[0] + "_" + "_".join(str(x).replace(", ", "_").replace(" ", "_") for x in j[1]) + ".json")
    if not p.exists():
        p.with_suffix(".part").write_text(json.dumps([list(j[1]), (blind if j[0] == "blind" else snake)(j[1])]))
        p.with_suffix(".part").replace(p)
    return json.loads(p.read_text())


def jobs():
    return [("blind", j) for j in lot()], [("snake", (w, k, s)) for s in BOBS for w in WAYS for k in ("newborn", "lying hunger", "mixed wires")] + [("snake", ("alone, clear", "as he is", s)) for s in (1908, 1916, 1924)]


def show():
    sys.path.insert(0, str(HERE.parent / "head"))
    import worlds_look as Q
    ok = lambda x: Q.H.show(Q.H.interval(np.asarray(x, float)))
    a, b = ([one(j) for j in x] for x in jobs())
    print(f"A BLIND, smell and hearing: {len(a)} lives lived again, different: {[x[0] for x in a if not x[1]['same']] or 'none'}; doors walled up: {sorted({d for x in a for d in x[1]['walled']})}")
    print("B SNAKE. The same program lives look 26's life:", [x[1]["same"] for x in b if x[0][1] == "as he is"])
    ap = lambda rows, i=3: np.array([r[i] for r in rows if r[0] == 1], float).mean()
    get = lambda w, k, i=3: np.array([ap(x[1]["rows"], i) for x in b if x[0][:2] == [w, k]])
    old = lambda w, i=3: np.array([ap(json.loads(Q.file("snake", w, s).read_text())["rows"], i) for s in BOBS])
    for i, name in ((3, "apples a life, exam"), (1, "steps a life, exam")):
        print(f"   {name}, 24 practice Bobs   random {ok(old('random', i))}")
        for w in WAYS:
            v = {"as he is": old(w, i)} | {k: get(w, k, i) for k in ("newborn", "lying hunger", "mixed wires")}
            print(f"      {w:14s}" + "   ".join(f"{k} {ok(x)}" for k, x in v.items()))
            print(f"      {'':14s}lying - newborn {ok(v['lying hunger'] - v['newborn'])}   lying - random {ok(v['lying hunger'] - old('random', i))}   mixed - as he is {ok(v['mixed wires'] - v['as he is'])}")


if __name__ == "__main__":
    if sys.argv[1] == "show":
        show()
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        t, todo = time.time(), sum(jobs(), [])
        print(time.strftime("%H:%M:%S"), len(todo), "lives", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 6, max_tasks_per_child=1) as ex:
            for i, _ in enumerate(ex.map(one, todo), 1):
                if i % 20 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(todo), flush=True)
        print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)
