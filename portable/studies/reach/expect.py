"""What does he expect from the dig when he stands on buried food? (design/portable_brain/earth_smell_v1.md, "What comes after"; 29 Dec 2026.) Only looking: nothing in the land or in Bob is changed.
  python expect.py run seed steps       today's Bobs in a check land with the earth smell; at chosen moments his own guesses are read out just before he moves
  python expect.py show seed seed ...
Moments, always with an empty pouch: `fresh` something he or another put under him less than 3 steps ago; `good`, `bad` what lies there has lain 3 steps or more; `ahead` nothing under him, a good ripe fruit right ahead; `nothing` neither (1 of 40 is kept).
Read out: how much hunger he thinks each of the four moves takes away in this very step, and how much he values each move after thinking ahead, without and with the pull of the new."""
import json
import sys

import earth
import numpy as np
import reach
from reach import DIR, long

OUT = earth.OUT.parent / "expect"


def run(seed, steps):
    agents, rows, dice, born, old = {}, [], np.random.default_rng(1), reach.born, earth.OLD_STEP

    def noted(kind, s):
        agents[s - 5_000_000 - 10_000 * seed] = ag = born(kind, s)
        return ag

    def step(self, moves):
        asked = []
        for b, a in zip(self.bodies, moves):
            if b.pouch >= 0 or b.k not in agents:
                continue
            x, to = self.buried.get(b.at), (b.at[0] + int(DIR[b.heading][0]), b.at[1] + int(DIR[b.heading][1]))
            inside = 0 <= to[0] < self.laws.size and 0 <= to[1] < self.laws.size
            what = ("ahead" if inside and self.kind[to] == self.good and self.wait[to] <= 0 else "nothing") if x is None else "fresh" if self.t - (x[1] - self.laws.keep) < 3 else "good" if x[0] == self.good else "bad"
            if what == "nothing" and dice.random() > .025 or what == "ahead" and dice.random() > .2:
                continue
            ag = agents[b.k]
            q, z, n = ag._bundles[ag._attached_id], ag.h, np.array([b.hunger])
            think = [-float(q.model.predict(z, q.adapter.act_emb[i], q.head)[1][0]) for i in range(4)]
            pull = [q.lp.bonus(ag.region, i) for i in range(4)]
            asked.append((b, [what, b.k, b.t, a, b.hunger, think, ag.scores(z, n, [0.0] * 4).tolist(), ag.scores(z, n, pull).tolist()]))
        out = old(self, moves)
        for b, r in asked:
            rows.append(r + [r[4] - b.hunger])
        return out
    reach.born, earth.OLD_STEP = noted, old
    long.QuickGround.step, long.Quick._obs, reach.KINDS = step, earth.nose, (16, 16)
    r = reach.live("mixed", seed, steps, read=False)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{seed}.json").write_text(json.dumps(dict(rows=rows, lives=len(r["lives"]), end=r["end"])))
    print(len(rows), "moments,", len(r["lives"]), "lives, to step", r["end"], round(r["seconds"]), "s")


def show(seeds):
    R = [x for s in seeds for x in json.loads((OUT / f"{s}.json").read_text())["rows"]]
    print(f"{len(R)} moments from lands {seeds}. Taken away = hunger, in hundredths of a whole hunger")
    print(f"{'moment':9s}{'age':>12s}{'moments':>9s}{'digs':>7s} of 100 | he thinks this step takes away: turn left, ahead, turn right, dig | the dig really did | dig minus his best other move, thinking ahead: without pull, with pull | dig is his best without pull, of 100")
    for what in ("fresh", "good", "bad", "ahead", "nothing"):
        for lo, hi in ((0, 1_000), (1_000, 10 ** 9)):
            Q = [r for r in R if r[0] == what and lo <= r[2] < hi]
            if not Q:
                continue
            a = np.array([r[3] for r in Q])
            think, s0, s1, real = (np.array([r[i] for r in Q]) for i in (5, 6, 7, 8))
            gap = lambda s: s[:, 3] - s[:, :3].max(1)
            print(f"{what:9s}{f'{lo} on' if hi > 10 ** 8 else f'under {hi}':>12s}{len(Q):9d}{100 * (a == 3).mean():7.1f}        | " + " ".join(f"{100 * v:6.2f}" for v in think.mean(0)) + f" | {100 * real[a == 3].mean() if (a == 3).any() else np.nan:6.1f} | {gap(s0).mean():+7.3f} {gap(s1).mean():+7.3f} | {100 * (gap(s0) > 0).mean():5.1f}")


if __name__ == "__main__":
    run(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == "run" else show([int(x) for x in sys.argv[2:]])
