"""V2-30f: trust a new food sooner once it proves safe (questions.md, V230f-frozen).

WARY plus a learned harm window w (fast/adult.cpp: trust, wwin): a bite counts toward n_c once w steps old instead of
200; w = the longest of the last 100 per-life largest blamed gaps (food colours with HAZ hurt >= 0.5) seen at least
5 times, plus 1, at most 200 (amendment A1); 200 until 20 lives are recorded; frozen in tests. Arms (S = delay 14, L = 42):
  TRUSTX-S / TRUSTX-L   TRUST in V2-30e's MIX world (against V2-30e's WARY, reused)
  TRUST-S / TRUST-L     TRUST in V2-30d's one-poison world (against V2-30d's WARY, reused)
  python v230f.py job TRUSTX-S 1      adult phase (1M) and tests -> output/adult, output/test
  python v230f.py repro WARYX-S 1     V2-30e's WARY again on this build -> output/repro (WARY-S: V2-30d's)
  python v230f.py retest WARYX-S 1    a reused WARY brain tested on this build (new measures) -> output/retest_mix
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V230e"))
import v230e  # noqa: E402  (MIX world, the bad food, WARY, the blame arms)
from v230e import v230d, v230, v229, v228, W, np  # noqa: E402

v228.OUT = HERE / "output"                      # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
TRUST = {"on": False, "w": 200, "force_mix": False}
_mix_configure = v229.configure                 # v230e's (always MIX)
_plain_configure = v230e._v230d_configure       # v230d's (the one-poison world)


def configure(arm, seed, bumps):
    kind, dl = arm.split("-")
    mix = kind in ("TRUSTX", "WARYX") or TRUST["force_mix"]
    base = "WARY" if kind in ("TRUST", "TRUSTX", "WARYX") else kind
    (_mix_configure if mix else _plain_configure)(f"{base}-{dl}", seed, bumps)
    TRUST["on"] = kind.startswith("TRUST")


v229.configure = configure
_new_adult = v229.new_adult


def new_adult(net, arm, seed, rng, steps, bumps):
    A = _new_adult(net, arm, seed, rng, steps, bumps)
    A.set_trust(TRUST["on"], TRUST["w"])
    return A


v229.new_adult = new_adult


def adult_c(arm, seed, steps=v228.ADULT_STEPS, out=None):
    """V2-30e's loop (WARY learns pi at each finished life), plus TRUST's window at each finished life."""
    out = Path(out or v228.OUT / "adult")
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return None
    v230d.WARY["pi"] = 0.0
    TRUST["w"] = 200
    net = v228.home_brain(seed)
    A = v229.new_adult(net, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, True)
    trust = TRUST["on"]
    total, life, t0, log, nxt, pis, ws = 0, 0, time.time(), [], v229.CURVE, [], []
    while total < steps:
        life += 1
        pis.append(A.wary_state()["pi"])
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), v228.R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        A.wary_life_end()
        w = A.trust_life_end() if trust else 200
        ws.append(w)
        total = int(A.get()[0])
        if total >= nxt or total >= steps:
            A.get(net)
            log.append({"step": total, "life": life, "seconds": round(time.time() - t0), "pi": A.wary_state()["pi"],
                        "w": w, "blame": A.v230_stats()[1], "xblame": A.v230e_stats()[1]})
            print(json.dumps({k: v for k, v in log[-1].items() if k != "xblame"}), flush=True)
            while nxt <= total:
                nxt += v229.CURVE
    A.get(net)
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({
        "log": log, "lives": life, "D": v228.SICK["D"], "H": v228.SICK["H"], "pi_life": pis, "w_life": ws,
        "pi_final": A.wary_state()["pi"], "w_final": ws[-1] if ws else 200,
        "gaps": A.trust_gaps(), "trust": trust, "world": "MIX" if "X" in arm.split("-")[0] else "ONE",
        "machine": v228.host(), "engine": "C++"}))
    print("adult done", arm, seed, flush=True)
    return net


def test(arm, seed, adult_dir=None, test_dir=None, log=None):
    """The tests with pi and w frozen at the brain's final values."""
    tl = json.loads(Path(log or (v228.OUT / "adult" / f"trainlog_{arm}_{seed}.json")).read_text())
    v230d.WARY["pi"] = tl["pi_final"]
    TRUST["w"] = tl.get("w_final", 200)
    v229.test_c(arm, seed, adult_dir=adult_dir, test_dir=test_dir)


def job(arm, seed):
    adult_c(arm, seed)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


SRC = {"WARYX": HERE.parent / "V230e" / "output" / "adult", "WARY": HERE.parent / "V230d" / "output" / "adult"}


def repro(arm, seed):
    adult_c(arm, seed, out=HERE / "output" / "repro")
    print("repro done", arm, seed, flush=True)


def retest(arm, seed):
    """A reused WARY brain (V2-30e's for WARYX, V2-30d's for WARY) tested on this build for the new measures."""
    kind, dl = arm.split("-")
    TRUST["force_mix"] = kind == "WARYX"
    test(f"WARY-{dl}", seed, adult_dir=SRC[kind], test_dir=HERE / "output" / ("retest_mix" if kind == "WARYX" else "retest_one"),
         log=SRC[kind] / f"trainlog_WARY-{dl}_{seed}.json")
    print("retest done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    {"job": job, "repro": repro, "retest": retest}[a[1]](a[2], int(a[3]))
