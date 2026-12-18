"""V2-31: learning from another Bob's experience (questions.md, V231-frozen).

V2-30d's world and WARY Bob, plus a scripted companion (fast/adult.cpp, ad_set_comp): it keeps within 1 cell of Bob,
tastes a food in reach at random (at most one taste per 10 steps, no food used up), gets sick D steps after a poison
taste and cries; Bob's planner never sees it. Arms (S = delay 14, L = 42):
  WATCH-S / WATCH-L   watched harm + watched trust (a seen taste counts half an own bite)
  SHAM-S  / SHAM-L    WATCH, each seen taste recorded under a food colour drawn at random (the cries real)
  HARM-S  / HARM-L    watched harm only (diagnostic)
  NOWATCH             V2-30d's WARY brains (the companion present, ignored), retested on this build
  python v231.py job WATCH-S 1      adult phase (1M) and tests -> output/adult, output/test
  python v231.py repro WARY-S 1     V2-30d's WARY again on this build, companion present and ignored -> output/repro
  python v231.py retest WARY-S 1    V2-30d's WARY brain tested with the companion present -> output/retest
  python v231.py pilot 17           the pilot (seed 17): companion rates and the map's reward at hurt pi, pi/1.5, pi/2
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V230f"))
import v230f  # noqa: E402  (V2-30e's and V2-30d's chain; TRUST stays off here)
from v230f import v230d, v229, v228, W, np  # noqa: E402
import adultcore  # noqa: E402

v228.OUT = HERE / "output"
SEED_C = 20261231                                 # the companion's streams: [SEED_C, seed, life], [..., 1] for SHAM
KINDS = {"WATCH": "WATCH", "SHAM": "SHAM", "HARM": "HARM", "WARY": "NOWATCH", "NOWATCH": "NOWATCH"}
COMP = {"on": False, "watch": "NOWATCH", "seed": 0, "n": 0, "force_off": False}   # force_off: the checks' no-companion Bob
V230D_ADULT = HERE.parent / "V230d" / "output" / "adult"


def configure(arm, seed, bumps):
    kind, dl = arm.split("-")
    v230f._plain_configure(f"WARY-{dl}", seed, bumps)     # V2-30d's one-poison world and WARY
    v230f.TRUST["on"] = False
    COMP.update(on=not COMP["force_off"], watch=KINDS[kind], seed=seed, n=0)


v229.configure = configure
_start = adultcore.Adult.start                    # v230e's (the bad food, absent in this world)


def start(self, pw, sick_on=True):
    _start(self, pw, sick_on)
    if COMP["on"]:
        COMP["n"] += 1
        s, n = COMP["seed"], COMP["n"]
        self.set_comp(True, COMP["watch"], np.random.default_rng([SEED_C, s, n]),
                      np.random.default_rng([SEED_C, s, n, 1]))


adultcore.Adult.start = start
_test_lives = v229.test_lives                     # v230e's


def test_lives(A, lands, safe_mode=False, sick_on=True):
    out = []
    for ls in lands:
        r = _test_lives(A, [ls], safe_mode, sick_on)[0]
        r.update(A.v231_stats())
        out.append(r)
    return out


v229.test_lives = test_lives


def adult_c(arm, seed, out=None):
    """V2-30f's loop (WARY learns pi at each finished life; TRUST off), the companion present."""
    COMP["n"] = 0
    return v230f.adult_c(arm, seed, out=out)


def test(arm, seed, adult_dir=None, test_dir=None, log=None):
    COMP["n"] = 0
    v230f.test(arm, seed, adult_dir=adult_dir, test_dir=test_dir, log=log)


def job(arm, seed):
    adult_c(arm, seed)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


def repro(arm, seed):
    adult_c(arm, seed, out=HERE / "output" / "repro")
    print("repro done", arm, seed, flush=True)


def retest(arm, seed):
    """V2-30d's WARY brain (NOWATCH) tested on this build with the companion present and ignored."""
    dl = arm.split("-")[1]
    test(f"WARY-{dl}", seed, adult_dir=V230D_ADULT, test_dir=HERE / "output" / "retest",
         log=V230D_ADULT / f"trainlog_WARY-{dl}_{seed}.json")
    print("retest done", arm, seed, flush=True)


def pilot(seed):
    """Reports only (nothing chosen from it): on V2-30d's WARY brains (delays 14, 42; seed 1) tested with the
    companion present and WATCH's memory, how often Bob sees tastes and poison tastes with their cries before his own
    first sickness; and, on each brain's own first test land, the planner's reward of a never-eaten food at hurt pi,
    pi/1.5 and pi/2 (the cell's reward map value with the hurt channel set there)."""
    out = HERE / "output" / "pilot"
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for dl in ("S", "L"):
        tl = json.loads((V230D_ADULT / f"trainlog_WARY-{dl}_1.json").read_text())
        v230d.WARY["pi"] = tl["pi_final"]
        net = v229.c228.load(V230D_ADULT / f"WARY-{dl}_1.npz")
        A = v229.new_adult(net, f"WATCH-{dl}", seed, np.random.default_rng(0), 0, False)
        COMP["n"] = 0
        lives = test_lives(A, list(range(970001, 970021)))
        rew = {}                                  # V2-30d's fixed-map check (diag_values_v230d.py), all 16 brains
        for s in range(1, 17):
            pi = json.loads((V230D_ADULT / f"trainlog_WARY-{dl}_{s}.json").read_text())["pi_final"]
            B = adultcore.Adult(v229.c228.load(V230D_ADULT / f"WARY-{dl}_{s}.npz"), "HAZ", 42, 50.0,
                                np.random.default_rng(0), np.random.default_rng(1), 0, False)
            for name, h in (("pi", pi), ("pi/1.5", pi / 1.5), ("pi/2", pi / 2), ("0", 0.0)):
                m = np.zeros((6, 15, 15))
                m[2, 7, 4], m[5, 7, 4] = 1.0, h
                r, _ = B.plan_rv(m.reshape(-1), np.array([0.3, 0.2, 0.5]))
                rew.setdefault(name, []).append(float(np.asarray(r).reshape(15, 15)[7, 4]))
        rew = {k: {"mean": float(np.mean(v)), "positive": int(sum(x > 0 for x in v))} for k, v in rew.items()}
        pi = tl["pi_final"]
        k = lambda key: [x[key] for x in lives]                                          # noqa: E731
        res[dl] = {"pi": pi, "lives": len(lives), "tastes_mean": float(np.mean(k("c_tastes"))),
                   "taste_p_mean": float(np.mean(k("c_taste_p"))), "cries_mean": float(np.mean(k("c_cries"))),
                   "gate_share": float(np.mean([x["c_cries_before"] > 0 for x in lives])),
                   "far_steps_mean": float(np.mean(k("c_far_steps"))), "survival": float(np.mean(k("survived"))),
                   "reward_at_hurt": rew}
        print(dl, json.dumps(res[dl]), flush=True)
    (out / f"pilot_{seed}.json").write_text(json.dumps({**res, "machine": v228.host()}, indent=1))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pilot":
        pilot(int(a[2]))
    else:
        {"job": job, "repro": repro, "retest": retest}[a[1]](a[2], int(a[3]))
