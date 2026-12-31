"""A stone he can carry: a look with walkers of ours, no Bob (31 December 2026; second law of new_acl_v1.md: "a heavy stone he can carry and put down: may it do what the other one did?"). Which weight lets a stone pay at all?
The land with hard fruits (shell.py), and as many loose stones as trees. Who has a stone right ahead and an empty pouch can take it up with the fourth move, the one that is there already. Two laws, no word about what a stone is for:
  heavy    who carries it burns `cost` more hunger in every step
  force    who pushes with it pushes with its weight too: one crack more, as much as another body would add. (Alone one crack a step, and one heals: never open. With a stone two: open at the second push.)
Who dies drops it where he falls.
Everybody follows his nose and goes to a piece that lies within 3 cells. Half of the first ones also take a stone that lies within 3 cells, keep it for life, and push a ripe hard fruit within 3 cells until it bursts. A child is what its parent was; its hands are empty.
Beside it `dead`: the same stones, the same walkers, but a stone adds nothing to a push. They too open a fruit when two of them stand at it; so dead at cost 0 shows what pushing alone is worth.
GUESSES (11:50, before the first run), carriers of 100 bodies in the end: cost .15: 70 (more than 50: 75 of 100); .3: 55; .6: 25; dead at .15: 20. The bare ones gain too, they eat of the pieces.
  Added 11:51 (written here first as 11:53, ahead of the clock), after one land of 600 steps for the time it takes (there dead ones opened 30 fruits in 1,000 steps, two at a time): dead at cost 0: 50.
CAME OUT (12:06, stone_out.txt, 8 lands): cost .15: 66 +- 11; .3: 35 +- 8; .6: 9 +- 4; dead at .15 and at 0: all gone. So a stone pays only while it is light (up to about a quarter more hunger), and only because of what it does. My guesses for .3, .6 and both dead ones were too high.
  python stone.py workers lands steps force:cost,..."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "growing"), str(HERE)]
import people as P  # noqa: E402
import shell as H  # noqa: E402
import numpy as np  # noqa: E402
from portable.worlds import growing  # noqa: E402

FIRST, SIZE, MOST, SEE = 48, 62, 240, 3
far = lambda p, q: abs(p[0] - q[0]) + abs(p[1] - q[1])
ahead = lambda b: (b.at[0] + int(H.DIR[b.heading][0]), b.at[1] + int(H.DIR[b.heading][1]))


class Body(H.Body):
    force, more, holds = 1, .15, False

    def cost(self):
        return super().cost() * (1 + self.more * self.holds)

    def _move(self, a):
        land = self.land
        if a == 3:                                                          # walkers use the fourth move for stones only
            to = ahead(self)
            if not self.holds and to in land.loose:
                land.loose.discard(to)
                self.holds, self.since = True, self.t
            kept, land.kind[to] = land.kind[to], -1                          # and take no fruit with it
            super()._move(a)
            land.kind[to] = kept
        else:
            d = H.DIR[(self.heading + a - 1) % 4]
            q = land.trees.get((self.at[0] + int(d[0]), self.at[1] + int(d[1])))
            if self.holds and q is not None and q[0] <= 0:
                q[1] += self.force
            super()._move(a)
        if self.ended and self.holds:
            land.loose.add(self.at)

    def _obs(self):
        return None


def live(job):
    force, cost, seed, steps = job
    growing.Mortal, Body.force, Body.more = Body, force, cost
    land, dice, n = H.Shells(seed, FIRST, replace(P.More(), size=SIZE, most=MOST)), np.random.default_rng([seed, 9]), SIZE
    d = np.random.default_rng([seed, 23])
    land.loose = {(int(c) // n, int(c) % n) for c in d.permutation(n * n)[:len(land.trees)]} - set(land.trees)
    kind = {b.k: b.k % 2 == 1 for b in land.bodies}
    got, pieces, lived, held, last, opened = [0, 0], [0, 0], [0, 0], 0, [], 0
    for t in range(steps):
        moves, lie = [], list(land.pieces)
        ripe = [at for at, q in land.trees.items() if q[0] <= 0]
        for b in land.bodies:
            close = lambda things: min(((far(p, b.at), p) for p in things), default=(99, None))
            tree = close(ripe) if b.holds else (99, None)
            if tree[0] == 1:                                                # he stands at it: push on
                moves.append(P.towards(b, tree[1]))
                continue
            if not b.stopped:
                piece = close(lie)
                if piece[0] <= SEE:
                    moves.append(P.towards(b, piece[1]))
                    continue
                if tree[0] <= SEE:
                    moves.append(P.towards(b, tree[1]))
                    continue
                if kind[b.k] and not b.holds:
                    if ahead(b) in land.loose:
                        moves.append(3)
                        continue
                    stone = close(land.loose)
                    if 0 < stone[0] <= SEE:
                        moves.append(P.towards(b, stone[1]))
                        continue
            moves.append(P.nose(b, dice))
        had = dict(land.ate_pieces)
        land.step(moves)
        for b in land.born:
            kind[b.k] = kind[b.parent.k]
        for b in land.bodies:
            k = int(kind[b.k])
            got[k], lived[k], held = got[k] + (b.ate == 1), lived[k] + 1, held + b.holds
        for k, v in land.ate_pieces.items():
            pieces[kind[int(k)]] += v - had.get(k, 0)
        if not land.bodies:
            break
        if t >= steps * 5 / 6:
            last.append(np.mean([kind[b.k] for b in land.bodies]))
    r = lambda x: [1000 * v / max(1, m) for v, m in zip(x, lived)]
    return dict(share=100 * float(np.mean(last)) if last else None, bites=r(got), pieces=r(pieces), held=100 * held / max(1, lived[1]), bodies=len(land.bodies), opened=1000 * sum(bool(w) for _, w in land.log) / (t + 1), burst=1000 * len(land.log) / (t + 1), full=land.full)


if __name__ == "__main__":
    t, workers, lands, steps = time.time(), *map(int, sys.argv[1:4])
    arms = [(int(a.split(":")[0]), float(a.split(":")[1])) for a in sys.argv[4].split(",")]
    jobs = [(*a, 990_300 + s, steps) for s in range(lands) for a in arms]
    with ProcessPoolExecutor(workers) as ex:
        R = dict(zip(jobs, ex.map(live, jobs)))
    print(f"{lands} lands, {steps} steps, {FIRST} first ones, half of them take a stone ({time.time() - t:.0f} s)")
    for a in arms:
        X = [R[(*a, 990_300 + s, steps)] for s in range(lands)]
        s = np.array([x["share"] for x in X if x["share"] is not None])
        e = 2.1 * s.std(ddof=1) / len(s) ** .5 if len(s) > 1 else 0
        m = lambda q, i=None: np.mean([x[q] if i is None else x[q][i] for x in X])
        print(f"{'stone' if a[0] else 'dead '} cost {a[1]:<4}: carriers {s.mean():.0f} +- {e:.0f} of 100 bodies in the end ({' '.join(f'{x:.0f}' for x in s)}) | they hold one {m('held'):.0f} of 100 steps | hard fruits in 1,000 steps: opened {m('opened'):.0f}, by the wind {m('burst') - m('opened'):.0f}"
              f" | meals in 1,000 steps: carriers {m('bites', 1):.1f} (pieces {m('pieces', 1):.1f}), bare {m('bites', 0):.1f} (pieces {m('pieces', 0):.1f}) | bodies {m('bodies'):.0f} | limit {sum(x['full'] for x in X)}", flush=True)
