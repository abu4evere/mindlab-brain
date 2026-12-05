"""Post-hoc check (after the findings, decides nothing frozen): at each BROKEN case's break cell, was there another
shortest-path direction (so no move away was needed), or did every shortest route need the broken direction (so a
move away was required)? Replays each disturbed walk to step 3 with the same generator; planner column.
  python posthoc_alt_routes.py AGENT -> output/posthoc_alt_{AGENT}.json"""
import json, sys
import numpy as np
import lv1
W, v27 = lv1.W, lv1.v27


def classify(agent, seed):
    lv1.setup(agent, seed)
    res = json.loads((lv1.OUT / f"LV1_{agent}_{seed}.json").read_text())["tests"]["BROKEN"]["planner"]
    by_land = {c["land"]: c for c in res["cases"]}
    out = []
    for ls, cs in by_land.items():
        c = v27.block_case(ls)
        w = v27.known(ls, food_patch=c[0])
        w.pos = c[1]
        goals = W.block_cells(w.patches[c[0]])
        info = {}

        def hook(w, k, ctx):
            if k == 3:
                m = lv1.pick_direction(w, goals, True)
                d = v27.dmap(w.walls, goals)
                here = d[w.pos[1], w.pos[0]]
                alts = []
                for a in range(4):
                    if a == m:
                        continue
                    dx, dy = W.MOVES[a]
                    n = (w.pos[0] + dx, w.pos[1] + dy)
                    if 0 <= n[0] < W.N and 0 <= n[1] < W.N and not w.walls[n[1], n[0]] and d[n[1], n[0]] == here - 1:
                        alts.append(a)
                info.update(m=m, alt=len(alts) > 0)
                ctx["budget"] = 4
        v27.walk(w, goals, 3 * c[2], v27.HUNGRY, False, v27.case_rng(ls, 4, 1), hook=hook)
        if info.get("m") != cs["broken"]:
            continue                      # the replay must land on the same break
        out.append({"land": ls, "alt_shortest": info["alt"], "goal": cs["goal"], "signature": cs["signature"],
                    "attempts": cs["attempts"]})
    return out


if __name__ == "__main__":
    agent = sys.argv[1]
    allc = {s: classify(agent, s) for s in range(1, 17)}
    (lv1.OUT / f"posthoc_alt_{agent}.json").write_text(json.dumps(allc))
    flat = [c for v in allc.values() for c in v]
    for k in (True, False):
        g = [c for c in flat if c["alt_shortest"] == k]
        if g:
            print(agent, "alt shortest" if k else "must move away", len(g), "cases; success",
                  round(np.mean([c["goal"] for c in g]), 3), "; signature",
                  round(np.mean([bool(c["signature"]) for c in g]), 3), "; attempts", round(np.mean([c["attempts"] for c in g]), 2))
    print(agent, "matched cases", len(flat), "of", sum(len(json.loads((lv1.OUT / f'LV1_{agent}_{s}.json').read_text())['tests']['BROKEN']['planner']['cases']) for s in range(1, 17)))
