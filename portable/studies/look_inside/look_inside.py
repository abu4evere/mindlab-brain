"""Rerun finished runs exactly and read, between lives, what a wall looks like to Bob (plan.md). Read-only.

  python portable/studies/look_inside/look_inside.py --body eyes --seeds 200 201
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from portable.agent import Agent, _ModelView  # noqa: E402
from portable.body import check_obs, felt  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.core.imagine import plan  # noqa: E402
from portable.worlds.smell_snake import SmellSnakeWorld  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

DATA = Path(r"D:\mindlab\portable\output")
OUT = DATA / "look_inside"
POINTS = (0, 1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60)
FAR = 7


def make(body):
    return SnakeWorld(size=10, n_apples=2, life=600) if body == "eyes" else SmellSnakeWorld(mode="smell", size=10,
                                                                                            n_apples=2, life=600)


def walk_obs(body, col):
    """The observations of a straight walk up a column, the wall ahead FAR, FAR-1, ..., 1 cells away."""
    w = make(body)
    w.reset(0)
    w.heading, w.apples, w._hunger = 0, [], 0.3
    r = FAR - 1                                     # heading 0 is up: the wall is r + 1 cells ahead of row r
    w.snake = [(r, col), (r + 1, col), (r + 2, col)]
    obs = [w._obs()]
    for _ in range(FAR - 1):
        obs.append(w.step(1))
        assert not obs[-1].done
    return obs


def probe(agent, body, walks):
    cfg, b = agent.cfg, agent._bundles[agent._attached_id]
    mv, emb, out = _ModelView(agent.model, b.head), b.adapter.act_emb, []
    for obs in walks:
        rec = {"walk": [], "tread": []}
        for name in rec:
            h, prev_a, prev_n = agent.h.copy(), None, None
            for t, o in enumerate(obs):
                s = o.senses if name == "walk" else obs[0].senses
                n = np.asarray(o.needs, float)
                h = agent.encoder.peek(b.adapter, s, prev_a, np.zeros(1) if prev_n is None else n - prev_n, h)
                prev_a, prev_n = 1, n
                rec[name].append(agent.value.v(h))
        # h of the last walk step is needed for the act: redo the walk once and stop next to the wall
        h, prev_a, prev_n = agent.h.copy(), None, None
        for o in obs:
            n = np.asarray(o.needs, float)
            h = agent.encoder.peek(b.adapter, o.senses, prev_a, np.zeros(1) if prev_n is None else n - prev_n, h)
            prev_a, prev_n = 1, n
        sc, dn = [], []
        for a in range(3):
            z1, d = mv.predict(h, emb[a])
            n1 = np.clip(n + d, 0, 1)
            sc.append(cfg.reward_scale * (felt(n) - felt(n1)) + cfg.gamma * agent.value.v(z1))
            dn.append(float(d[0]))
        ch, _ = plan(h, 3, emb, mv, agent.value, n, lambda a: 0.0, cfg, np.random.default_rng(0))
        out.append({"drop": [float(t - w) for w, t in zip(rec["walk"], rec["tread"])],
                    "act_gap": float(max(sc[0], sc[2]) - sc[1]), "dn_straight": dn[1], "straight": int(ch == 1)})
    k = lambda f: np.mean([f(x) for x in out], 0)
    return {"drop": [round(float(v), 5) for v in k(lambda x: x["drop"])], "act_gap": float(k(lambda x: x["act_gap"])),
            "dn_straight": float(k(lambda x: x["dn_straight"])), "p_straight": float(k(lambda x: x["straight"]))}


def saved(body, seed):
    if body == "eyes":
        L = json.loads((DATA / "candidate_b_val" / "snake" / f"candidate_seed_{seed}.json").read_text("utf-8"))["lives"]
        return [(x["steps"], x["apples"], x["reason"]) for x in L]
    L = json.loads((DATA / "smell_snake" / f"smell_{seed}.json").read_text("utf-8"))["lives"]
    return [(x["steps"], x["apples"], x["death"]) for x in L]


def run(body, seed, lives):
    path = OUT / f"{body}_{seed}.json"
    if path.exists():
        return
    t0, agent, w = time.time(), Agent(Config(), np.random.default_rng(seed)), make(body)
    agent.attach(w)
    walks = [walk_obs(body, c) for c in (2, 4, 5, 7)]
    old, got, reads, walls = saved(body, seed), [], [], 0
    for k in range(lives + 1):
        if k in POINTS:
            reads.append({"after": k, "walls": walls, **probe(agent, body, walks)})
        if k == lives:
            break
        obs, n = check_obs(w.reset(seed * 100 + k), w), 0
        while True:
            a = agent.act(obs)
            obs2 = check_obs(w.step(a), w)
            agent.learn(obs, a, obs2)
            obs, n = obs2, n + 1
            if obs2.done:
                break
        walls += w.death_reason == "wall"
        got.append((n, int(w.apples_eaten), w.death_reason))
    OUT.mkdir(parents=True, exist_ok=True)
    match = got == old[:len(got)]
    path.write_text(json.dumps({"body": body, "seed": seed, "match": match, "lives": len(got), "reads": reads}), "utf-8")
    print(body, seed, "match", match, round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--body", required=True, choices=("eyes", "noeyes"))
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--lives", type=int)
    a = ap.parse_args()
    for s in a.seeds:
        run(a.body, s, a.lives or (40 if a.body == "eyes" else 60))
