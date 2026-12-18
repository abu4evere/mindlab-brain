"""V2-31 build checks:  python check_v231.py [STEPS] [PREV_BUILD_DIR]
1 zero check: NOWATCH (the companion present, ignored) = WARY with no companion, bit for bit (training STEPS steps, then
  12 test lives).
2 the earlier modes unchanged: HAZ-L, MEAN-L, SURE-L, WARY-L in MIX and WARY-L in the one-poison world, trained STEPS
  steps on this build = on the build before V2-31.
3 the companion's rules (world-only stepping with the hunger reflex and random moves, beside a no-companion copy):
  Bob's world identical to the copy at every step (no food used up, nothing changed for Bob); the companion within 1
  cell after each step; tastes at least 10 steps apart, on a cell in Bob's view, recorded under the colour of its kind;
  a cry exactly D steps after each poison taste and at no other step.
4 the watched memory replayed in Python each step (WATCH, SHAM, HARM): the watched tables (exposures, cries, steps),
  m_c (200 steps old, or the cry at the watched blamed gap), and the map's hurt on the food colours = max(own HAZ,
  watched HAZ, pi / (1 + n_c + m_c / 2)) (HARM: pi / (1 + n_c)); NOWATCH: own HAZ and pi / (1 + n_c) only.
5 SHAM = WATCH but the colours: same companion path, tastes and cries; recorded colours are food colours; some differ.
6 tests leave pi as it was; the new measures add up. Determinism: WATCH-L twice.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v231  # noqa: E402
sys.path.insert(0, str(HERE.parent / "V230"))
import check_v230 as cv  # noqa: E402
from v231 import v229, v228, v230d, W, np  # noqa: E402
import adultcore  # noqa: E402

R3, CAP = v228.R3, 200


def train(arm, seed, steps, off=False):
    v231.COMP["force_off"] = off
    v231.COMP["n"] = 0
    net, A = cv.adult(arm, seed, steps, True)
    A.set_wary("WARY", 0.0)
    total, life = 0, 0
    while total < steps:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth()), sick_on=True)
        A.run()
        A.wary_life_end()
        total = int(A.get()[0])
    A.get(net)
    v231.COMP["force_off"] = False
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS] + [[A.wary_state()["pi"]]]), A, net


def tests_of(arm, seed, net, pi, off):
    v231.COMP["force_off"] = off
    v231.COMP["n"] = 0
    v230d.WARY["pi"] = pi
    T = v229.new_adult(net, arm, seed, np.random.default_rng(0), 0, False)
    lives = v229.test_lives(T, list(v228.TEST_LANDS)[:12])
    v231.COMP["force_off"] = False
    return lives, T


def check_zero(steps):
    a, A, net = train("NOWATCH-L", 2, steps)
    b, B, _ = train("WARY-L", 2, steps, off=True)
    pi = A.wary_state()["pi"]
    la, _ = tests_of("NOWATCH-L", 2, net, pi, False)
    lb, _ = tests_of("WARY-L", 2, net, pi, True)
    keys = [k for k in lb[0] if k not in adultcore.V231_KEYS]
    diff = sum(any(x[k] != y[k] for k in keys) for x, y in zip(la, lb))
    cv.check("1 zero check: NOWATCH (companion present, ignored) = WARY without it, bit for bit",
             np.array_equal(a, b) and diff == 0 and la[0]["c_tastes"] > 0,
             f"{steps:,} training steps; 12 test lives, differing {diff}; tastes in life 1: {la[0]['c_tastes']:.0f}")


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
    cv.check("2 the earlier modes unchanged (MIX: HAZ, MEAN, SURE, WARY; one-poison: WARY)", not bad,
             f"{steps:,} steps each; differing {bad}")


def cheb(a, b):
    return max(abs(a % 15 - b % 15), abs(a // 15 - b // 15))


def lockstep(arm, seed, lands, fn, pi=0.25):
    """World-only stepping of `arm` (companion on) with a no-companion copy beside it, the same moves (the hunger
    reflex on random moves). fn(pw, A, step, info) after each step."""
    net = v228.home_brain(seed)
    A = v229.new_adult(net, arm, seed, np.random.default_rng(1), 0, False)
    A.set_wary("WARY", pi)
    v231.COMP["force_off"] = True
    B = v229.new_adult(net, arm, seed, np.random.default_rng(1), 0, False)
    B.set_wary("WARY", pi)
    v231.COMP["force_off"] = False
    v231.COMP.update(on=True, n=0)
    st = {"world_diff": 0, "steps": 0}
    g = np.random.default_rng([seed, 99])
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        v231.COMP["on"] = True
        A.start(pw, sick_on=True)
        v231.COMP["on"] = False
        B.start(W.World(W.make_land(ls), R3.regrowth()), sick_on=True)
        v231.COMP["on"] = True
        while True:
            a = int(g.integers(5))
            a1, a2 = A.reflex(a), B.reflex(a)
            A.step(a1)
            B.step(a2)
            ia, ib = A.get(), B.get()
            st["steps"] += 1
            st["world_diff"] += a1 != a2 or not np.array_equal(ia[2:10], ib[2:10])
            fn(pw, A, ia)
            if ia[6] or ia[2] >= 1500:
                break
    return st


def check_rules():
    v231.configure("WATCH-S", 3, False)
    D = v228.SICK["D"]                            # after configuring the arm (run 1 read the previous arm's delay)
    st = {"far": 0, "gap": 0, "out_view": 0, "colour": 0, "cry_bad": 0, "tastes": 0, "poison": 0, "cries": 0}
    life = {"n": -1}

    def fn(pw, A, info):
        t, pos = int(info[2]), int(info[5])
        cs = A.comp_state()
        if life.get("pw") is not pw:
            life.update(pw=pw, n=0, last=-10**6, wsick=0.0, exp=set())
        if info[6]:                               # Bob died this step: the life is over, the companion does not act
            return
        st["far"] += cheb(int(cs[0]), pos) > 1
        n = int(cs[2])
        if n > life["n"]:
            tb, col, _ = A.whist()[-1]
            st["tastes"] += 1
            st["gap"] += t - life["last"] < 10 or int(tb) != t
            life["last"] = t
            c = int(cs[0])
            st["out_view"] += cheb(c, pos) > 1
            cell = (c % 15, c // 15)
            kind = "p" if cell in pw.poison_cells else ("s" if cell in pw.safe_cells else "o")
            ws = A.wary_state()
            exp = {"p": pw.c_poison, "s": pw.c_safe, "o": ws["food_codes"][0]}[kind]
            st["colour"] += int(col) != exp
            if kind == "p":
                st["poison"] += 1
                life["exp"].add(t + D)
            life["n"] = n
        cried = cs[4] > life["wsick"]
        st["cries"] += cried
        st["cry_bad"] += cried != (t in life["exp"])
        life["wsick"] = cs[4]

    v231.configure("WATCH-S", 3, False)
    res = lockstep("WATCH-S", 3, range(960001, 960013), fn)
    ok = res["world_diff"] == 0 and st["far"] == 0 and st["gap"] == 0 and st["out_view"] == 0 and st["colour"] == 0 \
        and st["cry_bad"] == 0 and st["tastes"] > 100 and st["cries"] > 5
    cv.check("3 the companion's rules; Bob's world unchanged by it", ok, f"{res}; {st}")


def replay_check(arm, seed, lands, pi=0.25):
    """The watched memory replayed in Python each step."""
    D = v228.SICK["D"]
    st = {"tables": 0, "m": 0, "map": 0, "steps": 0, "counted": 0}
    life = {}
    kind = arm.split("-")[0]

    def fn(pw, A, info):
        t = int(info[2])
        cs = A.comp_state()
        if life.get("pw") is not pw:
            life.update(pw=pw, E=np.zeros((8, 201)), S=np.zeros((8, 201)), steps=0, sick=0.0, wsick=0.0, cnt={})
        if info[6]:                               # Bob died this step: the companion does not act
            return
        wh = A.whist()
        cried = cs[4] > life["wsick"]
        life["wsick"] = cs[4]
        s = 1.0 if cried else 0.0
        for tb, c, _ in wh:
            k = t - int(tb)
            if 1 <= k <= CAP:
                life["E"][int(c), k] += 1
                life["S"][int(c), k] += s
        life["steps"] += 1
        life["sick"] += s
        E, S, wmc = A.watch_counts()
        st["tables"] += not (np.array_equal(E, life["E"]) and np.array_equal(S, life["S"])
                             and cs[3] == life["steps"] and cs[4] == life["sick"])
        h0 = life["sick"] / life["steps"]

        def hz(c):
            e = life["E"][c, 1:]
            v = np.where(e > 0, (life["S"][c, 1:] + h0) / (e + 1) - h0, -np.inf)
            return (max(0.0, float(v.max())), int(np.argmax(v)) + 1 if v.max() > 0 else 0)
        for i, (tb, c, flag) in enumerate(wh):
            tb, c = int(tb), int(c)
            if life["cnt"].get(i):
                continue
            if t - tb >= CAP:
                life["cnt"][i] = 1
            elif cried and hz(c)[1] > 0 and t - tb == hz(c)[1]:
                life["cnt"][i] = 1
        m_exp = np.zeros(8)
        for i, v in life["cnt"].items():
            m_exp[int(wh[i][1])] += 1
        st["m"] += not np.array_equal(m_exp, wmc)
        st["counted"] = max(st["counted"], int(m_exp.sum()))
        ws = A.wary_state()
        foods = {pw.c_safe, pw.c_poison, ws["food_codes"][0]}
        for k in range(8):
            e = ws["hurt_haz"][k]
            if kind in ("WATCH", "SHAM", "HARM"):
                e = max(e, hz(k)[0])
            if k in foods:
                mm = wmc[k] if kind in ("WATCH", "SHAM") else 0.0
                e = max(e, ws["pi"] / (1.0 + ws["n"][k] + 0.5 * mm)) if mm else max(e, ws["pi"] / (1.0 + ws["n"][k]))
            st["map"] += abs(ws["hurt_map"][k] - e) > 1e-12
        st["steps"] += 1

    v231.configure(arm, seed, False)
    res = lockstep(arm, seed, lands, fn, pi)
    return res, st


def check_replay():
    out, ok = [], True
    for arm, seed in (("WATCH-S", 4), ("SHAM-L", 5), ("HARM-S", 6), ("NOWATCH-S", 7)):
        res, st = replay_check(arm, seed, range(950001, 950004))
        ok = ok and res["world_diff"] == 0 and st["tables"] == 0 and st["m"] == 0 and st["map"] == 0
        out.append(f"{arm}: {st}")
    cv.check("4 the watched memory replayed (tables, m_c, the map's hurt) in WATCH, SHAM, HARM, NOWATCH", ok, "; ".join(out))


def check_sham():
    rec = {}
    for arm in ("WATCH-L", "SHAM-L"):
        trace = []

        def fn(pw, A, info, trace=trace):
            cs = A.comp_state()
            trace.append((int(info[2]), int(cs[0]), int(cs[2]), float(cs[4])))
        v231.configure(arm, 8, False)
        lockstep(arm, 8, range(940001, 940005), fn)
        rec[arm] = trace
    same = rec["WATCH-L"] == rec["SHAM-L"]
    # the recorded colours on one land
    cols = {}
    for arm in ("WATCH-L", "SHAM-L"):
        v231.configure(arm, 8, False)
        holder = {}

        def fn(pw, A, info, holder=holder):
            holder["wh"], holder["pw"], holder["food"] = A.whist(), pw, A.wary_state()["food_codes"][0]
        lockstep(arm, 8, [940001], fn)
        cols[arm] = holder
    w, s = cols["WATCH-L"]["wh"], cols["SHAM-L"]["wh"]
    pw = cols["SHAM-L"]["pw"]
    foods = {pw.c_safe, pw.c_poison, cols["SHAM-L"]["food"]}
    in_foods = all(int(c) in foods for c in s[:, 1])
    differ = int(np.sum(w[:, 1] != s[:, 1])) if len(w) == len(s) else -1
    cv.check("5 SHAM = WATCH but the recorded colours (same path, tastes, cries; colours among the food colours)",
             same and in_foods and differ > 0 and np.array_equal(w[:, 0], s[:, 0]),
             f"{len(rec['WATCH-L'])} steps traced; tastes on land 1: {len(w)}, colours differing {differ}")


def check_tests_det(steps):
    a, A, net = train("WATCH-S", 5, steps)
    pi = A.wary_state()["pi"]
    lives, T = tests_of("WATCH-S", 5, net, pi, False)
    bad = sum(r["took_sm"] > r["opp_sm"] or r["opp_sm"] > r["opp_s"] or r["took_pw"] > r["opp_pw"]
              or r["opp_pw"] > r["opp_p"] or r["c_cries_before"] > r["c_cries"] or r["c_cries"] > r["c_taste_p"]
              or r["c_tastes"] != r["c_taste_p"] + r["c_taste_s"] + r["c_taste_o"] + r["c_taste_b"]
              or r["c_far_steps"] != 0 for r in lives)
    pi2 = T.wary_state()["pi"]
    b, _, _ = train("WATCH-S", 5, steps)
    cv.check("6 tests leave pi; the new measures add up; determinism (WATCH-S twice)",
             pi2 == pi and bad == 0 and np.array_equal(a, b),
             f"pi {pi:.3f} -> {pi2:.3f}; {len(lives)} lives, inconsistent {bad}; {steps:,} steps twice")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    check_zero(steps)
    check_unchanged(steps, scratch)
    check_rules()
    check_replay()
    check_sham()
    check_tests_det(steps)
    print(f"{sum(cv.RES)}/{len(cv.RES)} checks pass on {v228.host()}")
    (HERE / f"checks_v231_{v228.host()}.log").write_text("\n".join(cv.LOG + [f"{sum(cv.RES)}/{len(cv.RES)} pass"]) + "\n")
