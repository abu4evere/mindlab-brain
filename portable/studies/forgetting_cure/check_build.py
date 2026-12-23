"""Is the test built right? Checks before any test Bob is born (practice Bobs 1900-1902 and throwaway Bobs 1180-1181 only). python check_build.py [6]
1. The new clean code gives the very same numbers as the practice runs it replaces (try_again.py, try_big_fresh.py): both exams and Button World.
2. The C++ copy makes the same moves as a slow Python brain written apart, through all five parts, for every version of Bob (small memory, so that old moments are thrown out).
3. TODAY in the copy is today's Bob in the real engine (portable/fast), bit for bit.
4. The exam leaves no trace: without exams he lives the same lives and ends with the same weights.
5. What ran before in the same process does not matter.   6. A file cut off by a crash is not taken for a finished run.
7. Played again from the saved moves alone, every life is the same (the function the analysis uses for all 960 Bobs)."""
import contextlib
import json
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

import run_cure as R  # first: it sets the threads
import analyse_cure as A
import brain
from portable.core.replay import Replay

PRACTICE = {"today": ("try_again", "today"), "own": ("try_again", "own"), "new": ("try_again", "o_fresh"), "big": ("try_big_fresh", "b_fresh"), "small": ("try_big_fresh", "e_fresh")}


@contextlib.contextmanager
def short():
    """A short plan and a small memory."""
    keep, cfg = (R.SCHOOL, R.LONG, R.EXAM, R.HOME), brain.Config
    R.SCHOOL, R.LONG, R.EXAM, R.HOME, brain.Config = 5, 900, 3, 2, lambda: cfg(replay_size=700)
    old = R.ButtonWorld
    R.ButtonWorld = lambda: old(life=300)
    yield
    (R.SCHOOL, R.LONG, R.EXAM, R.HOME), brain.Config, R.ButtonWorld = keep, cfg, old


class LinkedReplay(Replay):
    """The slow memory: even draws, and every moment knows the one after it."""
    even, last = False, None

    def add(self, step, priority):
        super().add(step, priority)
        new = self._recent[-1]["step"]
        if self.last is not None and self.last["body"] == new["body"]:
            self.last["after"] = new
        self.last = new

    def sample(self, n):
        whole, recent = [e["step"] for e in self._all_entries()], [e["step"] for e in self._recent]
        if not self.even:
            old = self.rng.random(n) < self.cfg.replay_old_share
            w = np.array([e["priority"] for e in self._all_entries()])
            a = iter(self.rng.choice(len(whole), size=int(old.sum()), p=w / w.sum()) if old.any() else ())
        else:
            old = self.rng.random(n) < self.cfg.replay_old_share
            a = iter((self.rng.random(int(old.sum())) * len(whole)).astype(int) if old.any() else ())
        b = iter(self.rng.integers(0, len(recent), size=int((~old).sum())) if (~old).any() else ())
        return [whole[next(a)] if x else recent[next(b)] for x in old]

    def sample_uniform(self, n):
        whole = [e["step"] for e in self._all_entries()]
        return [whole[i] for i in self.rng.integers(0, len(whole), size=n)]


class Slow(brain.agent_mod.Agent):
    """The same versions in the slow Python brain, written apart from core.cpp."""
    def __init__(self, kind, seed):
        even, self.fresh, self.own, self.n = brain.KINDS[kind]
        with brain.cells(self.n):
            super().__init__(brain.Config(), np.random.default_rng(seed))
        self.replay = LinkedReplay(self.cfg, self.rng)
        self.replay.even, self.mine = even, {}

    def attach(self, body):
        with brain.cells(self.n):
            i = super().attach(body)
            if i not in self.mine:
                if self.mine and self.own:
                    g, = self.rng.spawn(1)
                    self.mine[i] = brain.agent_mod.ActionModel(self.cfg, g), brain.agent_mod.Value(self.cfg, g)
                else:
                    self.mine[i] = self.model, self.value
        self.model, self.value = self.mine[i]
        return i

    def _replay_encode(self, step):
        out = super()._replay_encode(step)
        if self.fresh and "after" in step:
            step["after"]["h_prev"] = out[1].copy()
        return out

    def _with(self, step, f):
        keep, (self.model, self.value) = (self.model, self.value), self.mine[step["body"]]
        f(step)
        self.model, self.value = keep

    def _replay_model_update(self, step):
        self._with(step, super()._replay_model_update)

    def _replay_value_update(self, step):
        self._with(step, super()._replay_value_update)

    def memory(self):
        kept = np.zeros(self.replay._seq, bool)
        kept[[e["seq"] for e in self.replay._all_entries()]] = True
        return None, None, kept

    parts = brain.Bob.parts


def real(kind, seed):
    """Today's Bob in today's engine."""
    assert kind == "today"
    e, keep = brain.engine, (brain.engine.LIB, brain.engine._lib)
    e.LIB, e._lib = Path(e.__file__).parent / keep[0].name, None
    ag = e.FastAgent(brain.Config(), np.random.default_rng(seed))
    e.LIB, e._lib = keep
    ag.mine = {0: (ag.model, ag.value), 1: (ag.model, ag.value)}
    ag.parts = lambda i: brain.Bob.parts(ag, i)
    return ag


def files(a, b, keys=("lives", "moves", "need", "fate")):
    with np.load(a) as x, np.load(b) as y:
        return all(np.array_equal(x[k], y[k]) for k in keys)


def practice(arm, seed, out):
    src, name = PRACTICE[arm]
    want = json.load(open(R.OUT.with_name(src + ".json")))[name][str(seed)]
    R.run(arm, seed, out)
    p = R.path(out, arm, seed)
    s = A.summary(p)
    got = {k: [s[k][x] for x in ("wall chances", "walls", "bite chances", "bites", "apples", "steps")] for k in ("school", "after")}
    ok = got["school"] == want["twin"] and got["after"] == want["away"] and [s["bw lives"], s["bw survived"]] == want["life"]
    sec = json.loads(str(np.load(p)["info"]))["seconds"]
    return f"1 {arm} {seed}: the same as the practice run {ok}; played again the same {A.replay(p)} ({sec:.0f} s)", ok and A.replay(p)


def slow(arm, seed, out):
    with short():
        R.run(arm, seed, f"{out}/fast")
        R.run(arm, seed, f"{out}/slow", Slow)
    a, b = (R.path(f"{out}/{x}", arm, seed) for x in ("fast", "slow"))
    i, j = (json.loads(str(np.load(p)["info"])) for p in (a, b))
    d = max((abs(i["moved"][k] - j["moved"][k]) for k in i.get("moved", {})), default=0)
    ok = files(a, b) and i.get("moments") == j.get("moments") and d < 1e-9
    return f"2 {arm} {seed}: slow brain and C++ make the same {len(np.load(a)['moves'])} moves {files(a, b)}, moments kept {i.get('moments')} {j.get('moments')}, largest difference in how far parts moved {d:.0e}", ok


def engine_same(arm, seed, out):
    R.run(arm, seed, f"{out}/copy")
    R.run(arm, seed, f"{out}/real", real)
    ok = R.same(R.path(f"{out}/copy", arm, seed), R.path(f"{out}/real", arm, seed))
    return f"3 today {seed}: the copy with everything off is the real engine, bit for bit {ok}", ok


def trace(arm, seed, out):
    with short():
        R.run(arm, seed, f"{out}/with")
        R.EXAM = 0
        R.run(arm, seed, f"{out}/without")
    x, y = (np.load(R.path(f"{out}/{k}", arm, seed)) for k in ("with", "without"))
    rows = np.repeat(x["lives"][:, 0], x["lives"][:, 2])
    i, j = (json.loads(str(f["info"])) for f in (x, y))
    ok = np.array_equal(x["moves"][(rows != 1) & (rows != 3)], y["moves"]) and i["weights"] == j["weights"]
    return f"4 {arm} {seed}: without exams the same lives and the same last weights {ok}", ok


def order(arm, seed, out):
    with short():
        R.run(arm, seed, f"{out}/first")
        for a in R.ARMS:
            R.run(a, 1181, f"{out}/between")
        R.run(arm, seed, f"{out}/last")
    ok = R.same(R.path(f"{out}/first", arm, seed), R.path(f"{out}/last", arm, seed))
    return f"5 {arm} {seed}: the same after all other versions lived in this process {ok}", ok


def cut(arm, seed, out):
    with short():
        R.run(arm, seed, out)
        p = R.path(out, arm, seed)
        whole = p.read_bytes()
        bad = []
        for n in (0, 200, len(whole) // 2, len(whole) - 30):
            p.write_bytes(whole[:n])
            bad.append(R.done(p))
        p.write_bytes(bytes(len(whole)))
        bad.append(R.done(p))
        R.run(arm, seed, out)
    ok = not any(bad) and R.done(p) and np.array_equal(np.load(p)["moves"], np.load(__import__("io").BytesIO(whole))["moves"])
    return f"6 {arm} {seed}: a cut or empty file is done again {ok}", ok


def job(x):
    f, arm, seed = x
    t0 = time.time()
    with tempfile.TemporaryDirectory() as d:
        s, ok = globals()[f](arm, seed, d)
    return ("ok    " if ok else "WRONG ") + s + f" [{time.time() - t0:.0f} s]"


if __name__ == "__main__":
    jobs = [("practice", a, s) for s in (1900, 1901, 1902) for a in PRACTICE] + [("engine_same", "today", 1180)] + [("slow", a, 1180) for a in R.ARMS if a != "random"]
    jobs += [("trace", a, 1180) for a in PRACTICE] + [("order", a, 1180) for a in ("today", "new", "big")] + [("cut", "random", 1180)]
    if len(sys.argv) > 2:
        jobs = [j for j in jobs if j[0] in sys.argv[2:]]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 6, max_tasks_per_child=1) as ex:
        out = [f.result() for f in as_completed([ex.submit(job, j) for j in jobs])]
    print("\n".join(sorted(out, key=lambda s: s.split(" ", 1)[1].strip())))
    print("ALL OK" if all(s.startswith("ok") for s in out) else "SOMETHING IS WRONG")
