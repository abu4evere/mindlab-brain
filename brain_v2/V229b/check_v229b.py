"""V2-29b build checks:  python check_v229b.py [STEPS]
1 zero check: with H = 0, HAZF trains bit-identically to HAZ (no sickness: every hurt 0, every liability 0).
2 step by step, HAZ-L, HAZF-S, HAZF-L: the Python reference (v229b.HazWorld, the stage-1 rule) against the C++ world,
  with forced new-food bites: the whole 6-channel map (the hurt channel is HAZ's), body, felt energy, ledger, table and
  every measure (including the separation at bites), each step.
3 test lives (normal, both-safe, home), Python vs C++, every field: HAZ-S, HAZF-L.
4 whole training, Python vs C++ (STEPS steps, default 10,000): HAZ-L, HAZF-S.
5 determinism: HAZF-L twice.
(V2-29's 12 checks and V2-28b's 9 are re-run separately on this build: check_v229.py, fast/check_adult.py.)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v229b  # noqa: E402,F401  (patches v229.configure with the HAZ arms)
sys.path.insert(0, str(HERE.parent / "V229"))
import check_v229 as cv  # noqa: E402
import v229  # noqa: E402
from v229 import v228, np, W, R3, w3m, home_brain, host, adultcore  # noqa: E402


def zero_check(steps):
    a, la, ba = cv.c_train("HAZ-L", 3, steps, H=0)
    b, lb, bb = cv.c_train("HAZF-L", 3, steps, H=0)
    cv.check("1 zero check: H = 0 makes HAZF = HAZ", np.array_equal(a, b) and la == lb and ba == bb,
             f"{steps:,} steps, {la} lives, {ba} poison bites")


def lockstep_map(arm, lands):
    net = home_brain(1)
    v229.configure(arm, 1, bumps=False)
    rng, wr = np.random.default_rng([1, 99]), np.random.default_rng([1, 98])
    A = adultcore.Adult(net, v228.RULE["kind"], v228.SICK["D"], v228.SICK["H"], np.random.default_rng(0),
                        np.random.default_rng([v228.SEED0, 1, 11]), 0, False)
    A.set_v229(v229.FELT["mode"], v229.FELT["gamma"])
    steps = bad = 0
    worst_map, bites, sick, top = 0.0, 0, 0, 0.0
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        A.start(pw, sick_on=True)
        rfx = w3m.Reflex()
        while not pw.done():
            m = pw.obs_map()
            worst_map = max(worst_map, float(np.abs(m - A.obs()).max()))
            a_net = net.act(m, v229.levels(pw), pw.pos, rng)[0]
            x, y = pw.pos
            to_n = [d for d, (dx, dy) in enumerate(W.MOVES[:4])
                    if (x + dx, y + dy) in (pw.poison_cells | pw.safe_cells) and pw.food_full((x + dx, y + dy))]
            if to_n and pw.E < W.EMAX and wr.random() < 0.8:
                a_net = to_n[0]
            a = rfx.act(pw, a_net)
            bad += a != A.reflex(a_net)
            pw.step(a)
            A.step(a)
            info = A.get()
            py = (pw.t, pw.E, pw.F, pw.pos[1] * 15 + pw.pos[0], float(pw.dead), pw.bites_p, pw.bites_s, pw.sick_n)
            bad += any(float(u) != float(v) for u, v in zip(py, info[[2, 3, 4, 5, 6, 7, 8, 9]]))
            bad += pw.felt_E() != A.felt_E()
            st = A.v229_stats()
            bad += any(float(st[k]) != float(v) for k, v in zip(adultcore.V229_KEYS, pw.vst))
            pos, neg = A.table()
            bad += not (np.array_equal(pos, pw.mod.pos) and np.array_equal(neg, pw.mod.neg))
            top = max(top, pw.hurt_of(pw.c_poison))
            steps += 1
        bites += pw.bites_p
        sick += pw.sick_n
    worst_map = max(worst_map, float(np.abs(pw.obs_map() - A.obs()).max()))
    cv.check(f"2 {arm}: map (with HAZ's hurt), body, felt energy, table and measures step by step",
             bad == 0 and worst_map <= 1e-12 and bites > 0 and sick > 0 and top > 0.3,
             f"{steps} steps, {len(lands)} lives, {bites} poison bites, {sick} sicknesses, poison's hurt up to {top:.2f}; "
             f"mismatches {bad}, map max diff {worst_map:.1e}")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000
    zero_check(steps)
    for arm in ("HAZ-L", "HAZF-S", "HAZF-L"):
        lockstep_map(arm, range(910001, 910004))
    for arm in ("HAZ-S", "HAZF-L"):
        cv.tests_same(arm, range(910011, 910013))
    for arm in ("HAZ-L", "HAZF-S"):
        cv.training_same(arm, steps)
    a, la, ba = cv.c_train("HAZF-L", 4, steps)
    b, lb, bb = cv.c_train("HAZF-L", 4, steps)
    cv.check("5 determinism: HAZF-L twice", np.array_equal(a, b) and la == lb and ba == bb,
             f"{steps:,} steps, {la} lives, {ba} poison bites")
    cv.LOG.append(f"All: {'PASS' if all(cv.RES) else 'FAIL'} ({sum(cv.RES)}/{len(cv.RES)}) on {host()}")
    print(cv.LOG[-1])
    (HERE / f"check_v229b_{host()}.log").write_text("\n".join(cv.LOG) + "\n")
