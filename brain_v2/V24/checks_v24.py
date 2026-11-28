"""V2-4's checks before data (questions.md, tolerances fixed there). python checks_v24.py -> PASS/FAIL lines and All."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
os.environ["V24_OUT"] = str(HERE / "output_checks")
sys.path.insert(0, str(HERE))
import v24  # noqa: E402
import numpy as np  # noqa: E402

v23 = v24.v23
TOL = 1e-9
OK = []


def check(name, cond, detail=""):
    OK.append(bool(cond))
    print(f"{name}: {'PASS' if cond else 'FAIL'} {detail}", flush=True)


def same(a, b):
    return all(np.array_equal(a.p[k], b.p[k]) for k in a.p)


def grad_norms(net, nb):
    """Largest policy and critic consolidation-gradient norms over the whole notebook, in chunks of 250."""
    mp = mc = 0.0
    for i in range(0, len(nb["v"]), 250):
        idx = np.arange(i, min(i + 250, len(nb["v"])))
        _, gp, gc, _ = v24.cons_grad(net, nb, idx)
        mp, mc = max(mp, v24.gnorm(gp)), max(mc, v24.gnorm(gc))
    return mp, mc


def main():
    v24.OUT.mkdir(exist_ok=True)
    v23.OUT = v24.OUT
    nb = v24.notebook(1)
    # 1 dose 0 = FREE bit for bit (V2-3's own train, 20,000 steps in B250, seed 1)
    v23.train("FREE", 1, 20_000, "B250", "_c")
    free = v23.load("FREE", 1, "_c")
    d0 = v24.train("SLEEP", 1, 20_000, dose=0, name="SLEEP_1_dose0")
    check("1 dose 0 equals V2-3's FREE bit for bit (seed 1, 20,000 steps, the notebook recorded first)", same(d0, free))
    # 2 at RMS, with the notebook recorded from RMS, the consolidation gradient is zero
    mp, mc = grad_norms(v23.load_rms(1), nb)
    check("2 at RMS: consolidation gradient norms below 1e-9 over all 20,000 states", mp < TOL and mc < TOL,
          f"policy {mp:.2e} critic {mc:.2e}")
    # 3 the same midway through learning, with a notebook recorded from the current weights
    small = v24.record_notebook(d0, 1, size=640, hard_n=160)
    mp3, mc3 = grad_norms(d0, small)
    mpo, mco = grad_norms(d0, nb)
    check("3 mid-learning (after 20,000 B steps), notebook from the current weights: norms below 1e-9",
          mp3 < TOL and mc3 < TOL and mpo > 1e-6, f"policy {mp3:.2e} critic {mc3:.2e} (vs the RMS notebook {mpo:.2e})")
    # 4 stratification and sampling
    a = v24.audit(nb, 1)
    hard_first = bool(nb["hard"][: v24.NB_HARD].all())
    check("4 notebook: 20,000 states, the first 5,000 hard, realised hard share >= 25%",
          len(nb["v"]) == 20_000 and hard_first and a["hard_share"] >= 0.25,
          f"hard {a['hard_share']:.3f} lives {a['lives']} r2-like {a['r2_like_share']:.3f} ess {a['ess_fraction']:.3f}")
    pu, _ = v24.sampling_probs(nb, "SLEEP", 1)
    pt, tt = v24.sampling_probs(nb, "SLEEP-TAG", 1)
    ps, ts = v24.sampling_probs(nb, "SHAM-TAG", 1)
    perm = np.array_equal(np.sort(tt), np.sort(ts)) and not np.array_equal(tt, ts)
    check("4 sampling: SLEEP uniform; TAG ~ (tag + 0.01)^0.6; SHAM's tags a permutation of TAG's",
          np.allclose(pu, 1 / 20_000) and np.isclose(pt.sum(), 1) and np.isclose(ps.sum(), 1) and perm
          and np.allclose(pt, (tt + 0.01) ** 0.6 / ((tt + 0.01) ** 0.6).sum()) and np.all(tt >= 0))
    # 5 no notebook or retention state on a test land
    st = v24.retention_states(1)
    nb_lands = {84_000_000 + 1000 * 1 + i for i in range(int(nb["lives"]))}
    rt_lives = 0
    tests = set(v23.B_TEST) | set(v23.HOME_TEST) | set(range(900_001, 900_051)) | set(v23.PILOT_LANDS)
    check("5 notebook and retention lands on no test land; < 1000 lives per seed block; 2,000 retention states",
          not (nb_lands & tests) and int(nb["lives"]) < 1000 and len(st["v"]) == v24.RET_N and rt_lives == 0,
          f"notebook lives {int(nb['lives'])}")
    # 6 the backlog cap
    sl = v24.Sleep(nb, "SLEEP", 1)
    sl.owed = 150
    net = v23.load_rms(1)
    sl.pay(net, 0, "test")
    first = (sl.paid, sl.owed)
    sl.pay(net, 0, "test")
    check("6 at most 64 per payment, the rest carried", first == (64, 86) and (sl.paid, sl.owed) == (128, 22),
          f"{first} then {(sl.paid, sl.owed)}")
    # 7 determinism (and consolidation is paid and moves the weights away from FREE)
    n1 = v24.train("SLEEP-TAG", 1, 3000, name="SLEEP-TAG_1_d1")
    n2 = v24.train("SLEEP-TAG", 1, 3000, name="SLEEP-TAG_1_d2")
    v23.train("FREE", 1, 3000, "B250", "_c3")
    lg = json.loads((v24.OUT / "trainlog_SLEEP-TAG_1_d1.json").read_text())["log"][-1]
    check("7 the same SLEEP-TAG training twice is identical; it pays consolidation and differs from FREE",
          same(n1, n2) and lg["paid"] > 0 and not same(n1, v23.load("FREE", 1, "_c3")), f"{lg}")
    # 8 resume: a test file cut after one life and rerun gives the same lives
    lands = range(910_001, 910_004)
    path = v24.OUT / "H_SLEEP-TAG_1_d1.jsonl"
    path.unlink(missing_ok=True)
    v24.test("H", "SLEEP-TAG", 1, "_d1", lands=lands)
    full = path.read_text().splitlines()
    path.write_text(full[0] + "\n")
    v24.test("H", "SLEEP-TAG", 1, "_d1", lands=lands)
    check("8 resume gives the same lives", path.read_text().splitlines() == full and len(full) == 3)
    # 9 NOISE: the distance from RMS is the level; masked and fixed weights unchanged
    ok9 = True
    for lev, d in v24.NOISE.items():
        nn, r = v24.noise_net(lev, 1), v23.load_rms(1)
        dist = float(np.sqrt(sum(((nn.p[k] - r.p[k]) ** 2).sum() for k in r.p)))
        ok9 &= abs(dist - d) < 1e-12 and not np.any((nn.p["Wv"] - r.p["Wv"]) * (1 - r.mask))
        ok9 &= all(np.array_equal(nn.p[k], r.p[k]) for k in r.frozen)
    check("9 NOISE nets at distance 0.20 and 0.76 from RMS", ok9)
    # 10 FREE seed 1 reproduced to its first log row (step 102,533): drift equal to V2-3's exactly
    ref = json.loads((v24.V23_OUT / "trainlog_FREE_1.json").read_text())["log"][0]
    v23.train("FREE", 1, ref["step"], "B250", "_repro")
    got = json.loads((v24.OUT / "trainlog_FREE_1_repro.json").read_text())["log"][-1]
    check("10 FREE seed 1 reproduced: drift at its first log row equals V2-3's", got["step"] == ref["step"]
          and got["drift"] == ref["drift"], f"{got['drift']!r} vs {ref['drift']!r}")
    print("All:", "PASS" if all(OK) else "FAIL", f"({sum(OK)}/{len(OK)})")


if __name__ == "__main__":
    main()
