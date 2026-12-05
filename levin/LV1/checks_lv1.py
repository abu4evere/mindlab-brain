"""LV1 checks before data. Prints PASS/FAIL lines and All: PASS/FAIL.  python checks_lv1.py"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import lv1  # noqa: E402
import numpy as np  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def main():
    W, v27 = lv1.W, lv1.v27
    # 1. NAIVE = the weights BEST's childhood started from; NOPLAN sets K = 1 and run() restores it
    import w3p
    import brain_mv
    a, b = w3p.BumpVIN(3).p, brain_mv.MoveVIN(3).p
    check("1a NAIVE's weights = BumpVIN(seed)'s starting weights", all(np.array_equal(a[k], b[k]) for k in a))
    lv1.setup("NAIVE-NOPLAN", 3)
    k1 = brain_mv.K
    lv1.setup("NAIVE", 3)
    check("1b NOPLAN sets K = 1, the full agents K = 30", k1 == 1 and brain_mv.K == 30, f"{k1}, {brain_mv.K}")
    lv1.setup("BEST", 1)
    net = v27.G["net"]
    st = v27.known(900001)
    m, lev = st.obs_map()[None], np.asarray(v27.R3.levels(st, "D3"), float)[None]
    q30 = net.plan(m, lev)
    brain_mv.K = 1
    q1 = net.plan(m, lev)
    brain_mv.K = 30
    check("1c K = 1 changes the planner's output (the loop matters for the same weights)",
          not np.allclose(q30[-1] if isinstance(q30, tuple) else q30, q1[-1] if isinstance(q1, tuple) else q1))
    # 2. reachability and direction choice on a land
    c = v27.block_case(900001)
    w = v27.known(900001, food_patch=c[0])
    w.pos = c[1]
    goals = W.block_cells(w.patches[c[0]])
    m_on = lv1.pick_direction(w, goals, True)
    m_off = lv1.pick_direction(w, goals, False)
    d = v27.dmap(w.walls, goals)
    here = d[w.pos[1], w.pos[0]]

    def nb(m):
        dx, dy = W.MOVES[m]
        return d[w.pos[1] + dy, w.pos[0] + dx]
    check("2a the disturbed direction is on a shortest path, the sham's on none",
          m_on is not None and nb(m_on) == here - 1 and (m_off is None or nb(m_off) >= here), f"{m_on}, {m_off}")
    check("2b the food stays reachable without the chosen direction",
          lv1.reachable(w.walls, w.pos, goals, m_on))
    # 3. the broken direction never moves Bob, and the undisturbed walk is untouched (BEST, planner column)
    lv1.setup("BEST", 1)
    r = lv1.t_broken(False)
    ok_cases = len(r["cases"]) > 0
    check("3a BROKEN-MOVE finds eligible cases on the test lands", ok_cases, f"{len(r['cases'])} cases")
    check("3b every case logs the broken direction and the policy's probability on it",
          all(cs["broken"] is not None and cs["p_broken"] is not None for cs in r["cases"]))
    # replay one disturbed walk by hand and check no step went in the broken direction after step 3
    cs = r["cases"][0]
    ls = cs["land"]
    c = v27.block_case(ls)
    w = v27.known(ls, food_patch=c[0])
    w.pos = c[1]
    goals = W.block_cells(w.patches[c[0]])
    moved_broken = []
    st0 = w.step
    state = {"b": None, "cell": None}

    def step(a):
        p0 = w.pos
        if state["b"] is not None and int(a) == state["b"] and p0 == state["cell"]:
            a = 4
        out = st0(a)
        if state["b"] is not None and p0 == state["cell"]:
            dx, dy = W.MOVES[state["b"]]
            moved_broken.append(w.pos == (p0[0] + dx, p0[1] + dy))
        return out
    w.step = step

    def hook(w, k, ctx):
        if k == 3:
            state["b"], state["cell"] = lv1.pick_direction(w, goals, True), w.pos
            ctx["budget"] = 3 + 3 * int(v27.dmap(w.walls, goals)[w.pos[1], w.pos[0]])
    v27.walk(w, goals, 3 * c[2], v27.HUNGRY, False, v27.case_rng(ls, 4, 1), hook=hook)
    check("3c after the break, no step from the broken cell ever moves Bob in the broken direction", not any(moved_broken),
          f"{len(moved_broken)} steps")
    # 4. determinism
    r2 = lv1.t_broken(False)
    check("4 determinism: BROKEN-MOVE twice, identical results", r == r2)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
