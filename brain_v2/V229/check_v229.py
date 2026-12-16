"""V2-29 build checks (questions.md, "Checks before data"):  python check_v229.py [STEPS]
1 zero check: with H = 0, FELT, BLIND and WRONG train bit-identically to MEM (C++, STEPS adult steps); FAR with
  discount 0.97 is MEM exactly.
2 the ledger step by step: the Python reference world (v229.FeltWorld) against the C++ world for FELT, BLIND and WRONG
  at D 14 and 42, with forced poison bites: body, felt energy, the number of open liabilities, the table and every
  V2-29 measure, each step; every liability positive and closed exactly D steps after its bite (Python side).
3 test lives (normal, both-safe, home): Python against C++, every field and measure, FELT and WRONG.
4 whole training: v229.adult_py (Python) against v229.adult_c (C++) for STEPS steps (default 10,000): FELT-S, BLIND-L,
  WRONG-S, FAR-L; the same lives and bites, the brain's numbers.
5 determinism: a FELT-L C++ adult phase twice, bit-identical.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v229  # noqa: E402
from v229 import v228, np, W, R3, w3m, home_brain, host, adultcore  # noqa: E402

RES, LOG = [], []


def check(name, ok, info=""):
    RES.append(bool(ok))
    LOG.append(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))
    print(LOG[-1], flush=True)


def c_train(arm, seed, steps, H=None, gamma=None):
    """A C++ adult phase in memory; returns the brain's numbers and the bites."""
    net = home_brain(seed)
    v229.configure(arm, seed, bumps=True)
    if H is not None:
        v228.SICK["H"] = float(H)
    if gamma is not None:
        v229.FELT["gamma"] = gamma
    A = adultcore.Adult(net, v228.RULE["kind"], v228.SICK["D"], v228.SICK["H"],
                        np.random.default_rng([v228.SEED0, seed, 7]), v228.SHUF_RNG["r"], steps, True)
    A.set_v229(v229.FELT["mode"], v229.FELT["gamma"])
    total, life, bp = 0, 0, 0
    while total < steps:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth()), sick_on=True)
        A.run()
        info = A.get()
        total, bp = int(info[0]), bp + int(info[7])
    A.get(net)
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS]), life, bp


def zero_check(steps):
    base, lb, bb = c_train("MEM-L", 3, steps, H=0)
    bad = []
    for arm in ("FELT-L", "BLIND-L", "WRONG-S"):
        p, l, b = c_train(arm, 3, steps, H=0)
        if not (np.array_equal(p, base) and l == lb and b == bb):
            bad.append(arm)
    far, lf, bf = c_train("FAR-L", 3, steps, gamma=0.97)
    mem, lm, bm = c_train("MEM-L", 3, steps)
    far_same = np.array_equal(far, mem) and lf == lm and bf == bm
    far99, _, _ = c_train("FAR-L", 3, steps)
    check("1 zero check: H = 0 makes FELT, BLIND, WRONG = MEM; FAR at 0.97 = MEM; FAR at 0.99 differs",
          not bad and far_same and not np.array_equal(far99, mem),
          f"{steps:,} steps, {lb} lives, {bb} poison bites; differing: {bad or 'none'}; FAR 0.97 "
          f"{'same' if far_same else 'DIFFERENT'}")


def lockstep(arm, lands):
    net = home_brain(1)
    v229.configure(arm, 1, bumps=False)
    D = v228.SICK["D"]
    rng, wr = np.random.default_rng([1, 99]), np.random.default_rng([1, 98])
    A = adultcore.Adult(net, v228.RULE["kind"], D, v228.SICK["H"], np.random.default_rng(0),
                        np.random.default_rng([v228.SEED0, 1, 11]), 0, False)
    A.set_v229(v229.FELT["mode"], v229.FELT["gamma"])
    steps = body_bad = felt_bad = led_bad = tab_bad = refl_bad = rule_bad = 0
    bites = sick = liab_max = 0
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        A.start(pw, sick_on=True)
        rfx, opened = w3m.Reflex(), {}
        while not pw.done():
            a_net = net.act(pw.obs_map(), v229.levels(pw), pw.pos, rng)[0]
            x, y = pw.pos
            to_n = [d for d, (dx, dy) in enumerate(W.MOVES[:4])
                    if (x + dx, y + dy) in (pw.poison_cells | pw.safe_cells) and pw.food_full((x + dx, y + dy))]
            if to_n and pw.E < W.EMAX and wr.random() < 0.8:
                a_net = to_n[0]
            a = rfx.act(pw, a_net)
            refl_bad += a != A.reflex(a_net)
            before = list(pw.ledger)
            pw.step(a)
            A.step(a)
            for e in pw.ledger:                                  # each liability: positive, closes at its bite + D
                if e not in before:
                    rule_bad += not (e[1] > 0 and e[0] == pw.t + D)
                    opened[e] = pw.t
            for e in before:
                if e not in pw.ledger and not pw.dead:
                    rule_bad += e[0] != pw.t
            liab_max = max(liab_max, len(pw.ledger))
            info = A.get()
            py = (pw.t, pw.E, pw.F, pw.pos[1] * 15 + pw.pos[0], float(pw.dead), pw.bites_p, pw.bites_s, pw.sick_n)
            body_bad += any(float(u) != float(v) for u, v in zip(py, info[[2, 3, 4, 5, 6, 7, 8, 9]]))
            felt_bad += pw.felt_E() != A.felt_E()
            led_bad += len(pw.ledger) != A.ledger_n()
            st = A.v229_stats()
            led_bad += any(float(st[k]) != float(v) for k, v in zip(adultcore.V229_KEYS, pw.vst))
            pos, neg = A.table()
            tab_bad += not (np.array_equal(pos, pw.mod.pos) and np.array_equal(neg, pw.mod.neg))
            steps += 1
        bites += pw.bites_p
        sick += pw.sick_n
    check(f"2 {arm}: the ledger, felt energy, body, table and measures step by step",
          not (body_bad or felt_bad or led_bad or tab_bad or refl_bad or rule_bad) and bites > 0 and sick > 0,
          f"{steps} steps, {len(lands)} lives, {bites} poison bites, {sick} sicknesses, up to {liab_max} open; body "
          f"{body_bad}, felt {felt_bad}, ledger/measures {led_bad}, table {tab_bad}, reflex {refl_bad}, rule {rule_bad}")


def tests_same(arm, lands):
    net = home_brain(2)
    worst, bad, n = 0.0, 0, 0
    for mode in ("normal", "safe", "home"):
        v229.configure(arm, 2, bumps=False)
        v228.SICK.update(on=mode != "safe", new=mode != "home")
        py = [v229.test_life_py(net, ls, safe_mode=mode == "safe") for ls in lands]
        v228.SICK.update(on=True, new=True)
        A = v229.new_adult(net, arm, 2, np.random.default_rng(0), 0, False)
        v228.SICK.update(on=mode != "safe", new=mode != "home")
        cc = v229.test_lives(A, lands, safe_mode=mode == "safe", sick_on=mode != "safe")
        v228.SICK.update(on=True, new=True)
        for p, c in zip(py, cc):
            for k, v in p.items():
                d = abs(float(v) - float(c[k]))
                worst, bad, n = max(worst, d), bad + (d > 0), n + 1
    check(f"3 {arm}: test lives (normal, both-safe, home), every field and measure", bad == 0,
          f"{len(lands)} lands x 3, {n} values, worst difference {worst:.1e}")


def training_same(arm, steps):
    tmp = Path(tempfile.mkdtemp(prefix="chk_v229_"))
    py, lp = v229.adult_py(arm, 3, steps, tmp / "py")
    cc = v229.adult_c(arm, 3, steps=steps, out=tmp / "c")
    lc = json.loads((tmp / "c" / f"trainlog_{arm}_3.json").read_text())
    worst = max(float(np.abs(py.p[k] - cc.p[k]).max()) for k in py.p)
    same = lp["lives"] == lc["lives"] and lp["bites_p"] == lc["log"][-1]["bites_p"] and \
        lp["bites_s"] == lc["log"][-1]["bites_s"]
    check(f"4 {arm}: {steps:,} adult steps, Python vs C++", same and worst < 1e-9,
          f"lives {lp['lives']} / {lc['lives']}, poison bites {lp['bites_p']} / {lc['log'][-1]['bites_p']}, safe bites "
          f"{lp['bites_s']} / {lc['log'][-1]['bites_s']}, brain max diff {worst:.1e}")


def determinism(steps):
    a, la, ba = c_train("FELT-L", 4, steps)
    b, lb, bb = c_train("FELT-L", 4, steps)
    check("5 determinism: FELT-L twice", np.array_equal(a, b) and la == lb and ba == bb,
          f"{steps:,} steps, {la} lives, {ba} poison bites")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000
    zero_check(steps)
    for arm in ("FELT-S", "FELT-L", "BLIND-S", "WRONG-L"):
        lockstep(arm, range(910001, 910004))
    for arm in ("FELT-S", "WRONG-L"):
        tests_same(arm, range(910011, 910013))
    for arm in ("FELT-S", "BLIND-L", "WRONG-S", "FAR-L"):
        training_same(arm, steps)
    determinism(steps)
    LOG.append(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)}) on {host()}")
    print(LOG[-1])
    (HERE / f"check_v229_{host()}.log").write_text("\n".join(LOG) + "\n")
