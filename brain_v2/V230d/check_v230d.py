"""V2-30d build checks:  python check_v230d.py [STEPS] [PREV_BUILD_DIR]
1 WARY-L and WARY-S, one step at a time (pi set to 0.3): each food colour's hurt on the map is max(HAZ's hurt,
  pi / (1 + n_c)) and every other colour's is HAZ's; n_c counts exactly the bites counted as seen; every bite 200 or
  more steps old is counted; a younger bite is counted only at a sickness step, at the gap HAZ blames for its colour.
2 FLAT-L, one step at a time: each food colour's hurt is max(HAZ's hurt, pi), whatever n_c.
3 pi's update at the end of a life: pi + 0.02 (share - pi), the share among food colours with n_c >= 3 of those whose
  HAZ hurt is >= 0.5; unchanged after an unfinished life, and for FLAT.
4 the earlier modes unchanged: HAZ-L, SURE-L and MEAN-L trained STEPS steps on this build = on the build before V2-30d.
5 tests leave pi as it was; the new measures add up (deaths by poison and before a meal among deaths; ordinary taken
  <= offered; early bites <= meals; repeats only after a first bite).
6 determinism: WARY-L (with pi learned at each life's end) twice.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v230d  # noqa: E402  (patches v229 with WARY, FLAT, FIXED)
sys.path.insert(0, str(HERE.parent / "V230"))
import check_v230 as cv  # noqa: E402  (adult(), train_params(), check())
from v230d import v229, v228  # noqa: E402
from v229 import W, R3, np, host, adultcore  # noqa: E402

CAP, LINE, RATE, NMIN = 200, 0.5, 0.02, 3


def stepwise(arm, steps, pi, fn):
    net, A = cv.adult(arm, 3, steps, True)
    A.set_wary(v230d.WARY["mode"], pi)
    total, life = 0, 0
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 3 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        sick0, prev = 0, {}
        while True:
            A.set_steps(total + 1)
            A.run()
            info = A.get()
            if int(info[0]) == total:
                break
            total = int(info[0])
            sick = int(info[9])
            prev = fn(A, int(info[2]), sick > sick0, prev)
            sick0 = sick
            if total >= steps:
                break
    return life


def check_wary(arm, steps):
    st = {"steps": 0, "bad_map": 0, "bad_other": 0, "bad_n": 0, "old_uncounted": 0, "young": 0, "bad_young": 0,
          "counted": 0, "pi_moved": 0}

    def fn(A, t, sick, prev):
        s = A.wary_state()
        foods = set(s["food_codes"])
        st["steps"] += 1
        for k in range(8):
            exp = max(s["hurt_haz"][k], s["pi"] / (1 + s["n"][k])) if k in foods else s["hurt_haz"][k]
            if k in foods:
                st["bad_map"] += s["hurt_map"][k] != exp
            else:
                st["bad_other"] += s["hurt_map"][k] != exp
        h = A.hist()
        cnt = h[h[:, 2] == 1]
        st["counted"] = max(st["counted"], len(cnt))
        st["bad_n"] += any(s["n"][k] != np.sum(cnt[:, 1] == k) for k in range(8))
        st["old_uncounted"] += int(np.sum((t - h[:, 0] >= CAP) & (h[:, 2] != 1)))
        st["pi_moved"] += s["pi"] != 0.3
        now = {int(r[0]) for r in cnt if t - r[0] < CAP}
        new = now - prev.get("young", set())
        for tb in new:
            c = int(h[h[:, 0] == tb][0, 1])
            st["young"] += 1
            st["bad_young"] += not (sick and t - tb == A.haz_gap(c))
        return {"young": now}

    life = stepwise(arm, steps, 0.3, fn)
    ok = (st["bad_map"] == 0 and st["bad_other"] == 0 and st["bad_n"] == 0 and st["old_uncounted"] == 0
          and st["bad_young"] == 0 and st["young"] > 0 and st["counted"] > 0 and st["pi_moved"] == 0)
    cv.check(f"1 {arm}: hurt = max(HAZ, pi / (1 + n_c)) on food colours only; n_c counts the seen bites", ok,
             f"{steps:,} steps, {life} lives; {st}")


def check_flat(steps):
    st = {"steps": 0, "bad": 0, "n_pos": 0}

    def fn(A, t, sick, prev):
        s = A.wary_state()
        for k in s["food_codes"]:
            st["bad"] += s["hurt_map"][k] != max(s["hurt_haz"][k], s["pi"])
            st["n_pos"] += s["n"][k] > 0
        st["steps"] += 1
        return prev

    life = stepwise("FLAT-L", steps, 0.3, fn)
    cv.check("2 FLAT-L: hurt = max(HAZ, pi) on food colours, whatever n_c", st["bad"] == 0 and st["steps"] > 0,
             f"{steps:,} steps, {life} lives; {st} (n_c is counted in FLAT too, but not used)")


def check_pi(steps):
    net, A = cv.adult("WARY-L", 4, steps, True)
    A.set_wary("WARY", 0.2)
    total, life, bad, moved, unfinished = 0, 0, 0, 0, None
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 4 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        info = A.get()
        total = int(info[0])
        s = A.wary_state()
        done = bool(info[6]) or int(info[2]) >= 3000
        use = [k for k in s["food_codes"] if s["n"][k] >= NMIN]
        exp = s["pi"]
        if done and use:
            exp = s["pi"] + RATE * (sum(s["hurt_haz"][k] >= LINE for k in use) / len(use) - s["pi"])
        got = A.wary_life_end()
        bad += got != exp
        moved += got != s["pi"]
        if not done:
            unfinished = got == s["pi"]
    net2, B = cv.adult("FLAT-L", 4, 0, False)
    B.set_wary("FLAT", 0.25)
    B.start(W.World(W.make_land(910001), R3.regrowth()), sick_on=True)
    flat_ok = B.wary_life_end() == 0.25
    cv.check("3 pi's update at a life's end (WARY); none for an unfinished life or FLAT",
             bad == 0 and moved > 0 and unfinished is not False and flat_ok,
             f"{life} lives, wrong {bad}, moved {moved}, last life unfinished and unchanged {unfinished}, FLAT {flat_ok}")


def check_unchanged(steps, scratch):
    out = Path(scratch) / "prev_params_d.npz"
    arms = ("HAZ-L", "SURE-L", "MEAN-L")
    code = f"""
import sys, numpy as np
sys.path.insert(0, r'{scratch}/fast')
import bobcore, lifecore, adultcore
assert 'prev_build' in adultcore.__file__, adultcore.__file__
sys.path.insert(0, r'{HERE.parent / "V230c"}')
import v230c
sys.path.insert(0, r'{HERE.parent / "V230"}')
import check_v230 as cv
res = {{}}
for i, arm in enumerate({arms!r}):
    res[arm] = cv.train_params(arm, 1 + i, {steps})[0]
np.savez(r'{out}', **{{k.replace('-', '_'): v for k, v in res.items()}})
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    prev = np.load(out)
    bad = [arm for i, arm in enumerate(arms)
           if not np.array_equal(prev[arm.replace("-", "_")], cv.train_params(arm, 1 + i, steps)[0])]
    cv.check("4 the earlier modes unchanged by the build (HAZ-L, SURE-L, MEAN-L)", not bad,
             f"{steps:,} steps each; differing {bad}")


def check_tests(steps):
    net, A = cv.adult("WARY-S", 5, steps, True)
    A.set_wary("WARY", 0.3)
    total, life = 0, 0
    while total < steps:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * 5 + life), R3.regrowth()), sick_on=True)
        A.run()
        A.wary_life_end()
        total = int(A.get()[0])
    A.get(net)
    pi0 = A.wary_state()["pi"]
    v230d.configure("WARY-S", 5, False)
    v230d.WARY["pi"] = pi0
    T = v229.new_adult(net, "WARY-S", 5, np.random.default_rng(0), 0, False)
    lives = v229.test_lives(T, list(v228.TEST_LANDS)[:12])
    pi1 = T.wary_state()["pi"]
    bad = 0
    for r in lives:
        bad += r["death_poison"] > r["dead"] or r["dead_before_meal"] > r["dead"] or r["took_o"] > r["opp_o"]
        bad += r["early_p"] + r["early_s"] + r["early_o"] > r["meals"] if "meals" in r else 0
        bad += (r["repeat_s"] > 0 and r["first_bite_s"] < 0) or (r["repeat_p"] > 0 and r["first_bite_p"] < 0)
        bad += r["dead"] != (1 - r["survived"])
        bad += (r["first_meal"] < 0) != (r["meals_per_1000"] == 0)
    cv.check("5 tests leave pi as it was; the new measures add up", pi1 == pi0 and pi0 > 0 and bad == 0,
             f"pi {pi0:.4f} -> {pi1:.4f} over {len(lives)} test lives; inconsistent {bad}; deaths "
             f"{sum(r['dead'] for r in lives):.0f}, by poison {sum(r['death_poison'] for r in lives):.0f}")


def wary_params(seed, steps):
    net, A = cv.adult("WARY-L", seed, steps, True)
    A.set_wary("WARY", 0.0)
    total, life = 0, 0
    while total < steps:
        life += 1
        A.start(W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth()), sick_on=True)
        A.run()
        A.wary_life_end()
        total = int(A.get()[0])
    A.get(net)
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS] + [[A.wary_state()["pi"]]])


def check_determinism(steps):
    a, b = wary_params(2, steps), wary_params(2, steps)
    cv.check("6 determinism: WARY-L twice (pi learned)", np.array_equal(a, b), f"{steps:,} steps, pi {a[-1]:.5f}")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    for arm in ("WARY-L", "WARY-S"):
        check_wary(arm, steps)
    check_flat(steps)
    check_pi(max(steps, 60_000))
    check_unchanged(steps, scratch)
    check_tests(steps)
    check_determinism(steps)
    print(f"{sum(cv.RES)}/{len(cv.RES)} checks pass on {host()}")
    (HERE / f"checks_v230d_{host()}.log").write_text("\n".join(cv.LOG + [f"{sum(cv.RES)}/{len(cv.RES)} pass"]) + "\n")
