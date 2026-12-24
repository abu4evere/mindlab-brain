"""Is part 1 of "the photo" built right? The checks of the frozen plan, before any of the 48 old Bobs tries a way: throwaway Bobs 1180-1183 only, short lives and small
amounts, and not one word about how well they do. python check_photo.py"""
import contextlib
import io
import shutil
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import run_photo as Q
from run_photo import P, R
import analyse_photo as A
from portable.worlds.two_houses import TwoHouses

BOBS, STEPS, SMALL = (1180, 1181, 1182, 1183), 4_000, (160, 400, 1_600)
ok = []


def say(n, what, good):
    ok.append(bool(good))
    print(f"{n}. {what}: {'yes' if good else 'NO  <-----'}", flush=True)


def small(f, *a, **k):
    P.AMOUNTS = SMALL
    P.days.__defaults__ = (SMALL[-1],)
    return f(*a, **k)


def as_always(seed):
    """Reliving a list against pb_learn3, the reliving of his normal life, which is given the same moments (drawn evenly, so that we can name them)."""
    H, L = Q.Home(seed, 2_000), P.lib()
    ag, g, good, moved = H.ag, np.random.default_rng(seed), True, True
    n = int(ag.memory()[2].sum())
    order = np.empty(n, np.int64)
    L.pb_order(ag._c, order.ctypes.data)
    L.pb_ways(ag._c, 1, 0)
    for _ in range(40):
        at = g.integers(0, n, 16)
        old, u, rec, uni = np.ones(16, np.uint8), (at + .5) / n, np.zeros(1, np.int64), at.astype(np.int64)
        P.back(ag, H.asis)
        L.pb_learn3(ag._c, 16, old.ctypes.data, u.ctypes.data, rec.ctypes.data, uni.ctypes.data)
        a = P.keep(ag)
        P.back(ag, H.asis)
        P.relive(ag, order[at])
        b = P.keep(ag)
        good &= np.array_equal(a, b)
        moved &= not np.array_equal(a, H.asis)
    L.pb_ways(ag._c, 0, 0)
    P.back(ag, H.asis)
    return good and moved and np.array_equal(P.keep(ag), H.asis)


class Himself(Q.Home):
    """After every room of the second Bob the first one, who relived the days, plays it himself."""
    wrong = rooms_played = 0

    def play(self, way, who, amount, d, t, k):
        before = len(self.played)
        super().play(way, who, amount, d, t, k)
        if way == P.OLDSELF:
            return
        ag, w, mine = self.ag, self.test, []
        ag._identity_to_id[id(w)] = 0  # his own body, only the room is another object
        ag.learning = False
        for q, v in self.day[0].items():
            setattr(ag, q, v)
        ag.rng.bit_generator.state = self.day[1]
        o = self.see(d, t, k)[1]
        while not o.done and w.ate < 0:
            mine.append(ag.act(o))
            o = w.step(mine[-1])
        self.wrong += mine != self.played[before:]
        self.rooms_played += 1


def himself(seed):
    H = Himself(seed, 3_000)
    H.none()
    for j in H.jobs()[::9]:
        H.job(*j)
    return H.wrong == 0 and H.rooms_played > 200


def apart(seed, out):
    """The picks, written apart: from the file of step 1 alone, without the engine and without photo.py's functions."""
    import json
    rows, _, who, picks, info = Q.load(out, seed)
    with np.load(R.path(out, "today", "bob", seed)) as f:
        lives, moves, i1 = f["lives"], f["moves"], json.loads(str(f["info"]))
    w, seen, home, at = TwoHouses(), [], [], 0
    for part, k, _, look, food, n, *_ in lives:
        if part in (0, 3):
            w.look, w.good, w.twin = int(look), int(food), False
            o = w.reset((seed * 10 + int(part) // 3) * 1_000_000 + int(k))
            for a in moves[at:at + n]:
                seen.append([*o.senses, o.needs[0]]), home.append(part == 0)
                o = w.step(int(a))
        at += n
    has = [bool(int(i1["kept"][j // 4], 16) >> (3 - j % 4) & 1) for j in range(len(seen))]
    start = [j for j in range(len(seen) - 7) if all(has[j:j + 8]) and home[j] == home[j + 7]]
    good = info["runs"] == len(start) and info["first"] == sum(home) and info["end"] == len(seen)
    g = np.random.default_rng([seed, 480])
    feet = [sorted(g.choice(33, 6, replace=False)) for _ in range(480)]

    def view(x):
        v = [(sum(x[j] for j in f), c) for c, f in enumerate(feet)]
        return {c for _, c in sorted(v, key=lambda t: (round(t[0], 12), t[1]))[-24:]}

    views, inside = {}, set(start)
    for (way, d, t, k), p in zip(who, picks):
        p = [int(x) for x in p if x >= 0]
        good &= len(p) == len(set(p)) == min(100, sum(home[j] == (d == 0) for j in start) if way == P.TOLD else len(start)) and set(p) <= inside
        if way == P.OLDEST:
            good &= p == start[:100]
        elif way == P.TOLD:
            good &= all(home[j] == (d == 0) for j in p)
        elif way == P.PIECES:
            have = {b: sum(j // 1000 == b for j in start) for b in {j // 1000 for j in start}}
            took = {b: sum(j // 1000 == b for j in p) for b in have}
            most = max(took.values())
            good &= all(took[b] >= min(have[b], most - 1) for b in have)
        elif way == P.HALVES:
            early, late = (sum((j < len(seen) // 2) == e for j in p) for e in (True, False))
            good &= early == late == 50 or min(sum(j < len(seen) // 2 for j in start), sum(j >= len(seen) // 2 for j in start)) < 50
        elif way == P.PHOTO and k % 5 == 0:
            (w.look, w.good), w.twin = R.homes(seed)[d], bool(t)
            o = w.reset((seed * 10 + 3) * 1_000_000 + int(k))
            q = view([*o.senses, o.needs[0]])
            for j in start:
                if j not in views:
                    views[j] = view(seen[j])
            like = {j: len(views[j] & q) for j in start}
            good &= min(like[j] for j in p) >= max((like[j] for j in start if j not in set(p)), default=0)
    x = rows[rows[:, 0] == P.SHUFFLED]
    x = x[x[:, 4] == x[0, 4]]
    seen4 = {}
    for r in x:
        good &= r[3] != r[7]
        seen4.setdefault(tuple(r[5:8]), []).append(int(r[1]))
    return bool(good and len(seen4) == 80 and all(sorted(v) == [0, 0, 1, 1] for v in seen4.values()))


def made_up():
    g = np.random.default_rng(1)

    def bobs(a, b, spread=8.0, n=48):
        """good and bad in A and B; the rest are rooms without a bite."""
        x = np.array([a, b], float)[None] + g.normal(0, spread, (n, 2, 2))
        x = np.clip(np.concatenate([x, 100 - x.sum(2, keepdims=True)], 2), 0, 100)
        return x

    base = ((26, 50), (70, 14))

    def study(noise=8.0, **works):
        """Every way is like NONE, but for those named."""
        D = {(P.NONE, 0): bobs(*base, 3.0)}
        for w in (*A.BLIND, P.PHOTO, P.SHUFFLED, P.TOLD):
            for m in P.AMOUNTS:
                D[w, m] = bobs(*works.get(P.WAYS[w].split()[0], {}).get(m, base), noise)
        return D

    back, up, quiet = {4_000: ((60, 25), (70, 14))}, {16_000: ((60, 25), (72, 12))}, {m: ((26, 2), (70, 14)) for m in P.AMOUNTS}
    cases = [("the photo works", study(PHOTO=back, TOLD=up), dict(go=True, told=True, amounts=4_000)), ("it only stops him from eating", study(PHOTO=quiet), dict(go=False, told=False)),
             ("only the cheat works", study(TOLD=up), dict(go=False, told=True)), ("only the mix works", study(EVEN=back), dict(go=False, told=False, **{"even works": True})), ("nothing works", study(), dict(go=False, told=False, **{"even works": False})),
             ("home comes back, but the amount that is best for both houses is another one", study(PHOTO={16_000: ((60, 25), (5, 80)), 1_000: ((30, 48), (72, 12))}), dict(go=False, amounts=1_000)),
             ("the Bobs differ a lot", study(noise=25.0, PHOTO=back), dict(bobs=96)), ("the Bobs differ little", study(PHOTO=back), dict(bobs=48))]
    good = True
    for name, D, want in cases:
        d = A.decide(D)
        d["amounts"] = d["amounts"][P.PHOTO]
        if any(d[k] != v for k, v in want.items()):
            good = False
            print("   ", name, "->", {k: d[k] for k in want}, "instead of", want)
    flat = {k: np.tile(np.array([[26, 50, 24], [70, 14, 16.]]), (48, 1, 1)) for k in study()}
    d = A.decide(flat)
    good &= set(d["amounts"].values()) == {1_000} and d["even"] == P.PIECES and not d["go"] and d["bobs"] == 48
    for w, points, want in ((P.PHOTO, 22, True), (P.PHOTO, 21, False)):  # exactly on the edge: 22 points of balance, more good bites
        E = {k: v.copy() for k, v in flat.items()}
        E[w, 1_000][:, 0] = [26 + 11, 50 - (points - 11), 0]
        good &= A.decide(E)["go"] is want
    E = {k: v.copy() for k, v in flat.items()}
    sign = np.where(np.arange(48) % 2, 1, -1) * 20 * np.sqrt(47 / 48)  # a standard deviation of exactly 20
    for m in P.AMOUNTS:
        E[P.PHOTO, m][:, :, 0] += sign[:, None]
    good &= A.decide(E)["bobs"] == 48
    for m in P.AMOUNTS:
        E[P.PHOTO, m][:, :, 0] += .01 * sign[:, None]
    good &= A.decide(E)["bobs"] == 96
    return good


def main():
    t0, one, two, three = time.time(), *(tempfile.mkdtemp() for _ in range(3))
    with ProcessPoolExecutor(6) as ex:
        always, hand, fake = ex.submit(as_always, 1183), ex.submit(small, himself, 1182), ex.submit(made_up)
        for f in [ex.submit(R.run, "today", "bob", s, STEPS, one) for s in BOBS] + [ex.submit(R.run, "random", "random", s, STEPS, one) for s in BOBS]:
            f.result()
        a = [ex.submit(small, Q.run, s, one, STEPS, one) for s in BOBS]
        b, c = ex.submit(small, Q.run, 1180, two, STEPS, one), ex.submit(small, Q.run, 1181, three, STEPS, one, True)
        for f in (*a, b, c):
            f.result()
        say(1, "reliving a list = his normal reliving of the same moments, bit by bit (40 times 16 moments); putting back is exact", always.result())
        say("1b", "the second Bob plays as he would himself after reliving", hand.result())
        say(2, "the ways in another order: the same (every pick, move and bite)", Q.same(one, three, 1181, order=False))
        picks = [ex.submit(apart, s, one) for s in BOBS[:2]]
        say("3 and 4", "picks and rooms are as planned (written apart, from the file of step 1 alone)", all(f.result() for f in picks))
        say(5, "the same run twice is the same", Q.same(one, two, 1180))
        say(6, "the analysis gives the right answer on made-up Bobs", fake.result())
    say("in every run", "NONE bites as in step 1, and he himself lives on as in step 1 (moves, last weights)", all(Q.done(Q.path(one, s)) for s in BOBS))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        P.AMOUNTS = SMALL
        fine = A.sound(list(BOBS), one)
        A.main(BOBS, one, one)
    say(7, "every room played again from its moves alone is the same; the analysis runs through (its words are thrown away)", fine and "DO WE GO ON" in buf.getvalue())
    for d in (one, two, three):
        shutil.rmtree(d)
    print("ALL FINE" if all(ok) else "SOMETHING IS WRONG", f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    sys.exit(main())
