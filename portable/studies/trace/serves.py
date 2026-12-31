"""Sums with a walker of ours, never a Bob: he carries two ways of learning (one step; the reach .9, cut where he did not do his best), both drawn from the very same kept moments, and lives by one at a time. Which one? The one under which he was lately less hungry; now and then the other. (design/portable_brain/which_way_serves_v1.md)
Nothing tells him in what room he is or which way is right there. NO BOB LIVES LIKE THIS without the creator's yes.
  ways: old, cut (always the one), feels (as above), coin (one or the other by a coin, each stretch: having both, without choosing)
  python serves.py run workers seeds | show"""
import json
import sys

import back as K
import numpy as np
from sums import Lines

from portable.worlds.late import LateLand

ROOMS, STEPS, OUT = {"0": 0, "4": 4, "8": 8, "dice": (2, 6)}, 8_000, K.HERE.parents[1] / "output" / "serves"
SEEDS = range(990_200, 990_224)                                             # walkers only
WAYS = {"old": ("old", 0), "cut": ("cut", 0), "coin 400": ("coin", 400), "feels 200": ("feels", 200), "feels 400": ("feels", 400), "feels 800": ("feels", 800)}
TRY, FADE = .2, .7                                                          # one stretch in five the other way; an older stretch counts .7 of the next. Only the second half of a stretch is counted: the first half is still full of the other's hunger (the council)


class Two(Lines):
    """The lines of sums.py, drawn twice from the same moments every 50 steps."""
    def __init__(self, k, seed):
        super().__init__(k, 0.0, seed)
        self.live_by, self.both = 0, [None, None]

    def act(self, s, dice=.1, keep=True):
        self.R = self.both[self.live_by]
        return super().act(s, dice, keep)

    def felt(self, g, live):
        kept, out = K.worths, []

        def two(*q):                                                        # sums.py asks for one lesson; here both are drawn, each held as strongly as it needs
            X, gg = q[0], q[2]
            for cut, b in ((False, 0.0), (True, .9)):
                hold = K.HOLD
                while True:
                    w = kept(*q[:7], hold, b, cut)
                    if hold > 10 or np.abs(X @ w.T).max() <= np.abs(gg).max() / (1 - K.FAR) + 1e-9:
                        break
                    hold *= 10
                out.append(w)
            return out[0]
        K.worths = two
        super().felt(g, live)
        K.worths = kept
        if out:
            self.both = out[:2]


def one(q):
    way, room, seed = q
    how, long = WAYS[way]
    land = LateLand(seed, ROOMS[room])
    b, w, toss = land.bodies[0], Two(3, seed), np.random.default_rng([seed, 98])
    o, k, felt, by, bites = b.reset(0), 0, [], [], [0, 0]
    w.live_by, mean, start = int(how == "cut"), [None, None], 0
    for t in range(1, STEPS + 1):
        h = b.hunger
        o = b.step(w.act(o.senses))
        w.felt(10 * (h ** 2 - b.hunger ** 2), 0 if b.ended else 1)
        felt.append(b.hunger), by.append(w.live_by)
        if b.ate >= 0 and t > STEPS - 2_000:
            bites[b.ate] += 1
        if b.ended:
            k += 1
            o = b.reset(k)
            w.last, w.prev = None, -1
        if long and t % long == 0:
            m = float(np.mean(felt[start + long // 2:]))
            mean[w.live_by] = m if mean[w.live_by] is None else FADE * mean[w.live_by] + (1 - FADE) * m
            start = t
            if how == "coin":
                w.live_by = int(toss.random() < .5)
            elif None in mean:
                w.live_by = mean.index(None)
            else:
                best = int(mean[1] < mean[0])
                w.live_by = 1 - best if toss.random() < TRY else best
    f = lambda v: [round(float(np.mean(v[i:i + 2_000])), 4) for i in range(0, STEPS, 2_000)]
    r = dict(way=way, room=room, seed=seed, hunger=f(felt), longer=f(by), bites=bites, bodies=k, thinks=mean)
    p = OUT / way.replace(" ", "") / room / f"{seed}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(r))
    return q


def show():
    R = {}
    for p in OUT.glob("*/*/*.json"):
        r = json.loads(p.read_text())
        R.setdefault((r["way"], r["room"]), {})[r["seed"]] = r
    late = lambda r: 100 * np.mean(r["hunger"][1:])
    say = lambda v: f"{v.mean():+5.1f} [{v.mean() - 2.07 * v.std(ddof=1) / len(v) ** .5:+.1f}, {v.mean() + 2.07 * v.std(ddof=1) / len(v) ** .5:+.1f}]"
    for room in ROOMS:
        print(f"food works {room} steps after the bite" if room != "dice" else "food works 2 to 6 steps after, by dice")
        for way in WAYS:
            d = R.get((way, room))
            if d and len(d) > 2:
                n = sorted(d)
                x = np.array([late(d[i]) for i in n])
                line = f"  {way:10s} hunger from step 2,000 on {x.mean():4.1f}; bodies {np.mean([d[i]['bodies'] for i in n]):3.0f}; last 2,000 steps: good {np.mean([d[i]['bites'][1] for i in n]):3.0f}, bad {np.mean([d[i]['bites'][0] for i in n]):3.0f}, lived by the longer lesson {100 * np.mean([d[i]['longer'][-1] for i in n]):3.0f} of 100"
                for other in ("old", "cut", "coin 400"):
                    if way.startswith("feels") and (other, room) in R:
                        e = R[other, room]
                        m = [i for i in n if i in e]
                        line += f"; minus {other} {say(np.array([late(d[i]) - late(e[i]) for i in m]))}"
                print(line)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        import time
        jobs, t = [(w, r, s) for s in SEEDS[:int(a[2])] for r in ROOMS for w in WAYS if not (OUT / w.replace(" ", "") / r / f"{s}.json").exists()], time.time()
        print(len(jobs), "to go", flush=True)
        with ProcessPoolExecutor(int(a[1])) as ex:
            for n, q in enumerate(as_completed([ex.submit(one, j) for j in jobs]), 1):
                q.result()
                if n % 24 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("SERVES DONE", flush=True)
    else:
        show()
