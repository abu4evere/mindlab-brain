"""Blind check of the control for "the act": written from control.md and the raw json files only.

Reuses the statistics and the probe of my own first check (recompute_blind.py).
Run:  python -B recompute_control_blind.py > recompute_control_blind_out.txt
"""

import json
import math
import os
import sys

import recompute_blind as rb  # my own first check; also sets one thread
import numpy as np

CTRL = r"D:\mindlab\portable\output\look_inside_control"
KEYS = ("act_gap", "dn_straight", "p_straight", "far_gap", "far_dn_straight", "far_p_straight")


def checks(new, old):
    print("DATA CHECKS")
    print(f"  files read: {len(new)}; match is True in {sum(d['match'] is True for d in new.values())}; body and seed agree with "
          f"the file name in {sum(d['body'] == b and d['seed'] == s for (b, s), d in new.items())}; "
          f"non-finite numbers: {sum(not math.isfinite(v) for d in new.values() for v in rb.numbers(d))}")
    looks = exact = 0
    worst = dict.fromkeys(("act_gap", "dn_straight", "p_straight", "walls"), 0.0)
    for key, d in new.items():
        a, b = d["reads"], old[key]["reads"]
        assert [r["after"] for r in a] == [r["after"] for r in b] == [k for k in rb.LOOKS if k <= rb.BODIES[key[0]][1]]
        for x, y in zip(a, b):
            looks += 1
            exact += x["act_gap"] == y["act_gap"]
            for k in worst:
                worst[k] = max(worst[k], abs(x[k] - y[k]))
    print(f"  same looks as the first run in every file; act_gap exactly equal in {exact}/{looks} looks")
    print("  largest difference from the first run: " + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()))
    print()


def reading(new):
    for body, (seeds, _) in rb.BODIES.items():
        rr = [new[body, s]["reads"] for s in seeds]
        after = [r["after"] for r in rr[0]]
        c = {k: np.array([[r[k] for r in reads] for reads in rr], dtype=float) for k in KEYS + ("walls",)}
        wall = c["act_gap"] - c["far_gap"]
        print(f"=== {body.upper()} (n = {len(rr)}, last look after life {after[-1]}) ===")
        print("  mean over seeds, [95% bootstrap interval]")
        last = rb.show("wall part, last look", wall[:, -1])
        grow = rb.show("wall part, growth since birth", wall[:, -1] - wall[:, 0])
        ok = last[0] > 0 and grow[0] > 0
        print("  VERDICT: " + ("the wall itself makes the act look bad" if ok else "the act result is WITHDRAWN"))
        print("  described:")
        rb.show("far gap, last look", c["far_gap"][:, -1])
        rb.show("far_p_straight - p_straight, last look", c["far_p_straight"][:, -1] - c["p_straight"][:, -1])
        rb.show("far_p_straight, last look", c["far_p_straight"][:, -1])
        rb.show("far_dn_straight, last look (true +0.005)", c["far_dn_straight"][:, -1])
        rb.show("wall part at birth", wall[:, 0])
        rb.show("far gap at birth", c["far_gap"][:, 0])
        print(f"  share of the last act gap that is there with the wall far (ratio of means): "
              f"{c['far_gap'][:, -1].mean() / c['act_gap'][:, -1].mean():.3f}")
        print("  all looks, means over seeds:")
        print("  after  walls  act_gap  far_gap  wall part (n>0)  dn_str  far_dn  p_str  far_p")
        for j, k in enumerate(after):
            m = {q: v[:, j].mean() for q, v in c.items()}
            print(f"  {k:5d}  {m['walls']:5.2f}  {m['act_gap']:+7.3f}  {m['far_gap']:+7.3f}  {wall[:, j].mean():+7.3f} ({(wall[:, j] > 0).sum():2d})"
                  f"     {m['dn_straight']:+6.3f}  {m['far_dn_straight']:+6.3f}  {m['p_straight']:5.3f}  {m['far_p_straight']:5.3f}")

        print("  NOT IN THE PLAN (exploratory):")
        lives, crashes, falls = [], [], 0
        for i, s in enumerate(seeds):
            hit = [j for j in range(1, len(after)) if wall[i, j] > 2]
            if hit:
                j = hit[0]
                lives.append(after[j])
                crashes.append(c["walls"][i, j])
                back = [after[q] for q in range(j + 1, len(after)) if wall[i, q] <= 2]
                falls += bool(back)
                first = f"first > 2 after life {after[j]:2d}, wall crashes {int(c['walls'][i, j]):2d}" + (f"; back to 2 or less after lives {back}" if back else "")
            else:
                first = "never above 2 after birth"
            print(f"    {s}: wall part {wall[i, 0]:+7.3f} -> {wall[i, -1]:+7.3f}  far gap {c['far_gap'][i, 0]:+7.3f} -> {c['far_gap'][i, -1]:+7.3f}  "
                  f"far_p {c['far_p_straight'][i, -1]:.2f}  {first}")
        print(f"  wall part above 2: reached by {len(lives)}/{len(seeds)}, never by {len(seeds) - len(lives)}; among those who reach it, median "
              f"{np.median(lives):g} lives (range {min(lives)}-{max(lives)}), median {np.median(crashes):g} wall crashes "
              f"(range {min(crashes):g}-{max(crashes):g}); {falls} of them are at 2 or less again at a later look; "
              f"already above 2 at birth: {int((wall[:, 0] > 2).sum())}")
        lo, hi = int(wall[:, -1].argmin()), int(wall[:, -1].argmax())
        print(f"  last wall part: smallest {wall[lo, -1]:+.3f} (seed {seeds[lo]}), largest {wall[hi, -1]:+.3f} (seed {seeds[hi]})")
        rho, p = rb.spearman(c["walls"][:, -1], wall[:, -1])
        print(f"  Spearman, wall crashes so far vs last wall part: rho = {rho:+.3f}, two-sided permutation p = {p:.4f} (n = {len(seeds)})")
        print()


def own_probe(new):
    """My probe's treadmill numbers on Bobs trained here, in full precision, against the control's raw files."""
    sys.path.insert(0, rb.REPO)
    from portable.agent import Agent
    from portable.config import Config
    from portable.core.imagine import plan
    from portable.worlds.smell_snake import SmellSnakeWorld
    from portable.worlds.snake import SnakeWorld

    print("=== MY OWN PROBE against the control's files (mine | raw | difference) ===")
    worst = dict.fromkeys(("far_gap", "far_dn_straight", "far_p_straight"), 0.0)
    for seed in (200, 201, 700, 701):
        body = "eyes" if seed < 700 else "noeyes"
        kw = dict(size=10, n_apples=2, life=600)
        make = (lambda: SnakeWorld(**kw)) if body == "eyes" else (lambda: SmellSnakeWorld(mode="smell", **kw))
        agent, world = Agent(Config(), np.random.default_rng(seed)), make()
        agent.attach(world)
        raw = {r["after"]: r for r in new[body, seed]["reads"]}
        for k in range(6):
            if k in (0, 3, 5):
                gap, dn = rb.probe(agent, make)["tread"]
                R, go = rb.Reader(agent), []
                for col in (2, 4, 5, 7):
                    obs, _ = rb.walk(make(), col)
                    h = agent.h.copy()
                    for t in range(7):
                        d = np.zeros(1) if t == 0 else obs[t].needs - obs[t - 1].needs
                        h = R.encode(obs[0].senses, None if t == 0 else 1, d, h)
                    go.append(plan(h, 3, R.emb, R, R, obs[-1].needs, lambda a: 0.0, agent.cfg, np.random.default_rng(0))[0] == 1)
                mine = {"far_gap": gap, "far_dn_straight": dn, "far_p_straight": np.mean(go)}
                print(f"  {body} {seed} after {k} lives: " + "; ".join(
                    f"{q} {mine[q]:+.6f} | {raw[k][q]:+.6f} | {mine[q] - raw[k][q]:+.1e}" for q in worst))
                for q in worst:
                    worst[q] = max(worst[q], abs(mine[q] - raw[k][q]))
            if k == 5:
                break
            obs = world.reset(seed * 100 + k)
            while not obs.done:
                a = agent.act(obs)
                obs2 = world.step(a)
                agent.learn(obs, a, obs2)
                obs = obs2
    print("  largest absolute difference: " + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()))


if __name__ == "__main__":
    DATA = {}
    for _b, (_seeds, _) in rb.BODIES.items():
        for _s in _seeds:
            with open(os.path.join(CTRL, f"{_b}_{_s}.json"), encoding="utf-8") as _f:
                DATA[_b, _s] = json.load(_f)
    checks(DATA, rb.load())
    reading(DATA)
    own_probe(DATA)
