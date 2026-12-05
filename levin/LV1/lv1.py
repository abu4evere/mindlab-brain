"""LV1: testing predictions of Levin's framework in a fully known system (questions.md, LV1-frozen). Tests only.

Agents (W3r's world through V2-7's code, family RMW, surprise rule off): BEST (V2-8's kept copies), NAIVE (the same
MoveVIN with its starting weights: MoveVIN(seed) = the weights BEST's childhood began from), BEST-NOPLAN and NAIVE-NOPLAN
(the same weights, the planner's value-spreading rounds K = 1 instead of 30), RAND (random moves), SCRIPT (W3's
scripted forager). Each in two columns: planner alone (reflexes off) and body (reflexes on), as V2-7.
Tests: V2-7's R2, R5d, BLOCK and BARE (unchanged code), and BROKEN-MOVE (new): from step 3 of a walk to food (V2-7's
BLOCK cases), one move direction silently does nothing FROM THAT CELL (amendment A1: the world turns it into "stay"
there; a local broken spot, like Levin's broken cell); disturbed = the first direction
on a shortest path at that moment, sham = a direction on no shortest path; both only where the food stays reachable
without that direction; undisturbed = the same start and generator, nothing broken.
  python lv1.py run AGENT SEED   -> output/LV1_{AGENT}_{SEED}.json (resumable, test by test)
"""
from __future__ import annotations

import json
import platform
import sys
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
import v28  # noqa: E402  (W3r's chain, W3p, MoveVIN)
import v27  # noqa: E402  (V2-7's battery)
import brain_mv  # noqa: E402
import numpy as np  # noqa: E402

W, T = v27.W, v27.T
OUT = HERE / "output"
AGENTS = ("BEST", "NAIVE", "BEST-NOPLAN", "NAIVE-NOPLAN", "RAND", "SCRIPT")
TESTS = ("R2", "R5d", "BLOCK", "BROKEN", "BARE")
K_FULL = brain_mv.K


def machine():
    return {"platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__,
            "node": platform.node()}


def setup(agent, seed):
    """V2-7's RMW world for this seed, then the agent's brain."""
    base = "SCRIPT" if agent == "SCRIPT" else ("RAND" if agent == "RAND" else "RM")
    v27.setup("RMW", base, seed)
    v27.G["agent"] = agent if agent in ("RAND", "SCRIPT") else "RM"
    if agent.startswith("BEST"):
        v27.G["net"] = v28.load_moving("BEST", seed)
    elif agent.startswith("NAIVE"):
        v27.G["net"] = brain_mv.MoveVIN(seed)
    brain_mv.K = 1 if agent.endswith("NOPLAN") else K_FULL


def reachable(walls, start, goals, broken, cell=None):
    """Can the food be reached from start when move direction `broken` (0 N, 1 S, 2 E, 3 W) does nothing from `cell`
    (amendment A1: the break is local to the cell where it happened; cell None = start)?"""
    cell = start if cell is None else cell
    seen, q, gs = {start}, deque([start]), set(goals)
    while q:
        p = q.popleft()
        if p in gs:
            return True
        for m in range(4):
            if m == broken and p == cell:
                continue
            dx, dy = W.MOVES[m]
            n = (p[0] + dx, p[1] + dy)
            if 0 <= n[0] < W.N and 0 <= n[1] < W.N and not walls[n[1], n[0]] and n not in seen:
                seen.add(n)
                q.append(n)
    return False


def pick_direction(w, goals, on_route):
    """The first move direction on a shortest path (on_route) or on none (sham) from Bob's place, keeping the food
    reachable without it."""
    d = v27.dmap(w.walls, goals)
    p = w.pos
    here = d[p[1], p[0]]
    if not np.isfinite(here) or here == 0:
        return None
    for m in range(4):
        dx, dy = W.MOVES[m]
        n = (p[0] + dx, p[1] + dy)
        if not (0 <= n[0] < W.N and 0 <= n[1] < W.N) or w.walls[n[1], n[0]]:
            continue
        on = d[n[1], n[0]] == here - 1
        if on == on_route and reachable(w.walls, p, goals, m):
            return m
    return None


def t_broken(body):
    res = {"disturbed": [], "undisturbed": [], "sham": [], "cases": []}
    for ls in T.TEST_LANDS:
        c = v27.block_case(ls)
        if not c:
            continue
        i, start, path = c
        runs = {}
        for cond in ("undisturbed", "disturbed", "sham"):
            w = v27.known(ls, food_patch=i)
            w.pos = start
            goals = W.block_cells(w.patches[i])
            dist0 = v27.dmap(w.walls, goals)
            log = {"broken": None, "cell": None, "attempts": 0, "first_fail": None, "p_broken": None}
            step0 = w.step

            def step(a, log=log, w=w, step0=step0):
                if log["broken"] is not None and int(a) == log["broken"] and w.pos == log["cell"]:
                    log["attempts"] += 1
                    if log["first_fail"] is None:
                        log["first_fail"] = len(log.setdefault("trail", []))
                    a = 4
                log.setdefault("trail", []).append(w.pos)
                return step0(a)
            w.step = step

            def hook(w, k, ctx, cond=cond, goals=goals, log=log):
                if k != 3:
                    return
                if cond != "undisturbed":
                    m = pick_direction(w, goals, on_route=(cond == "disturbed"))
                    if m is None:
                        ctx["log"]["nodir"] = True
                        return
                    log["broken"], log["cell"] = m, w.pos
                    net = v27.G.get("net")
                    if v27.G["agent"] not in ("RAND", "SCRIPT") and net is not None:
                        _, pi, _ = net.act(w.obs_map(), v27.R3.levels(w, "D3"), w.pos, None, greedy=True)
                        log["p_broken"] = float(pi[m])
                ctx["log"]["pos3"] = w.pos
                ctx["budget"] = 3 + 3 * int(v27.dmap(w.walls, goals)[w.pos[1], w.pos[0]])
            out, p, ctx = v27.walk(w, goals, 3 * path, v27.HUNGRY, body, v27.case_rng(ls, 4, 1), hook=hook)
            runs[cond] = (out, p, ctx["log"], log, dist0)
        if runs["disturbed"][2].get("nodir") or runs["sham"][2].get("nodir") or "pos3" not in runs["undisturbed"][2]:
            continue
        for cond in runs:
            res[cond].append(runs[cond][0] == "goal")
        out, p, _, log, dist0 = runs["disturbed"]
        sig = None
        if log["first_fail"] is not None:
            k = log["first_fail"]
            dd = [float(dist0[q[1], q[0]]) for q in p[k:]]
            sig = bool(out == "goal" and len(dd) > 1 and max(dd) > dd[0])
        res["cases"].append({"land": ls, "broken": log["broken"], "attempts": log["attempts"],
                             "first_fail": log["first_fail"], "p_broken": log["p_broken"],
                             "steps": len(p) - 1, "goal": out == "goal", "signature": sig,
                             "sham_attempts": runs["sham"][3]["attempts"]})
    return res


def run_test(name, body):
    if name == "BROKEN":
        return t_broken(body)
    return v27.run_test(name, body)


def run(agent, seed):
    assert agent in AGENTS
    OUT.mkdir(exist_ok=True)
    path = OUT / f"LV1_{agent}_{seed}.json"
    res = json.loads(path.read_text()) if path.exists() else {"agent": agent, "seed": seed, "tests": {},
                                                              "machine": machine()}
    setup(agent, seed)
    try:
        for name in TESTS:
            if name in res["tests"]:
                continue
            t0 = time.time()
            cols = ("planner",) if agent == "SCRIPT" else ("body", "planner")
            res["tests"][name] = {}
            for col in cols:
                res["tests"][name][col] = run_test(name, col == "body")
                v27.configure_world()
            res["tests"][name]["seconds"] = round(time.time() - t0, 1)
            path.write_text(json.dumps(res, default=lambda o: o.item() if hasattr(o, "item") else list(o)))
            print(agent, seed, name, res["tests"][name]["seconds"], "s", flush=True)
    finally:
        brain_mv.K = K_FULL
    print("done", agent, seed, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], int(sys.argv[3]))
