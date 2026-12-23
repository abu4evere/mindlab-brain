"""Blind check of the "look inside" study: written from plan.md, the brain's code and the raw json files only.

Part 1 recomputes the plan's "Reading" from the raw files. Part 2 is an independent probe, written from the plan's
words, run on Bobs trained here. Run:  python -B recompute_blind.py > recompute_blind_out.txt
"""

import hashlib
import json
import math
import os
import pickle
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np

REPO = r"D:\mindlab-smell"
RAW = r"D:\mindlab\portable\output\look_inside"
BODIES = {"eyes": (range(200, 216), 40), "noeyes": (range(700, 716), 60)}
LOOKS = [0, 1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60]
N_BOOT = 10_000
N_PERM = 100_000


# ---------------------------------------------------------------- statistics
def boot(x):
    """Mean and 95% percentile bootstrap interval over seeds; a fresh default_rng(0) for every interval."""
    x = np.asarray(x, dtype=float)
    idx = np.random.default_rng(0).integers(0, len(x), size=(N_BOOT, len(x)))
    lo, hi = np.percentile(x[idx].mean(axis=1), [2.5, 97.5])
    return float(x.mean()), float(lo), float(hi)


def show(name, x):
    m, lo, hi = boot(x)
    x = np.asarray(x)
    word = "above 0" if lo > 0 else ("below 0" if hi < 0 else "includes 0")
    print(f"  {name:<46s} {m:+8.4f}  [{lo:+8.4f}, {hi:+8.4f}]  {word:<10s}  {int((x > 0).sum()):2d}/{len(x)} Bobs > 0")
    return lo, hi


def ranks(x):
    x = np.asarray(x, dtype=float)
    return np.array([(x < v).sum() + ((x == v).sum() + 1) / 2 for v in x])


def spearman(x, y):
    """Spearman rho (average ranks for ties) and a two-sided permutation p value."""
    rx, ry = ranks(x) - (len(x) + 1) / 2, ranks(y) - (len(y) + 1) / 2
    den = math.sqrt((rx**2).sum() * (ry**2).sum())
    if den == 0:
        return float("nan"), float("nan")
    rho = float((rx * ry).sum() / den)
    rng = np.random.default_rng(0)
    perm = rng.permuted(np.tile(ry, (N_PERM, 1)), axis=1) @ rx / den
    p = (int((np.abs(perm) >= abs(rho) - 1e-12).sum()) + 1) / (N_PERM + 1)
    return rho, p


# ---------------------------------------------------------------- part 1
def load():
    data = {}
    for body, (seeds, _) in BODIES.items():
        for s in seeds:
            with open(os.path.join(RAW, f"{body}_{s}.json"), encoding="utf-8") as f:
                data[body, s] = json.load(f)
    return data


def numbers(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from numbers(v)
    elif isinstance(o, list):
        for v in o:
            yield from numbers(v)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        yield o


def data_checks(data):
    print("DATA CHECKS")
    print(f"  files read: {len(data)}")
    print(f"  match is True in: {sum(d['match'] is True for d in data.values())}")
    print(f"  body and seed inside the file agree with its name: "
          f"{sum(d['body'] == b and d['seed'] == s for (b, s), d in data.items())}")
    print(f"  non-finite numbers: {sum(not math.isfinite(v) for d in data.values() for v in numbers(d))}")
    for body, (seeds, lives) in BODIES.items():
        ds = [data[body, s] for s in seeds]
        want = [k for k in LOOKS if k <= lives]
        print(f"  {body}: lives == {lives} in {sum(d['lives'] == lives for d in ds)}/{len(ds)}; looks == {want} in "
              f"{sum([r['after'] for r in d['reads']] == want for d in ds)}/{len(ds)}")
        rs = [r for d in ds for r in d["reads"]]
        print(f"    drop has 7 numbers: {sum(len(r['drop']) == 7 for r in rs)}/{len(rs)}; drop at 7 cells is exactly 0: "
              f"{sum(r['drop'][0] == 0 for r in rs)}/{len(rs)}; walls <= lives lived: "
              f"{sum(r['walls'] <= r['after'] for r in rs)}/{len(rs)}; walls never falls: "
              f"{sum(all(a['walls'] <= b['walls'] for a, b in zip(d['reads'], d['reads'][1:])) for d in ds)}/{len(ds)}")
        print(f"    p_straight values seen: {sorted({r['p_straight'] for r in rs})}")
    print()


def part1(data):
    data_checks(data)
    for body, (seeds, lives) in BODIES.items():
        reads = [data[body, s]["reads"] for s in seeds]
        col = lambda key: np.array([[r[key] for r in rr] for rr in reads], dtype=float)
        after = [r["after"] for r in reads[0]]
        act, dn, ps, walls = col("act_gap"), col("dn_straight"), col("p_straight"), col("walls")
        drop = np.array([[r["drop"] for r in rr] for rr in reads], dtype=float)  # seed x look x distance (7..1)
        d1 = drop[:, :, -1]

        print(f"=== {body.upper()} (n = {len(reads)}, last look after life {after[-1]}) ===")
        print("  mean over seeds, [95% bootstrap interval]")
        a_last = show("act gap, last look", act[:, -1])
        a_grow = show("act gap, growth since birth", act[:, -1] - act[:, 0])
        show("place drop at 1 cell, last look", d1[:, -1])
        p_grow = show("place drop at 1 cell, growth since birth", d1[:, -1] - d1[:, 0])
        ok_act = a_last[0] > 0 and a_grow[0] > 0
        ok_place = p_grow[0] > 0
        print(f"  VERDICT act:   the act {'HAS' if ok_act else 'does NOT have'} a learned meaning")
        print(f"  VERDICT place: the place {'HAS' if ok_place else 'does NOT have'} a learned meaning")

        print("  described, no verdict:")
        show("act gap at birth", act[:, 0])
        show("place drop at 1 cell at birth", d1[:, 0])
        show("dn_straight, last look (true +0.67)", dn[:, -1])
        print(f"  p_straight, last look: mean {ps[:, -1].mean():.3f}; Bobs with 0: {int((ps[:, -1] == 0).sum())}/{len(reads)}")

        print("  all looks, means over seeds:")
        print("  after  walls  act_gap (n>0)  dn_str  p_str    drop 7      6       5       4       3       2       1  (n>0 at 1)")
        for j, k in enumerate(after):
            print(f"  {k:5d}  {walls[:, j].mean():5.2f}  {act[:, j].mean():+7.3f} ({(act[:, j] > 0).sum():2d})  "
                  f"{dn[:, j].mean():+6.3f}  {ps[:, j].mean():5.3f}  "
                  + " ".join(f"{v:+7.4f}" for v in drop[:, j].mean(axis=0)) + f"  ({(d1[:, j] > 0).sum():2d})")

        print("  per Bob: wall crashes at the last look, act gap birth -> last, place drop at 1 cell birth -> last")
        for i, s in enumerate(seeds):
            print(f"    {s}: walls {int(walls[i, -1]):2d}  act {act[i, 0]:+7.3f} -> {act[i, -1]:+7.3f}   "
                  f"place {d1[i, 0]:+7.4f} -> {d1[i, -1]:+7.4f}")

        print("  NOT IN THE PLAN (exploratory):")
        for name, y in (("last act gap", act[:, -1]), ("last place drop at 1 cell", d1[:, -1])):
            rho, p = spearman(walls[:, -1], y)
            print(f"  Spearman, wall crashes so far vs {name}: rho = {rho:+.3f}, two-sided permutation p = {p:.4f} (n = {len(y)})")
        show("last act gap minus the one after life 5", act[:, -1] - act[:, after.index(5)])
        print()


# ---------------------------------------------------------------- part 2: my own probe
def sigm(a):
    return 1.0 / (1.0 + np.exp(-a))


class Reader:
    """Pure forward passes over an agent's weights: nothing of the agent's own methods is called, nothing is written."""

    def __init__(self, agent):
        b = agent._bundles[agent._attached_id]
        self.cfg, self.ad, self.head = agent.cfg, b.adapter.params, b.head.params
        self.gru, self.m, self.val = agent.encoder.gru.params, agent.model.params, agent.value.params
        self.emb = self.ad["act_emb"]

    def encode(self, senses, prev_a, dneeds, h):
        x = np.concatenate([senses, dneeds]) @ self.ad["inp.W"] + self.ad["inp.b"]
        x = np.concatenate([x, np.zeros(self.cfg.d_a) if prev_a is None else self.emb[prev_a]])
        g = self.gru
        r = sigm(x @ g["W_r"] + h @ g["U_r"] + g["b_r"])
        z = sigm(x @ g["W_z"] + h @ g["U_z"] + g["b_z"])
        n = np.tanh(x @ g["W_n"] + (r * h) @ g["U_n"] + g["b_n"])
        return (1 - z) * h + z * n

    def v(self, z):
        q = self.val
        return float((np.tanh(z @ q["0.W"] + q["0.b"]) @ q["1.W"] + q["1.b"])[0])

    def predict(self, z, e):
        m, hd, ze = self.m, self.head, np.concatenate([z, e])
        f = (z @ m["lin_z.W"] + m["lin_z.b"]) * (e @ m["lin_a.W"] + m["lin_a.b"])
        return (f @ m["lin_o.W"] + m["lin_o.b"] + ze @ m["lin_s.W"] + m["lin_s.b"],
                f @ hd["lin_on.W"] + hd["lin_on.b"] + ze @ hd["lin_sn.W"] + hd["lin_sn.b"])

    def score(self, z, needs, a):
        """The planner's one-step score without curiosity: 10 * (felt now - felt next) + 0.97 * V(next)."""
        z2, dn = self.predict(z, self.emb[a])
        after = np.clip(needs + dn, 0.0, 1.0)
        return self.cfg.reward_scale * float((needs**2).sum() - (after**2).sum()) + self.cfg.gamma * self.v(z2), float(dn[0])


def walk(world, col):
    """Real observations of a straight walk up a column, 7 cells to 1 cell from the wall, no apples, hunger from 0.30."""
    world.reset(0)
    world.heading, world.apples = 0, []
    world.snake = [(6, col), (7, col), (8, col)]
    world._hunger = 0.30
    out = [world._obs()]
    for _ in range(6):
        out.append(world.step(1))
    assert world.snake == [(0, col), (1, col), (2, col)] and not world._done and len(out) == 7
    crash = world.step(1)
    assert world.death_reason == "wall"
    return out, float(crash.needs[0] - out[-1].needs[0])


def probe(agent, make_world, hunger_moves=True):
    from portable.core.imagine import plan
    R = Reader(agent)
    drops, gaps, gaps_other, dns, straight, tread = [], [], [], [], [], []
    for col in (2, 4, 5, 7):
        obs, true_dn = walk(make_world(), col)
        needs = [o.needs.copy() if hunger_moves else np.array([0.30]) for o in obs]
        hw, ht = agent.h.copy(), agent.h.copy()
        dv = []
        for t in range(7):
            pa = None if t == 0 else 1
            dn_in = np.zeros(1) if t == 0 else needs[t] - needs[t - 1]
            hw = R.encode(obs[t].senses, pa, dn_in, hw)
            ht = R.encode(obs[0].senses, pa, dn_in, ht)       # treadmill: the wall stays 7 cells away
            dv.append(R.v(ht) - R.v(hw))
        s = [R.score(hw, needs[-1], a) for a in range(3)]
        drops.append(dv)
        gaps.append(max(s[0][0], s[2][0]) - s[1][0])
        gaps_other.append([s[0][0], s[2][0], s[1][0]])
        dns.append(s[1][1])
        far = [R.score(ht, needs[-1], a) for a in range(3)]   # extra: the same question on the treadmill
        tread.append([max(far[0][0], far[2][0]) - far[1][0], far[1][1]])
        a, _ = plan(hw, 3, R.emb, R, R, needs[-1], lambda a: 0.0, agent.cfg, np.random.default_rng(0))
        straight.append(a == 1)
    m = np.mean(gaps_other, axis=0)
    return {"drop": np.mean(drops, axis=0), "act_gap": float(np.mean(gaps)), "dn_straight": float(np.mean(dns)),
            "p_straight": float(np.mean(straight)), "gap_mean_first": float(max(m[0], m[1]) - m[2]), "true_dn": true_dn,
            "tread": np.mean(tread, axis=0)}


def fingerprint(agent):
    return hashlib.sha256(pickle.dumps(agent)).hexdigest()


def part2(data):
    sys.path.insert(0, REPO)
    import portable
    from portable.agent import Agent
    from portable.config import Config
    from portable.worlds.smell_snake import SmellSnakeWorld
    from portable.worlds.snake import SnakeWorld

    print("=== PART 2: my own probe on Bobs trained here ===")
    print(f"  brain code from {os.path.dirname(portable.__file__)}")
    print("  each line: mine | raw file | difference (mine - raw). Raw drops are stored to 5 decimals.")
    worst = {"act_gap": 0.0, "dn_straight": 0.0, "p_straight": 0.0, "drop": 0.0}
    walls_ok = same = n = 0
    for seed in (200, 201, 700, 701):
        body = "eyes" if seed < 700 else "noeyes"
        if body == "eyes":
            make = lambda: SnakeWorld(size=10, n_apples=2, life=600)
        else:
            make = lambda: SmellSnakeWorld(mode="smell", size=10, n_apples=2, life=600)
        t0 = time.time()
        agent, world = Agent(Config(), np.random.default_rng(seed)), make()
        agent.attach(world)
        raw = {r["after"]: r for r in data[body, seed]["reads"]}
        walls, log = 0, []
        for k in range(6):
            if k in (0, 3, 5):
                before = fingerprint(agent)
                mine = probe(agent, make)
                unchanged = fingerprint(agent) == before
                flat = probe(agent, make, hunger_moves=False)
                same += unchanged
                n += 1
                r = raw[k]
                walls_ok += walls == r["walls"]
                print(f"  {body} {seed}, after {k} lives: wall crashes {walls} | {r['walls']}; agent unchanged by the probe: {unchanged}")
                for key in ("act_gap", "dn_straight", "p_straight"):
                    d = mine[key] - r[key]
                    worst[key] = max(worst[key], abs(d))
                    print(f"    {key:<12s} {mine[key]:+.10f} | {r[key]:+.10f} | {d:+.2e}")
                d = mine["drop"] - np.array(r["drop"])
                worst["drop"] = max(worst["drop"], float(np.abs(d).max()))
                print("    drop 7..1    " + " ".join(f"{v:+.5f}" for v in mine["drop"]))
                print("         raw     " + " ".join(f"{v:+.5f}" for v in r["drop"]) + f" | largest difference {np.abs(d).max():.1e}")
                print(f"    other readings of the plan: better turn picked after averaging the columns: act_gap "
                      f"{mine['gap_mean_first']:+.6f}; hunger held at 0.30: act_gap {flat['act_gap']:+.6f}, "
                      f"dn_straight {flat['dn_straight']:+.6f}, drop at 1 cell {flat['drop'][-1]:+.5f}")
                print(f"    NOT IN THE PLAN, the act on the treadmill (wall still 7 cells ahead, so straight is safe): act_gap "
                      f"{mine['tread'][0]:+.3f}, dn_straight {mine['tread'][1]:+.3f} (true +0.005)")
            if k == 5:
                break
            obs, steps = world.reset(seed * 100 + k), 0
            while not obs.done:
                a = agent.act(obs)
                obs2 = world.step(a)
                agent.learn(obs, a, obs2)
                obs, steps = obs2, steps + 1
            walls += world.death_reason == "wall"
            log.append(f"{steps} steps/{world.apples_eaten} apples/{world.death_reason}")
        print(f"    lives: {'; '.join(log)}  (true need change of the probe's crash: {mine['true_dn']:+.3f}; {time.time() - t0:.0f} s)")
    print(f"  SUMMARY over {n} looks: largest absolute differences: "
          + ", ".join(f"{k} {v:.1e}" for k, v in worst.items())
          + f"; wall counts equal {walls_ok}/{n}; agent unchanged {same}/{n}")


if __name__ == "__main__":
    print(f"python {sys.version.split()[0]}, numpy {np.__version__}")
    DATA = load()
    part1(DATA)
    part2(DATA)
