"""V2-30e build checks:  python check_v230e.py [STEPS] [PREV_BUILD_DIR]
1 the MIX world: on 30 lands the bad food's 2 x 2 patch is present, apart from walls, shelter, start, ordinary, safe and
  poison food; its colour differs from the others; walls, patches, safe and poison cells and colours equal V2-30d's.
2 MEAN-L in MIX, one step at a time: every bite of the bad food is followed by a bad-food sickness exactly one step
  later (while alive), and no bad-food sickness comes otherwise; poison sicknesses are unchanged in kind.
3 the cross-blame record adds up: its counts equal the positive final weights of every blame step seen one step at a
  time, by the sickness's cause and the blamed colour.
4 the earlier modes unchanged in the plain world: HAZ-L, SURE-L, MEAN-L and WARY-L (pi learned) trained STEPS steps on
  this build = on the build before V2-30e.
5 tests in MIX: the new measures add up (deaths by poison, bad food and starvation = deaths; bites before and after the
  first harm = bites; taken <= offered; second bite after first), and HAZ finds gap 1 for the bad food.
6 determinism: WARY-L in MIX twice.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v230e  # noqa: E402  (MIX world, the bad food)
sys.path.insert(0, str(HERE.parent / "V230"))
import check_v230 as cv  # noqa: E402
from v230e import v229, v228, v230d, W, np, adultcore  # noqa: E402

R3 = v228.R3


def check_world():
    bad = 0
    for ls in range(910001, 910031):
        v229.configure("MEAN-L", 1, False)
        pw = W.World(W.make_land(ls), R3.regrowth())
        base = type(pw).__mro__[1](W.make_land(ls), R3.regrowth())          # the same class without the bad food
        land = pw.land
        others = ({land["shelter"], land["start"]} | {c for p in land["patches"] for c in W.block_cells(p)}
                  | set(pw.safe_cells) | set(pw.poison_cells))
        walls = {(x, y) for y in range(W.N) for x in range(W.N) if land["walls"][y][x]}
        bad += not (len(pw.bad_cells) == 4 and not (pw.bad_cells & others) and not (pw.bad_cells & walls)
                    and pw.c_bad not in (pw.c_safe, pw.c_poison) and pw.c_bad in v228.FREE_CODES
                    and pw.safe_cells == base.safe_cells and pw.poison_cells == base.poison_cells
                    and (pw.c_safe, pw.c_poison) == (base.c_safe, base.c_poison))
    cv.check("1 the MIX world: the bad food apart from everything else; the other foods as in V2-30d", bad == 0,
             f"30 lands, wrong {bad}")


def check_stepwise(steps):
    net, A = cv.adult("MEAN-L", 3, steps, True)
    total, life = 0, 0
    st = {"bad_bites": 0, "bad_sick": 0, "missing": 0, "stray": 0, "pos_w": np.zeros((3, 4))}
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 3 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        kinds = {pw.c_poison: 0, pw.c_safe: 1, pw.c_bad: 3}
        prev, due = A.v230e_stats()[0], set()
        last = None
        while True:
            A.set_steps(total + 1)
            A.run()
            info = A.get()
            if int(info[0]) == total:
                break
            total = int(info[0])
            t = int(info[2])
            s = A.v230e_stats()[0]
            if s["sick_b_n"] > prev["sick_b_n"]:
                st["bad_sick"] += 1
                st["stray"] += t not in due
                due.discard(t)
            for d in [d for d in due if d < t]:
                if not info[6]:
                    st["missing"] += 1
                due.discard(d)
            if s["bites_b"] > prev["bites_b"]:
                st["bad_bites"] += 1
                due.add(t + 1)
            rec, sv = A.blame_last()
            key = (rec.tobytes(), sv)
            if sv is not None and key != last and (s["sick_b_n"] > prev["sick_b_n"] or s["sick_p_n"] > prev["sick_p_n"]):
                cause = (1 if s["sick_p_n"] > prev["sick_p_n"] else 0) | (2 if s["sick_b_n"] > prev["sick_b_n"] else 0)
                col = {int(r[0]): int(r[1]) for r in A.hist()}
                for tb, raw, fin in rec:
                    if fin > 0:
                        c = col.get(int(tb), -1)
                        st["pos_w"][cause - 1, kinds.get(c, 2)] += 1
            last = key
            prev = s
            if total >= steps:
                break
    x = np.array(A.v230e_stats()[1]["blame_n"])
    ok2 = st["bad_bites"] > 5 and st["stray"] == 0 and st["missing"] == 0 and st["bad_sick"] > 0
    cv.check("2 MEAN-L in MIX: each bad-food bite is followed by its sickness exactly one step later", ok2,
             f"{steps:,} steps, {life} lives; bad bites {st['bad_bites']}, bad sicknesses {st['bad_sick']}, missing "
             f"{st['missing']}, stray {st['stray']}")
    cv.check("3 the cross-blame record equals the blame steps seen", np.array_equal(x, st["pos_w"]) and x.sum() > 0,
             f"engine {x.tolist()} vs seen {st['pos_w'].tolist()}")


def check_unchanged(steps, scratch):
    arms = ("HAZ-L", "SURE-L", "MEAN-L", "WARY-L")
    code = """
import sys, numpy as np
sys.path.insert(0, r'{fast}')
import bobcore, lifecore, adultcore
sys.path.insert(0, r'{v230d}')
import v230d
from v230d import v229, v228, W
sys.path.insert(0, r'{v230}')
import check_v230 as cv
res = {{}}
for i, arm in enumerate({arms!r}):
    net, A = cv.adult(arm, 1 + i, {steps}, True)
    total, life = 0, 0
    while total < {steps}:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * (1 + i) + life), v228.R3.regrowth()), sick_on=True)
        A.run()
        A.wary_life_end()
        total = int(A.get()[0])
    A.get(net)
    res[arm.replace('-', '_')] = np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS] + [[A.wary_state()['pi']]])
np.savez(r'{out}', **res)
"""
    outs = []
    for tag, fast in (("prev", Path(scratch) / "fast"), ("new", HERE.parent.parent / "fast")):
        out = Path(scratch) / f"params_{tag}.npz"
        subprocess.run([sys.executable, "-c", code.format(fast=fast, v230d=HERE.parent / "V230d", v230=HERE.parent / "V230",
                                                          arms=arms, steps=steps, out=out)], check=True)
        outs.append(np.load(out))
    bad = [a for a in arms if not np.array_equal(outs[0][a.replace("-", "_")], outs[1][a.replace("-", "_")])]
    cv.check("4 the earlier modes unchanged in the plain world (HAZ-L, SURE-L, MEAN-L, WARY-L)", not bad,
             f"{steps:,} steps each; differing {bad}")


def train(arm, seed, steps):
    net, A = cv.adult(arm, seed, steps, True)
    A.set_wary("WARY" if arm.startswith("WARY") else "NONE", 0.0)
    total, life = 0, 0
    while total < steps:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth()), sick_on=True)
        A.run()
        A.wary_life_end()
        total = int(A.get()[0])
    A.get(net)
    return net, A


def check_tests(steps):
    net, A = train("WARY-L", 5, steps)
    pi = A.wary_state()["pi"]
    v229.configure("WARY-L", 5, False)
    v230d.WARY["pi"] = pi
    T = v229.new_adult(net, "WARY-L", 5, np.random.default_rng(0), 0, False)
    lives = v229.test_lives(T, list(v228.TEST_LANDS)[:15])
    bad, gaps = 0, []
    for r in lives:
        bad += r["death_by_poison"] + r["death_by_bad"] + r["death_starve"] != r["dead"]
        bad += r["p_pre"] + r["p_post"] != r["bites_p"] or r["b_pre"] + r["b_post"] != r["bites_b"]
        bad += r["took_b"] > r["opp_b"] or r["took_o"] > r["opp_o"]
        bad += any(r[f"t2_{k}"] >= 0 and r[f"t2_{k}"] <= r[f"t1_{k}"] for k in "psob")
        bad += r["sick_b_n"] > r["bites_b"]
    for ls in list(v228.TEST_LANDS)[:15]:
        pw = W.World(W.make_land(ls), R3.regrowth())
        T.start(pw, sick_on=True)
        T.set_rng(np.random.default_rng(ls))
        T.test_life(False)
        if T.v230e_stats()[0]["sick_b_n"] >= 2:
            gaps.append(T.haz_gap(pw.c_bad))
    cv.check("5 tests in MIX: the new measures add up; HAZ finds gap 1 for the bad food",
             bad == 0 and gaps and all(g == 1 for g in gaps),
             f"{len(lives)} lives, inconsistent {bad}; bad-food gaps found {gaps}; deaths "
             f"{sum(r['dead'] for r in lives):.0f} (poison {sum(r['death_by_poison'] for r in lives):.0f}, bad "
             f"{sum(r['death_by_bad'] for r in lives):.0f}); pi {pi:.3f}")


def check_determinism(steps):
    a, b = (np.concatenate([n.p[k].reshape(-1) for k in adultcore.P_KEYS]) for n, _ in
            (train("WARY-L", 2, steps), train("WARY-L", 2, steps)))
    cv.check("6 determinism: WARY-L in MIX twice", np.array_equal(a, b), f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    check_world()
    check_stepwise(steps)
    check_unchanged(steps, scratch)
    check_tests(steps)
    check_determinism(steps)
    print(f"{sum(cv.RES)}/{len(cv.RES)} checks pass on {v228.host()}")
    (HERE / f"checks_v230e_{v228.host()}.log").write_text("\n".join(cv.LOG + [f"{sum(cv.RES)}/{len(cv.RES)} pass"]) + "\n")
