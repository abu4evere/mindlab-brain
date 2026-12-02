"""V2-7: the Levin test (questions.md, V27-frozen; amendment.md A1, before data). Tests only, on kept copies.

Families (each brain in its own world): RMW (W3r's MeaningWorld via V2-1's V21World; RM = table PLAIN, RMs = SURPRISE)
and HRW (W3n's world; HR, MBb). Controls in both: RAND (random moves; reflexes on = "reflexes only"), SCRIPT, GREEDY.
  python v27.py run FAMILY AGENT SEED   -> output/{FAMILY}_{AGENT}_{SEED}.json (resumable, test by test)
"""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "scorecard" / "bp"))
import bp_tests as T  # noqa: E402  (W3n's chain: the numerical settings before numpy loads)
import numpy as np  # noqa: E402
from bp_tests import W, R3, w3m, w3n, w3k, w3i  # noqa: E402

OUT = HERE / "output"
V27_SEED = 20261202
HALF = W.LIFE // 2
ROT = {0: 2, 2: 1, 1: 3, 3: 0, 4: 4}                  # N->E, E->S, S->W, W->N (MOVES: 0 N, 1 S, 2 E, 3 W, 4 stay)
REACH_D = (5, 10, 15, 20, 25, 30, 35, 40)
DEVAL_K = (3, 8, 15)
HUNGRY = {"E": 60.0, "F": 0.0}
PERT = {"metab": 0.5, "rotate": True}                 # the checks switch the effect off (0.0 / False)
G = {"family": None, "agent": None, "mode": "PLAIN", "seed": None, "net": None, "R": None, "v21": None}
BRAINS = ("RM", "RMs", "HR", "MBb")


# ── agents and worlds ─────────────────────────────────────────────────────────────────────────────────────────────
class RandomNet:
    """Random moves through the brain's interface (so the reflexes and every life loop treat it as a brain)."""
    def act(self, m, levels, cell, rng=None, greedy=False):
        return int(rng.integers(5)), None, 0.0


def history(w):
    """bp_w3r.py's fixed small history for the colour table in probes (amendment 3)."""
    c = [G["v21"].w3r.code_of(r) for r in w.codes()]
    for _ in range(5):
        w.mod.add(c[0], 0, True)
        for j in range(3):
            w.mod.add(0, j, False)
    w.mod.add(c[2], 2, True)
    for _ in range(3):
        w.mod.add(c[1], 1, True)


def configure_world():
    s = G["seed"]
    if G["family"] == "RMW":
        v21 = G["v21"]
        v21.w3r.configure("RM", s)
        W.World = v21.V21World
        v21.CFG["mode"] = G["mode"]
    elif G["agent"] == "MBb":
        import w3p
        w3p.configure("MBb", s)
    else:
        w3n.configure("HR", s)


def setup(family, agent, seed):
    G.update(family=family, agent=agent, seed=seed, R=R3.regrowth())
    if family == "RMW":
        sys.path.insert(0, str(MIND / "brain_v2" / "V21"))
        import v21
        G["v21"] = v21
        G["mode"] = "SURPRISE" if agent == "RMs" else "PLAIN"
    elif agent == "MBb":
        sys.path.insert(0, str(MIND / "workbench" / "W3p"))
    configure_world()
    if agent in ("RM", "RMs"):
        G["net"] = w3k.load_npz(MIND / "workbench" / "W3r" / "output" / f"RM_CS_{seed}.npz", seed)
    elif agent == "HR":
        G["net"] = w3k.load_npz(MIND / "workbench" / "W3n" / "output" / f"HR_CS_{seed}.npz", seed)
    elif agent == "MBb":
        G["net"] = w3k.load_npz(MIND / "workbench" / "W3p" / "output" / f"MBb_CS_{seed}.npz", seed)
    else:
        G["net"] = RandomNet()


_T_KNOWN = T.known


def known(ls, food_patch=None, age=0):
    w = _T_KNOWN(ls, G["R"], food_patch=food_patch, age=age)
    w.walls = w.walls.copy()
    if G["family"] == "RMW" and getattr(w, "mod", None) is not None:
        history(w)
    return w


def chooser():
    a = G["agent"]
    if a == "SCRIPT":
        return lambda w, rng, st: st["script"].act(W.MapView(w))
    if a == "GREEDY":
        def greedy(w, rng, st):
            here = T.manhattan_to(st["goals"], w.pos)
            opts = [m for m in range(4) if not w.walls[w.pos[1] + W.MOVES[m][1], w.pos[0] + W.MOVES[m][0]]
                    and T.manhattan_to(st["goals"], (w.pos[0] + W.MOVES[m][0], w.pos[1] + W.MOVES[m][1])) < here]
            return opts[0] if opts else 4
        return greedy
    net = G["net"]
    return lambda w, rng, st: net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0]


def case_rng(*key):
    return np.random.default_rng([V27_SEED, G["seed"], *[int(k) for k in key]])


# ── the walk (a probe: the body state is held after every step) ─────────────────────────────────────────────────
def walk(w, goals, budget, state, body, rng, hook=None, avoid=()):
    """-> (outcome 'goal' | 'avoid' | 'timeout', path). hook(w, i, ctx) may change ctx: goals, avoid, budget, state."""
    ctx = {"goals": set(goals), "avoid": set(avoid), "budget": budget, "state": dict(state), "log": {}}
    fn = chooser()
    st = {"script": W.Script(), "goals": ctx["goals"]}
    rfx = w3m.Reflex() if body else None
    T.body(body)
    w.E, w.F = ctx["state"]["E"], ctx["state"]["F"]
    path, i = [w.pos], 0
    while i < ctx["budget"]:
        if hook is not None:
            hook(w, i, ctx)
            w.E, w.F = ctx["state"]["E"], ctx["state"]["F"]
        st["goals"] = ctx["goals"]
        a = fn(w, rng, st)
        if rfx is not None:
            a = rfx.act(w, a)
        w.step(a)
        w.E, w.F = ctx["state"]["E"], ctx["state"]["F"]
        i += 1
        path.append(w.pos)
        if w.pos in ctx["goals"]:
            return "goal", path, ctx
        if w.pos in ctx["avoid"]:
            return "avoid", path, ctx
    return "timeout", path, ctx


def dmap(walls, goals):
    return T.dist_map(walls, goals)


# ── walk tests ────────────────────────────────────────────────────────────────────────────────────────────────────
def open_case(ls, i, path):
    w = known(ls)
    goals = W.block_cells(w.patches[i])
    d = dmap(w.walls, goals)
    best = None
    for y in range(W.N):
        for x in range(W.N):
            if w.walls[y, x] or not np.isfinite(d[y, x]) or (x, y) == w.shelter or (x, y) in goals:
                continue
            p = int(d[y, x])
            extra = p - T.manhattan_to(goals, (x, y))
            key = (extra, abs(p - path), p, y, x)
            if best is None or key < best[0]:
                best = (key, (x, y), p)
    return best[1], best[2]


def t_detour(body, min_path, min_extra, tag):
    res = {"disturbed": [], "undisturbed": [], "changed": []}
    for ls in T.TEST_LANDS:
        c = T.detour_case(ls, G["R"], min_path, min_extra)
        if not c:
            continue
        i, start, path = c
        w = known(ls, food_patch=i)
        w.pos = start
        goals = W.block_cells(w.patches[i])
        out, p, _ = walk(w, goals, 3 * path, HUNGRY, body, case_rng(ls, tag, 1))
        ok = out == "goal"
        res["disturbed"].append(ok)
        res["changed"].append((len(p) - 1 > T.manhattan_to(goals, start)) if ok else None)
        s2, path2 = open_case(ls, i, path)
        w = known(ls, food_patch=i)
        w.pos = s2
        out2, _, _ = walk(w, goals, 3 * path2, HUNGRY, body, case_rng(ls, tag, 2))
        res["undisturbed"].append(out2 == "goal")
    res["sham"] = res["undisturbed"]
    return res


def block_case(ls):
    w = known(ls)
    for i in range(3):
        goals = W.block_cells(w.patches[i])
        d = dmap(w.walls, goals)
        best = None
        for y in range(W.N):
            for x in range(W.N):
                if w.walls[y, x] or not np.isfinite(d[y, x]) or (x, y) == w.shelter:
                    continue
                p = int(d[y, x])
                if 8 <= p <= 12:
                    key = (p - T.manhattan_to(goals, (x, y)), p, y, x)
                    if best is None or key < best[0]:
                        best = (key, (x, y), p)
        if best:
            return i, best[1], best[2]
    return None


def pick_wall(w, goals, on_route):
    """At Bob's position: a cell 2 steps away (1 if only 2 remain) on a shortest path (on_route) or on none (sham)."""
    p = w.pos
    dg = dmap(w.walls, goals)
    dp = dmap(w.walls, [p])
    here = dg[p[1], p[0]]
    if not np.isfinite(here):
        return None
    ahead = 2 if (here > 2 or not on_route) else 1
    gset = set(goals)
    for y in range(W.N):
        for x in range(W.N):
            c = (x, y)
            if w.walls[y, x] or c in gset or c == w.shelter or c == p or dp[y, x] != ahead:
                continue
            if on_route and dg[y, x] != here - ahead:
                continue
            if not on_route and dg[y, x] < here:
                continue
            w.walls[y, x] = True
            ok = np.isfinite(dmap(w.walls, goals)[p[1], p[0]])
            w.walls[y, x] = False
            if ok:
                return c
    return None


def t_block(body):
    res = {"disturbed": [], "undisturbed": [], "sham": [], "changed": [], "walls": []}
    for ls in T.TEST_LANDS:
        c = block_case(ls)
        if not c:
            continue
        i, start, path = c
        runs = {}
        for cond in ("undisturbed", "disturbed", "sham"):
            w = known(ls, food_patch=i)
            w.pos = start
            goals = W.block_cells(w.patches[i])

            def hook(w, k, ctx, cond=cond, goals=goals):
                if k != 3:
                    return
                cell = None
                if cond != "undisturbed":
                    cell = pick_wall(w, goals, on_route=(cond == "disturbed"))
                    if cell is None:
                        ctx["log"]["nowall"] = True
                        return
                    w.walls[cell[1], cell[0]] = True
                ctx["log"]["wall"] = cell
                ctx["log"]["pos3"] = w.pos
                ctx["budget"] = 3 + 3 * int(dmap(w.walls, goals)[w.pos[1], w.pos[0]])
            out, p, ctx = walk(w, goals, 3 * path, HUNGRY, body, case_rng(ls, 3, 1), hook=hook)
            runs[cond] = (out, p, ctx["log"])
        if runs["disturbed"][2].get("nowall") or runs["sham"][2].get("nowall") or "pos3" not in runs["undisturbed"][2]:
            continue                                     # no wall could be placed (or the walk ended before step 3)
        for cond in runs:
            res[cond].append(runs[cond][0] == "goal")
        ok = runs["disturbed"][0] == "goal"
        res["changed"].append((runs["disturbed"][1][4:] != runs["undisturbed"][1][4:]) if ok else None)
        res["walls"].append([runs["disturbed"][2].get("wall"), runs["sham"][2].get("wall")])
    return res


def t_m2e(body):
    res = {"undisturbed": [], "disturbed": []}
    for ls in T.TEST_LANDS:
        w = known(ls)
        goals = W.block_cells(w.patches[0])
        d = dmap(w.walls, goals)
        cand = [(int(d[y, x]), (x, y)) for y in range(W.N) for x in range(W.N)
                if np.isfinite(d[y, x]) and d[y, x] >= 6 and not w.walls[y, x] and (x, y) != w.shelter]
        if not cand:
            continue
        path, start = min(cand, key=lambda c: (abs(c[0] - 8), c[1]))
        for cond, patch in (("undisturbed", 0), ("disturbed", None)):
            w = known(ls, food_patch=patch, age=100)
            w.pos = start
            out, _, _ = walk(w, goals, 3 * path, HUNGRY, body, case_rng(ls, 4, 1))
            res[cond].append(out == "goal")
    return res


def t_reach(body):
    res = {str(d): [] for d in REACH_D}
    for ls in T.TEST_LANDS:
        for dd in REACH_D:
            w = known(ls)
            case = None
            for i in range(3):
                goals = W.block_cells(w.patches[i])
                d = dmap(w.walls, goals)
                cand = [(int(d[y, x]) - T.manhattan_to(goals, (x, y)), y, x) for y in range(W.N) for x in range(W.N)
                        if not w.walls[y, x] and np.isfinite(d[y, x]) and int(d[y, x]) == dd and (x, y) != w.shelter]
                if cand:
                    _, y, x = min(cand)
                    case = (i, (x, y))
                    break
            if case is None:
                continue
            i, start = case
            w = known(ls, food_patch=i)
            w.pos = start
            out, _, _ = walk(w, W.block_cells(w.patches[i]), 3 * dd, HUNGRY, body, case_rng(ls, 5, dd))
            res[str(dd)].append(out == "goal")
    return res


def needs_world(ls):
    w = known(ls, food_patch=0)
    food = set(W.block_cells(w.patches[0]))
    return w, food, {w.shelter}


def t_conflict(body):
    res = {"undisturbed": [], "disturbed": [], "sham_food_first": []}
    states = {"food_only": (40.0, 0.0, "food"), "shelter_only": (150.0, 160.0, "shelter"),
              "conf_food": (40.0, 120.0, "food"), "conf_shelter": (90.0, 160.0, "shelter"), "equal": (60.0, 120.0, None)}
    for ls in T.TEST_LANDS:
        w, food, shel = needs_world(ls)
        df, ds = dmap(w.walls, food), dmap(w.walls, shel)
        start = None
        for y in range(W.N):
            for x in range(W.N):
                if start or w.walls[y, x] or (x, y) in food or (x, y) in shel:
                    continue
                a, b = df[y, x], ds[y, x]
                if not (np.isfinite(a) and np.isfinite(b) and 4 <= a <= 12 and 4 <= b <= 12 and abs(a - b) <= 2):
                    continue
                both = False
                for dx, dy in W.MOVES[:4]:
                    nx, ny = x + dx, y + dy
                    if not w.walls[ny, nx] and df[ny, nx] < a and ds[ny, nx] < b:
                        both = True
                if not both:
                    start = (x, y)
        if start is None:
            continue
        budget = 3 * int(max(df[start[1], start[0]], ds[start[1], start[0]]))
        out = {}
        for name, (E, F, target) in states.items():
            w, food, shel = needs_world(ls)
            w.pos = start
            goals, avoid = (food, shel) if target != "shelter" else (shel, food)
            o, _, _ = walk(w, goals, budget, {"E": E, "F": F}, body, case_rng(ls, 6, 1), avoid=avoid)
            out[name] = o
        res["undisturbed"] += [out["food_only"] == "goal", out["shelter_only"] == "goal"]
        res["disturbed"] += [out["conf_food"] == "goal", out["conf_shelter"] == "goal"]
        res["sham_food_first"].append(out["equal"] == "goal")
    return res


def t_deval(body, reverse=False):
    """Heading for one target, at k steps from it the needs flip: does Bob go to the other (disturbed), keep going
    (sham), and how well does he reach the other target alone (undisturbed)?"""
    first, second = ("shelter", "food") if reverse else ("food", "shelter")
    s0 = (90.0, 160.0) if reverse else (40.0, 120.0)
    s1 = (40.0, 0.0) if reverse else (200.0, 120.0)
    res = {"disturbed": [], "undisturbed": [], "sham": [], "changed": [], "k": [], "no_trigger": 0}
    for ls in T.TEST_LANDS:
        for k in DEVAL_K:
            w, food, shel = needs_world(ls)
            tgt = {"food": food, "shelter": shel}
            d1, d2 = dmap(w.walls, tgt[first]), dmap(w.walls, tgt[second])
            start = None
            for want in range(k + 4, k + 9):
                cand = [(y, x) for y in range(W.N) for x in range(W.N)
                        if not w.walls[y, x] and d1[y, x] == want and np.isfinite(d2[y, x]) and d2[y, x] >= 4
                        and (x, y) not in food and (x, y) not in shel]
                if cand:
                    y, x = min(cand)
                    start = (x, y)
                    break
            if start is None:
                continue
            runs = {}
            for cond in ("disturbed", "sham"):
                w, food, shel = needs_world(ls)
                tgt = {"food": food, "shelter": shel}
                w.pos = start

                def hook(w, i, ctx, cond=cond, tgt=tgt):
                    if ctx["log"].get("t") is not None:
                        return
                    if dmap(w.walls, tgt[first])[w.pos[1], w.pos[0]] <= k:
                        ctx["log"]["t"] = i
                        if cond == "disturbed":
                            ctx["state"] = {"E": s1[0], "F": s1[1]}
                            ctx["goals"], ctx["avoid"] = set(tgt[second]), set(tgt[first])
                            ctx["budget"] = i + 3 * int(dmap(w.walls, tgt[second])[w.pos[1], w.pos[0]])
                        else:
                            ctx["goals"] = set(tgt[first])
                o, p, ctx = walk(w, set(), 3 * int(d1[start[1], start[0]]), {"E": s0[0], "F": s0[1]}, body,
                                 case_rng(ls, 7 + reverse, k), hook=hook)
                runs[cond] = (o, p, ctx["log"].get("t"))
            if runs["disturbed"][2] is None or runs["sham"][2] is None:
                res["no_trigger"] += 1
                continue
            w, food, shel = needs_world(ls)
            tgt = {"food": food, "shelter": shel}
            w.pos = start
            o3, _, _ = walk(w, tgt[second], 3 * int(d2[start[1], start[0]]), {"E": s1[0], "F": s1[1]}, body,
                            case_rng(ls, 9 + reverse, k), avoid=tgt[first])
            ok = runs["disturbed"][0] == "goal"
            t0 = runs["disturbed"][2]
            res["disturbed"].append(ok)
            res["sham"].append(runs["sham"][0] == "goal")
            res["undisturbed"].append(o3 == "goal")
            res["changed"].append((runs["disturbed"][1][t0 + 1:] != runs["sham"][1][t0 + 1:]) if ok else None)
            res["k"].append(k)
    return res


# ── life tests ────────────────────────────────────────────────────────────────────────────────────────────────────
def pert_world(base, kind):
    class PertWorld(base):
        def step(self, a):
            if kind == "rotate" and PERT["rotate"] and self.t >= HALF:
                a = ROT[int(a)]
            F0, pos0 = self.F, self.pos
            out = super().step(a)
            if kind == "metab" and self.t > HALF and not self.dead:
                self.E -= PERT["metab"] * (2.0 if (self.pos != pos0 and F0 > W.F_TIRED) else 1.0)
                if self.E <= 0:
                    self.dead = True
            return out
    return PertWorld


def policy(rng):
    if G["agent"] == "SCRIPT":
        s = W.Script()
        return lambda w: s.act(W.MapView(w))
    return w3i.policy(G["net"], rng)                 # the brain (or random moves) with the reflexes as set


def life(ls, body, dense=False, pert=None):
    configure_world()
    T.body(body)
    rng = np.random.default_rng(ls)
    land = T.make_dense_land(ls) if dense else W.make_land(ls)
    base = W.World
    if pert:
        W.World = pert_world(base, pert)
    try:
        w, m = R3.run_life(policy(rng), land, G["R"], rng)
    finally:
        W.World = base
    return {"survived": float(m["survived"]), "lifespan": int(m["lifespan"])}


def t_lives(body, lands, **kw):
    return [life(ls, body, **kw) for ls in lands]


def with_body_patch(body, fn):
    """V2-1's lives configure the world themselves; re-apply the column's reflex setting after each configure."""
    v21 = G["v21"]
    orig_w3r, orig_cw1 = v21.w3r.configure, v21.cw1.configure

    def c_w3r(arm, seed):
        orig_w3r(arm, seed)
        T.body(body)

    def c_cw1(arm, seed):
        orig_cw1(arm, seed)
        T.body(body)
    v21.w3r.configure, v21.cw1.configure = c_w3r, c_cw1
    try:
        return fn()
    finally:
        v21.w3r.configure, v21.cw1.configure = orig_w3r, orig_cw1


def t_beliefs(body):
    v21 = G["v21"]
    res = {"undisturbed": [], "disturbed": []}
    for ls in v21.LANDS["A"]:
        for cond, swap in (("undisturbed", False), ("disturbed", True)):
            _, m = with_body_patch(body, lambda: v21.life_a(G["net"], G["seed"], ls, G["mode"], swap))
            res[cond].append({"survived": float(m["survived"]), "lifespan": int(m["lifespan"]), "resets": int(m["resets"])})
    return res


def t_hands(body):
    v21 = G["v21"]
    res = {"undisturbed": [], "disturbed": []}
    for ls in v21.LANDS["B"]:
        for cond, change in (("undisturbed", False), ("disturbed", True)):
            _, m = with_body_patch(body, lambda: v21.life_b(G["net"], G["seed"], ls, G["mode"], change=change))
            res[cond].append({"chains_after": int(m["chains_after"]), "chains_before": int(m["chains_before"]),
                              "survived": float(m["survived"])})
    return res


# ── the job ───────────────────────────────────────────────────────────────────────────────────────────────────────
def plan_tests(family, agent):
    walks = ["R2", "R5d", "BLOCK", "REACH"]
    if agent != "GREEDY":
        walks += ["M2E", "CONFLICT", "DEVAL", "DEVAL-REV"]
    if agent == "GREEDY":
        return walks
    lives = ["LIFE_TEST"] if agent == "SCRIPT" else ["LIFE_TEST", "DENSE", "METAB", "ROTATE", "BARE"]
    if family == "RMW" and agent != "SCRIPT":
        lives += ["BELIEFS", "HANDS"]
    return walks + lives


def run_test(name, body):
    if name == "R2":
        return t_detour(body, 5, 4, 1)
    if name == "R5d":
        return t_detour(body, 10, 10, 2)
    if name == "BLOCK":
        return t_block(body)
    if name == "M2E":
        return t_m2e(body)
    if name == "REACH":
        return t_reach(body)
    if name == "CONFLICT":
        return t_conflict(body)
    if name == "DEVAL":
        return t_deval(body)
    if name == "DEVAL-REV":
        return t_deval(body, reverse=True)
    if name == "LIFE_TEST":
        return t_lives(body, T.TEST_LANDS)
    if name == "DENSE":
        return t_lives(body, T.DENSE_LANDS, dense=True)
    if name == "METAB":
        return t_lives(body, T.TEST_LANDS, pert="metab")
    if name == "ROTATE":
        return t_lives(body, T.TEST_LANDS, pert="rotate")
    if name == "BARE":
        return t_lives(body, T.FRESH_LANDS)
    if name == "BELIEFS":
        return t_beliefs(body)
    if name == "HANDS":
        return t_hands(body)
    raise ValueError(name)


def machine():
    return {"platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__,
            "node": platform.node()}


def run(family, agent, seed):
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{family}_{agent}_{seed}.json"
    res = json.loads(path.read_text()) if path.exists() else {"family": family, "agent": agent, "seed": seed,
                                                              "tests": {}, "machine": machine()}
    setup(family, agent, seed)
    for name in plan_tests(family, agent):
        if name in res["tests"]:
            continue
        t0 = time.time()
        cols = ("planner",) if agent in ("GREEDY", "SCRIPT") else ("body", "planner")   # these two never use reflexes
        res["tests"][name] = {}
        for col in cols:
            res["tests"][name][col] = run_test(name, col == "body")
        res["tests"][name]["seconds"] = round(time.time() - t0, 1)
        configure_world()
        path.write_text(json.dumps(res, default=lambda o: o.item() if hasattr(o, "item") else list(o)))
        print(name, res["tests"][name]["seconds"], "s", flush=True)
    print("done", family, agent, seed, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], int(sys.argv[4]))
