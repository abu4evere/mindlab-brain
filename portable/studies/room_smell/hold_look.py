"""Look 27 (25 Dec 2026, morning): where does the sound go? Not a test, no rule for pass or fail.
  python hold_look.py run [workers]
  python hold_look.py show
In sound_look.py Bob did not use a tone that comes and goes. Written there as "most likely, not tested": nothing pushes him to hold on to it. There are two ways to fail, and they need different cures:
  LOST      a few steps after the tone it is no longer in his head (his 24 inner numbers)
  NOT USED  it is still in his head, but the parts that predict and choose make nothing of it
The same 48 old Bobs (4000-4047) live the same 10,000 steps again (1 in 5; 1 in 20). Then, learning off, 2,000 steps in room A and 2,000 in room B, one life here, one there, new rooms. At every step his 24 numbers are written down. Then a reader (ridge regression on the 24 numbers, one for every distance from the last tone) says which tone it was. It learns on one half of the lives and is asked on the other half, then the other way round. 50% = nothing to read, 100% = it is all there.
his head     as he lived it
sound off    the same Bob, the same moves, the same rooms, but his ear hears nothing: what can be read without the tone (a bite also tells him where he is)
newborn      the same rooms, moves and tones go through the head he had at birth, wired by dice, never taught: does learning make him hold a sound longer, or shorter?
GUESSES (25 Dec, 08:59, before the first life of these Bobs; practice Bobs 1900 and 1901 were used only to see that it runs: the walk played again with the ear on gives his own head, number for number, and a reader of dice gets 50), 1 in 20, his head: at the tone 99, one step later 90, 3-4 later 70, 10-19 later 55. Sound off: 52. Newborn: one step later 95, 3-4 later 80, 10-19 later 58: he holds it longer than the taught head (60%).
  So I expect mostly LOST (70%). 1 in 5, his head, 4 steps later: 80."""
import copy
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import sound as N

S = N.S
OUT, SEEDS, ARMS, EACH = S.HERE.parents[1] / "output" / "hold", range(4000, 4048), ("1 in 5", "1 in 20"), 2_000
HEADS = ("his head", "sound off", "newborn")
BINS = {"1 in 5": ((0, 0), (1, 1), (2, 2), (3, 3), (4, 4)), "1 in 20": ((0, 0), (1, 1), (2, 2), (3, 4), (5, 9), (10, 19))}


def file(arm, seed):
    return OUT / f"{arm.replace(' ', '_')}_{seed}.npz"


def walk(L):
    """2,000 steps in each room, learning off, by a copy of him. Rows: room, life, steps since the tone; the three heads."""
    w, new = L.test, S.B.Bob("today", L.seed)
    assert new.attach(L.test) == 0
    new.learning = False
    L.exam(lambda b: L.set(b, 0)) if not hasattr(L, "c") else None  # makes the copy
    c, day = L.c, L.day()
    for q, v in L.self_now().items():
        for n, a in c.parts(0)[q].items():
            a[...] = v[n]
    for q, v in day[0].items():
        setattr(c, q, copy.deepcopy(v))
    c.rng.bit_generator.state = copy.deepcopy(day[1])
    w.twin = False
    rows, obs, moves, heads, left, k = [], [], [], [], [EACH, EACH], 0
    while max(left):
        i = k % 2
        if left[i]:
            L.set(w, i)
            o = w.reset(S.R.room(L.seed, 4, k))
            while not o.done and left[i]:
                a = c.act(o)
                rows.append((i, k, w.t % w.every)), obs.append(o), moves.append(a), heads.append(c.h.copy())
                left[i] -= 1
                o = w.step(a)
        k += 1
    out = [np.array(heads)]
    for bob, mute in ((c, True), (new, False)):
        for q, v in day[0].items():
            setattr(bob, q, copy.deepcopy(v))
        if bob is new:
            bob.h, bob.h_slow = np.zeros_like(c.h), np.zeros_like(c.h_slow)
        h = []
        for t, o in enumerate(obs):
            x = o.senses.copy()
            if mute:
                x[-2:] = 0
            bob.act(S.Obs(x, o.needs, o.done))
            bob.prev_action = moves[t]
            h.append(bob.h.copy())
        out.append(np.array(h))
    return np.array(rows), np.array(out, np.float32), np.array([o.senses[-2:] for o in obs], np.float32)


def life(arm, seed):
    p = file(arm, seed)
    if p.exists():
        return
    L = N.rooms(seed, arm)
    L.go(10_000)
    rows, heads, tone = walk(L)
    with open(p.with_suffix(".part"), "wb") as f:
        np.savez(f, rows=rows, heads=heads, tone=tone)
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(a, s) for s in SEEDS for a in ARMS if not file(a, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 12 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def read(h, room, half, hard=1.0):
    """% right on lives the reader has not seen, both rooms counted alike."""
    hit = np.zeros(len(h))
    for q in (0, 1):
        a, b = half != q, half == q
        m, s = h[a].mean(0), h[a].std(0) + 1e-9
        X, y = np.c_[(h[a] - m) / s, np.ones(a.sum())], 2.0 * room[a] - 1
        W = np.where(room[a] == 1, .5 / max(1, (room[a] == 1).sum()), .5 / max(1, (room[a] == 0).sum())) * a.sum()
        w = np.linalg.solve(X.T @ (X * W[:, None]) + hard * np.eye(X.shape[1]), X.T @ (W * y))
        hit[b] = (np.c_[(h[b] - m) / s, np.ones(b.sum())] @ w > 0) == (room[b] == 1)
    return 50 * (hit[room == 0].mean() + hit[room == 1].mean())


def show():
    iv, sh = S.H.interval, S.H.show
    for arm in ARMS:
        T = {h: np.zeros((len(SEEDS), len(BINS[arm]))) for h in HEADS}
        for i, s in enumerate(SEEDS):
            with np.load(file(arm, s)) as f:
                rows, heads = f["rows"], f["heads"].astype(float)
            half = (rows[:, 1] // 2) % 2
            for j, (lo, hi) in enumerate(BINS[arm]):
                q = (rows[:, 2] >= lo) & (rows[:, 2] <= hi)
                for n, h in zip(HEADS, heads):
                    T[n][i, j] = read(h[q], rows[q, 0], half[q])
        print(f"\nTONE {arm}: which tone was it? % right, read from his 24 numbers, 48 old Bobs\n{'steps since the tone':22s}" + "".join(f"{h:20s}" for h in HEADS) + f"{'his head - sound off':24s}his head - newborn")
        for j, (lo, hi) in enumerate(BINS[arm]):
            print(f"{f'{lo}' if lo == hi else f'{lo}-{hi}':22s}" + "".join(f"{sh(iv(T[h][:, j])):20s}" for h in HEADS) + f"{sh(iv(T['his head'][:, j] - T['sound off'][:, j])):24s}{sh(iv(T['his head'][:, j] - T['newborn'][:, j]))}")


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
