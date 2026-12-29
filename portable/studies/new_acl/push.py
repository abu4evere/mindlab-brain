"""Why does he push what never gives? (design/portable_brain/new_acl_v1.md, "Next"; 29 Dec 2026.) Only looking: nothing in the land or in Bob is changed.
  python push.py run seed steps        python push.py show seed seed ...
Closed shells. Moments: `hard` a ripe hard fruit left, ahead or right of him; `good` an ordinary good ripe fruit there and no hard one (1 of 3 kept); `nothing` neither (1 of 40 kept).
Read out for each of his four moves, just before he moves: hunger he thinks it takes away now, how sure he is of being stopped, what the place after it is worth to him, all he sees ahead without the pull of the new, and that pull."""
import json
import sys

import numpy as np
import shell                                                                # first: it says where `reach` is
import reach
from reach import DIR

OUT = shell.OUT.parent / "push"
STOP = 2 * shell.KINDS                                                      # where in his senses "something stopped me" is


def guesses(ag, hunger):
    q, n = ag._bundles[ag._attached_id], np.array([hunger])
    ahead = ag.scores(ag.h, n, [0.0] * 4)
    out = []
    for a in range(4):
        e = q.adapter.act_emb[a]
        z, d = q.model.predict(ag.h, e, q.head)
        out.append([-100 * float(d[0]), float(q.heads.action.forward(ag.h, e)[STOP]), float(ag.cfg.gamma * q.value.v(z)), float(ahead[a]), float(q.lp.bonus(ag.region, a)) if ag.region is not None else 0.0,
                    float(ag.cfg.reward_scale * (hunger ** 2 - np.clip(hunger + d[0], 0, 1) ** 2))])
    return out


def run(seed, steps):
    agents, rows, vain, last, dice, born, old = {}, [], {}, {}, np.random.default_rng(1), reach.born, shell.Shells.step

    def noted(kind, s):
        agents[s - 5_000_000 - 10_000 * seed] = ag = born(kind, s)
        return ag

    def step(self, moves):
        ripe, asked, n = {at for at, q in self.trees.items() if q[0] <= 0}, [], self.laws.size
        for b, a in zip(self.bodies, moves):
            p = [(b.at[0] + int(DIR[(b.heading + i - 1) % 4][0]), b.at[1] + int(DIR[(b.heading + i - 1) % 4][1])) for i in range(3)]
            hard = [i for i in range(3) if p[i] in ripe]
            good = [i for i in range(3) if 0 <= p[i][0] < n and 0 <= p[i][1] < n and self.kind[p[i]] == self.good and self.wait[p[i]] <= 0]
            what, i = ("hard", hard[0]) if hard else ("good", good[0]) if good else ("nothing", -1)
            if what == "hard" or dice.random() < (1 / 3 if good else 1 / 40):
                x = dict(what=what, who=b.k, t=b.t, i=i, a=a, vain=vain.get(b.k, 0), again=int(hard != [] and last.get(b.k) == p[i]), hunger=b.hunger, pouch=int(b.pouch >= 0), says=guesses(agents[b.k], b.hunger))
                asked.append((b, x))
            last[b.k] = p[a] if a < 3 and p[a] in ripe else None
            vain[b.k] = vain.get(b.k, 0) + int(last[b.k] is not None)
        h = {b.k: b.hunger for b, _ in asked}
        out = old(self, moves)
        for b, x in asked:
            x.update(real=100 * (h[b.k] - b.hunger), stopped=b.stopped)
            rows.append(x)
        return out
    reach.born, shell.Shells.step = noted, step
    r = shell.life("closed", seed, steps)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{seed}.json").write_text(json.dumps(rows))
    print(len(rows), "moments, to step", r["end"], round(r["seconds"]), "s", flush=True)


def show(seeds):
    R = [dict(x, land=s) for s in seeds for x in json.loads((OUT / f"{s}.json").read_text())]
    G = np.array([x["says"] for x in R])
    at = lambda f: np.array([bool(f(x)) for x in R])
    late, where, a = at(lambda x: x["t"] >= 1_000), np.array([max(0, x["i"]) for x in R]), np.array([x["a"] for x in R])
    N = np.arange(len(R))
    print(f"lands {seeds}, closed shells; his own guesses just before he moves; hunger in hundredths of a whole hunger")

    def line(name, m):
        if m.sum() < 20:
            return print(f"{name:58s}{m.sum():6d} moments, too few")
        i, g = where[m], G[m]
        k = np.arange(m.sum())
        rest = g[:, :, 3].copy()
        rest[k, i] = -np.inf
        o = rest.argmax(1)                                                  # his best other move
        p, q = g[k, i].mean(0), g[k, o].mean(0)
        went = a[m] == i
        print(f"{name:58s}{m.sum():6d}{len({(R[j]['land'], R[j]['who']) for j in N[m]}):5d}{100 * went.mean():7.1f} |{p[0]:7.1f}{q[0]:7.1f} |{p[1]:6.2f}{q[1]:6.2f} |{p[5]:+6.2f}{q[5]:+6.2f} |{p[2]:+6.2f}{q[2]:+6.2f} |{p[3]:+6.2f}{q[3]:+6.2f} |{p[4]:6.2f}{q[4]:6.2f}")
    print(f"{'':58s}{'moments':>6s} Bobs goes there | hunger taken: there, best other | stopped | this step's worth | the place after | all ahead | pull of the new")
    hard, good = at(lambda x: x["what"] == "hard"), at(lambda x: x["what"] == "good")
    line("ripe hard fruit, his first 1,000 steps", hard & ~late)
    line("ripe hard fruit, later", hard & late)
    line("  of these he pushes", hard & late & (a == where))
    line("  of these he does not", hard & late & (a != where))
    line("  pushed this very one just before", hard & late & at(lambda x: x["again"]))
    line("ordinary good ripe fruit, first 1,000 steps", good & ~late)
    line("ordinary good ripe fruit, later", good & late)
    print("ripe hard fruit, by how many pushes he has made in vain")
    for lo, hi in ((0, 9), (10, 24), (25, 49), (50, 99), (100, 10 ** 9)):
        line(f"  {lo} to {hi}" if hi < 10 ** 9 else f"  {lo} and more", hard & at(lambda x: lo <= x["vain"] <= hi))
    m = hard & late & (a == where)
    pull = np.mean([np.argmax(G[j, :, 3]) != a[j] for j in N[m]])
    print(f"late pushes he would not have made without the pull of the new: {100 * pull:.1f} of 100; really stopped at a push: {np.mean([R[j]['stopped'] for j in N[m]]):.2f}; hunger a late push really took away {np.mean([R[j]['real'] for j in N[m]]):.1f}, a step to a good fruit {np.mean([R[j]['real'] for j in N[good & late & (a == where)]]):.1f}")
    free = at(lambda x: x["what"] == "nothing") & late
    print(f"nothing near: he foresees being stopped {G[free][:, :3, 1].mean():.2f} for a step, really {np.mean([R[j]['stopped'] for j in N[free] if a[j] < 3]):.2f}")


if __name__ == "__main__":
    run(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == "run" else show([int(x) for x in sys.argv[2:]])
