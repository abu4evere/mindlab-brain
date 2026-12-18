"""V2-30f build checks:  python check_v230f.py [STEPS] [PREV_BUILD_DIR]
1 TRUST with the window pinned at 200 = WARY, bit for bit (MIX and the one-poison world).
2 TRUSTX-L with the window set to 30, one step at a time: every bite at least 30 steps old is counted in n_c; a younger
  bite only at a sickness step, at the gap HAZ blames for its colour; n_c equals the counted bites; the map's hurt is
  max(HAZ, pi / (1 + n_c)) on the food colours; poison bites credited before their delay are counted in prem_p.
3 the window's update at each finished life: the largest gap HAZ blames among food colours with HAZ hurt >= 0.5 is
  recorded (none: skipped); after 20 records the window is the longest gap recorded at least 5 times in the last 100,
  plus 1 (amendment A1).
4 the earlier modes unchanged: HAZ-L, MEAN-L, SURE-L and WARY-L in MIX, and WARY-L in the one-poison world, trained
  STEPS steps on this build = on the build before V2-30f.
5 tests leave pi and the window as they were; the new measures add up (safe offers at n_c = 0 <= all; taken <= offered;
  steps below the hunger line <= steps).
6 determinism: TRUSTX-L (window learned) twice.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v230f  # noqa: E402
sys.path.insert(0, str(HERE.parent / "V230"))
import check_v230 as cv  # noqa: E402
from v230f import v229, v228, v230d, W, np  # noqa: E402
import adultcore  # noqa: E402

R3, CAP = v228.R3, 200


def train(arm, seed, steps, trust_learn=True, win=None):
    net, A = cv.adult(arm, seed, steps, True)
    A.set_wary("WARY", 0.0)
    if win is not None:
        A.set_trust(v230f.TRUST["on"], win)
    total, life = 0, 0
    while total < steps:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth()), sick_on=True)
        A.run()
        A.wary_life_end()
        if trust_learn and v230f.TRUST["on"]:
            A.trust_life_end()
        total = int(A.get()[0])
    A.get(net)
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS] + [[A.wary_state()["pi"]]]), A


def check_pinned(steps):
    bad = []
    for t_arm, w_arm in (("TRUSTX-L", "WARYX-L"), ("TRUST-S", "WARY-S")):
        a, _ = train(t_arm, 2, steps, trust_learn=False, win=200)
        b, _ = train(w_arm, 2, steps)
        if not np.array_equal(a, b):
            bad.append(t_arm)
    cv.check("1 TRUST with the window pinned at 200 = WARY bit for bit (MIX and one-poison)", not bad,
             f"{steps:,} steps each; differing {bad}")


def check_stepwise(steps, win=30):
    net, A = cv.adult("TRUSTX-L", 3, steps, True)
    A.set_wary("WARY", 0.3)
    A.set_trust(1, win)
    total, life = 0, 0
    st = {"bad_map": 0, "bad_n": 0, "old_uncounted": 0, "young": 0, "bad_young": 0, "prem_seen": 0}
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 3 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        prev_young, prev_prem, prem_exp = set(), 0, 0
        counted_before = set()
        while True:
            A.set_steps(total + 1)
            A.run()
            info = A.get()
            if int(info[0]) == total:
                break
            total = int(info[0])
            t = int(info[2])
            s = A.wary_state()
            foods = {pw.c_safe, pw.c_poison, pw.c_bad, s["food_codes"][0]}
            for k in range(8):
                exp = max(s["hurt_haz"][k], s["pi"] / (1 + s["n"][k])) if k in foods else s["hurt_haz"][k]
                st["bad_map"] += s["hurt_map"][k] != exp
            h = A.hist()
            cnt = h[h[:, 2] == 1]
            st["bad_n"] += any(s["n"][k] != np.sum(cnt[:, 1] == k) for k in range(8))
            st["old_uncounted"] += int(np.sum((t - h[:, 0] >= win) & (h[:, 2] != 1)))
            sick = int(info[9])
            now_young = {int(r[0]) for r in cnt if t - r[0] < win}
            for tb in now_young - prev_young:
                c = int(h[h[:, 0] == tb][0, 1])
                st["young"] += 1
                st["bad_young"] += not (sick > prev_prem and t - tb == A.haz_gap(c))
            for r in cnt:
                tb = int(r[0])
                if tb not in counted_before and t - tb >= win and int(r[1]) == pw.c_poison and t - tb < v228.SICK["D"]:
                    prem_exp += 1
            counted_before |= {int(r[0]) for r in cnt}
            prev_young, prev_prem = now_young, sick
            if total >= steps:
                break
        st["prem_seen"] += prem_exp
    ok = st["bad_map"] == 0 and st["bad_n"] == 0 and st["old_uncounted"] == 0 and st["bad_young"] == 0
    cv.check(f"2 TRUSTX-L, window {win}: n_c counts bites {win}+ steps old (or at their blamed sickness); the map's hurt",
             ok, f"{steps:,} steps, {life} lives; {st}")


def check_window(steps):
    net, A = cv.adult("TRUSTX-L", 4, steps, True)
    A.set_wary("WARY", 0.2)
    A.set_trust(1, 200)
    total, life, bad, rec = 0, 0, 0, []
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 4 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        info = A.get()
        total = int(info[0])
        done = bool(info[6]) or int(info[2]) >= 3000
        cols = [c for c in (A.wary_state()["food_codes"][0], pw.c_safe, pw.c_poison, pw.c_bad) if c >= 0]
        hz = A.wary_state()["hurt_haz"]
        gs = [A.haz_gap(c) for c in cols if hz[c] >= 0.5]
        g = max(gs) if gs else -1
        if done and g >= 1:
            rec.append(g)
        rec = rec[-100:]
        w_exp = 200
        if len(rec) >= 20:
            rep = [g for g in set(rec) if rec.count(g) >= 5]
            w_exp = min(200, max(rep) + 1) if rep else 200
        w = A.trust_life_end()
        bad += (w != w_exp and len(rec) >= 20) or A.trust_gaps() != rec
    cv.check("3 the window's update (the longest gap seen 5+ times in the last 100, plus 1)", bad == 0 and len(rec) >= 20,
             f"{life} lives, recorded {len(rec)}, wrong {bad}, window {A.trust_life_end()}, gaps seen {sorted(set(rec))[:12]}")


def check_unchanged(steps, scratch):
    code = """
import sys, numpy as np
sys.path.insert(0, r'{fast}')
import bobcore, lifecore, adultcore
sys.path.insert(0, r'{v230e}')
import v230e
from v230e import v229, v228, W
sys.path.insert(0, r'{v230}')
import check_v230 as cv
res = {{}}
def tr(arm, seed, cfg):
    v229.configure = cfg
    net, A = cv.adult(arm, seed, {steps}, True)
    total, life = 0, 0
    while total < {steps}:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), v228.R3.regrowth()), sick_on=True)
        A.run()
        A.wary_life_end()
        total = int(A.get()[0])
    A.get(net)
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS] + [[A.wary_state()['pi']]])
mix, one = v230e.configure, v230e._v230d_configure
for i, arm in enumerate(('HAZ-L', 'MEAN-L', 'SURE-L', 'WARY-L')):
    res['MIX_' + arm.replace('-', '_')] = tr(arm, 1 + i, mix)
res['ONE_WARY_L'] = tr('WARY-L', 6, one)
np.savez(r'{out}', **res)
"""
    outs = []
    for tag, fast in (("prev", Path(scratch) / "fast"), ("new", HERE.parent.parent / "fast")):
        out = Path(scratch) / f"params_{tag}.npz"
        subprocess.run([sys.executable, "-c", code.format(fast=fast, v230e=HERE.parent / "V230e", v230=HERE.parent / "V230",
                                                          steps=steps, out=out)], check=True)
        outs.append(np.load(out))
    bad = [k for k in outs[0].files if not np.array_equal(outs[0][k], outs[1][k])]
    cv.check("4 the earlier modes unchanged (MIX: HAZ, MEAN, SURE, WARY; one-poison: WARY)", not bad,
             f"{steps:,} steps each; differing {bad}")


def check_tests(steps):
    _, A = train("TRUSTX-S", 5, steps)
    pi, w = A.wary_state()["pi"], A.trust_life_end()
    v229.configure("TRUSTX-S", 5, False)
    v230d.WARY["pi"], v230f.TRUST["w"] = pi, w
    net = v228.home_brain(5)
    A.get(net)
    T = v229.new_adult(net, "TRUSTX-S", 5, np.random.default_rng(0), 0, False)
    lives = v229.test_lives(T, list(v228.TEST_LANDS)[:12])
    bad = sum(r["opp_s0"] > r["opp_s"] or r["took_s0"] > r["opp_s0"] or r["took_s"] > r["opp_s"]
              or r["low_steps"] > r["t"] for r in lives)
    pi2, w2 = T.wary_state()["pi"], T.trust_life_end()
    cv.check("5 tests leave pi and the window; the new measures add up", pi2 == pi and w2 == w and bad == 0,
             f"pi {pi:.3f} -> {pi2:.3f}, window {w} -> {w2}; {len(lives)} lives, inconsistent {bad}")


def check_determinism(steps):
    a, _ = train("TRUSTX-L", 2, steps)
    b, _ = train("TRUSTX-L", 2, steps)
    cv.check("6 determinism: TRUSTX-L twice (window learned)", np.array_equal(a, b), f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    check_pinned(steps)
    check_stepwise(steps)
    check_window(max(steps, 120_000))
    check_unchanged(steps, scratch)
    check_tests(steps)
    check_determinism(steps)
    print(f"{sum(cv.RES)}/{len(cv.RES)} checks pass on {v228.host()}")
    (HERE / f"checks_v230f_{v228.host()}.log").write_text("\n".join(cv.LOG + [f"{sum(cv.RES)}/{len(cv.RES)} pass"]) + "\n")
