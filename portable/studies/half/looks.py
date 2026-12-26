"""Two looks on old Bobs before a real test of HALF (design/portable_brain/half_looks_v1.md, night of 25 to 26 Dec 2026). The brains are those of portable/studies/split_size (its
engine is used as it is), the houses those of portable/studies/two_houses. Bob himself (portable/core) is not changed.
  python looks.py houses 6     look 30: HALF and SURPRISE in the two houses, Bobs 4000-4047 (TODAY, NEW, newborn and random are saved)
  python looks.py trips 6      look 31: school, then four times away and home again, TODAY, NEW and HALF, Bobs 3000-3191
What is done is skipped. Nothing about the results is printed."""
import copy
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "split_size"), str(HERE.parent / "two_houses")]
import ways as W  # noqa: E402  (first: it says which engine)
import run_houses as H  # noqa: E402
import numpy as np  # noqa: E402

R, B, check_obs = W.R, W.B, W.check_obs
OUT = HERE.parents[1] / "output" / "half"
HOUSES, TRIPS = range(4000, 4048), range(3000, 3192)
ROUNDS = 4  # parts of a life in look 31: 0 school, 1 exam, then for round r = 0..3: 10r+2 Button World, 10r+3 exam, 10r+4 ten lives at home


def trips(arm, seed, out=OUT / "trips", rounds=ROUNDS):
    """The life of the big test (run_cure.run), word for word up to the tenth life at home; then he goes away again, three more times. Every exam starts from the head and dice of the day he left school."""
    p, t0 = R.path(out, arm, seed), time.time()
    if R.done(p):
        return
    snake, buttons, ag = W.SnakeWorld(size=10, n_apples=2, life=600), R.ButtonWorld(), B.Bob(R.ARMS[arm], seed)
    lives, moves, need = [], [], []

    def live(part, k):
        kind = part % 10 if part > 1 else part
        w = buttons if kind == 2 else snake
        obs, n = check_obs(w.reset(R.board(seed, R.PHASE[kind], k)), w), 0
        while not obs.done:
            a = ag.act(obs)
            moves.append(a), need.append(obs.needs[0])
            nxt = check_obs(w.step(a), w)
            if ag.learning:
                ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        end = ("starved" if obs.needs[0] >= 1 - 1e-9 else "survived") if kind == 2 else w.death_reason
        lives.append((part, k, n, R.ENDS.index(end), 0 if kind == 2 else w.apples_eaten))
        return n

    def put(st):
        for k, v in st[0].items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(st[1])

    def get():
        return {k: copy.deepcopy(getattr(ag, k)) for k in R.STATE}, copy.deepcopy(ag.rng.bit_generator.state)

    def exam(part, st):
        own = get()
        put(st)
        ag.learning = False
        for k in range(R.EXAM):
            live(part, k)
        ag.learning = True
        put(own)

    ag.attach(snake)
    for k in range(R.SCHOOL):
        live(0, k)
    st, kb, left = get(), 0, []
    exam(1, st)
    for r in range(rounds):
        ag.attach(buttons)
        n = 0
        while n < R.LONG:
            n, kb = n + live(10 * r + 2, kb), kb + 1
        ag.attach(snake)
        left.append(int(ag.memory()[2].sum()))
        exam(10 * r + 3, st)
        for k in range(R.HOME):
            live(10 * r + 4, R.HOME * r + k)
    h = hashlib.sha256()
    for i in ag.mine:
        for q in ag.parts(i).values():
            for x in q.values():
                h.update(np.ascontiguousarray(x).tobytes())
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        np.savez_compressed(f, lives=np.array(lives, np.int32), moves=np.array(moves, np.uint8), need=np.array(need, np.float32),
                            info=json.dumps({"arm": arm, "seed": seed, "rounds": rounds, "moments": left, "weights": h.hexdigest(), "seconds": round(time.time() - t0, 1)}))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def house(kind, arm, seed, out=OUT / "houses"):
    H.run(kind, arm, seed, H.TRIES[1][1], out, make=B.Bob)


def go(fn, todo, n):
    t0 = time.time()
    print(time.strftime("%H:%M:%S"), len(todo), "to do", flush=True)
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(fn, *j) for j in todo]), 1):
            f.result()
            if i % 24 == 0 or i == len(todo):
                m = (time.time() - t0) / 60
                print(time.strftime("%H:%M:%S"), i, "of", len(todo), f"in {m:.1f} min", flush=True)
    print("ALLDONE", flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2])
    if what == "houses":
        go(house, [(k, a, s) for s in HOUSES for k in ("half", "surprise") for a in ("bob", "stayed") if not H.done(H.path(OUT / "houses", k, a, s))], n)
    elif what == "trips":
        go(trips, [(a, s) for s in TRIPS for a in ("today", "new", "half") if not R.done(R.path(OUT / "trips", a, s))], n)
