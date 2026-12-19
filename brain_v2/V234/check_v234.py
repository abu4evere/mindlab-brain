"""V2-34 build checks:  python check_v234.py [STEPS]
1 the old position unchanged: every new switch off, a childhood with the eye and the adult engine's tests with EYE's
  body equal V2-33's build (git tag V233-done) bit for bit.
2 the swap check: the kind memory overwritten with noise at every step changes neither a CLEAN childhood nor CLEAN's
  tests by one bit; the same noise does change BOTH's tests (so the noise reaches what the reflexes read).
3 the colour memory holds only colours: while living (CLEAN's body), every cell sensed this step holds exactly the colour
  the land shows there now (0 for bare floor or eaten food), and no other value than the land's colours or 0 appears.
4 the meaning table starts empty on every land (the map's learned channels all 0 before the first step).
5 the nursery factor: a step's energy cost and tiredness gain are x nf (0.5 checked), and exactly as before at nf = 1.
6 the parent off: no copy step in a childhood without the parent; with it, copy steps; replay on rest runs.
7 the walking reflexes off: the action is the brain's (CLEAN's test differs from the same brain with the reflexes).
8 the shuffle: the identity "shuffle" changes nothing; a derangement changes the test.
9 determinism: a CLEAN childhood twice.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v234  # noqa: E402
from v234 import W, R3, adultcore, cchild  # noqa: E402

N, NN = 15, 225
RES, LOG = [], []
SCR = HERE / "output" / "checks"


def check(name, ok, info=""):
    RES.append(bool(ok))
    LOG.append(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))
    print(LOG[-1], flush=True)


def prev_build():
    """V2-33's fast/ (tag V233-done), built in output/checks/prev/fast."""
    d = SCR / "prev"
    if not (d / "fast" / "libbobcore.dll").exists() and not (d / "fast" / "libbobcore.so").exists():
        d.mkdir(parents=True, exist_ok=True)
        tar = subprocess.run(["git", "-C", str(HERE.parents[1]), "archive", "V233-done", "fast/*.cpp", "fast/*.hpp",
                              "fast/*.py"], capture_output=True, check=True).stdout
        import io
        import tarfile
        tarfile.open(fileobj=io.BytesIO(tar)).extractall(d)
        subprocess.run([sys.executable, str(d / "fast" / "build.py")], check=True, capture_output=True)
    return d / "fast"


def child_params(fast, steps, out, eye, clean):
    code = f"""
import sys
sys.path.insert(0, r'{fast}')
sys.path.append(r'{HERE.parent / "V28"}'); sys.path.append(r'{HERE.parent / "V215"}')
import lifecore, cchild
kw = {{'eye': {eye!r}}}
if {clean!r} is not None: kw['clean'] = {clean!r}
cchild.train(1, r'{out}', name='K', steps={steps}, test_snaps=False, **kw)
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    with np.load(Path(out) / "K_1.npz") as z:
        p = {k: z[k].copy() for k in z.files}
    lives = json.loads((Path(out) / "K_1_lives.json").read_text())
    return p, lives


def same(a, b):
    return a[0].keys() == b[0].keys() and all(np.array_equal(a[0][k], b[0][k]) for k in a[0]) and a[1] == b[1]


def adult_tests(fast, out, body_clean):
    code = f"""
import sys, json, numpy as np
sys.path.insert(0, r'{fast}')
sys.path.insert(0, r'{HERE.parent / "V228"}')
import adultcore, v228
from v228 import W, R3
from v226 import MoveVIN6
with np.load(r'{v234.V233 / "EYE_CS_1.npz"}') as z:
    net = MoveVIN6.from5({{k: z[k].copy() for k in z.files}})
v228.configure('NOW-S', 1, False); v228.SICK.update(on=False, new=False)
A = adultcore.Adult(net, 'NOW', v228.SICK['D'], v228.SICK['H'], np.random.default_rng(0), np.random.default_rng(1), 0, False)
A.set_eye('RING', 32, 5.0)
if {body_clean!r}:
    A.set_clean(0, True, False)
res = []
for ls in range(920001, 920011):
    A.start(W.World(W.make_land(ls), R3.regrowth()), sick_on=False)
    if {body_clean!r}:
        A.set_pshuf(None)
    A.set_rng(np.random.default_rng(ls))
    r = A.test_life(); r.update(A.v230d_stats()); r.update(A.eye_stats()); res.append(r)
open(r'{out}', 'w').write(json.dumps(res))
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    return json.loads(Path(out).read_text())


def c1(steps):
    prev, new = prev_build(), HERE.parents[1] / "fast"
    off = {"parent": 1, "cmem": 0, "reflexes": 1, "fr_rest": 0, "nursery": 0, "kind_noise": 0}
    a = child_params(prev, steps, SCR / "c1_prev", v234.EYE, None)
    b = child_params(new, steps, SCR / "c1_new", v234.EYE, None)
    c = child_params(new, steps, SCR / "c1_off", v234.EYE, off)
    ta = adult_tests(prev, SCR / "c1_tprev.json", False)
    tb = adult_tests(new, SCR / "c1_tnew.json", True)
    check("1 every new switch off equals V2-33's build (childhood with the eye; EYE's tests)",
          same(a, b) and same(a, c) and ta == tb,
          f"{steps:,}-step childhood: no clean arg {same(a, b)}, all switches off {same(a, c)}; 10 test lives {ta == tb}")


def tests_of(net, body, lands, kind_noise=False, shuffle=False):
    r = v234.test_brain(net, 1, body, shuffle=shuffle, kind_noise=kind_noise, lands=(("x", lands),))["x"]
    return [(x["survived"], x["t"], x["meals"], round(x["map_seen"], 9)) for x in r]


def c2(steps):
    new = HERE.parents[1] / "fast"
    cl, cn = v234.clean_of("CLEAN"), v234.clean_of("CLEAN", kind_noise=True)
    a = child_params(new, steps, SCR / "c2_a", v234.EYE, cl)
    b = child_params(new, steps, SCR / "c2_b", v234.EYE, cn)
    net = v234.load5(SCR / "c2_a" / "K_1.npz")
    lands = list(range(920001, 920011))
    t0, t1 = tests_of(net, ("CMEM", 0), lands), tests_of(net, ("CMEM", 0), lands, kind_noise=True)
    b0, b1 = tests_of(net, ("CMEM", 1), lands), tests_of(net, ("CMEM", 1), lands, kind_noise=True)
    check("2 the swap check: noise in the kind memory changes nothing for CLEAN; it does change BOTH's tests",
          same(a, b) and t0 == t1 and b0 != b1,
          f"childhood equal {same(a, b)}; CLEAN's 10 tests equal {t0 == t1}; BOTH's differ {b0 != b1}")
    return net


def world_trainer(ls, cmem=1):
    """A world-only Trainer (the untrained brain; no steps of its own) on land ls with the eye."""
    cchild.v28.configure("BEST", 1)
    netA = cchild.v215.with_season(cchild.B.DriveVIN(1, fixed_map=False))
    tr = cchild.lifecore.Trainer(netA, np.zeros(11), 0.0, (100.0,), 1.0, np.random.default_rng(0), 10,
                                 mem_learn=False, hurts=False, bumps=False)
    cchild.lib.tr_set_eye(tr.h, *v234.EYE)
    cchild.lib.tr_set_clean(tr.h, cmem, 0, 1, 0, 0)
    pw = W.World(W.make_land(ls), R3.regrowth())
    pw.auts, pw.wins, pw.L = [], [], 0
    tr.start(pw)
    return tr


def c3(steps=2000):
    st = {"steps": 0, "sensed": 0, "wrong": 0, "bad_value": 0}
    g = np.random.default_rng(5)
    o = np.zeros(3, np.int32)
    for ls in (920021, 920022, 920023):
        tr = world_trainer(ls)
        for _ in range(steps):
            tr.step(int(g.integers(5)))
            if tr.state()[4]:
                break
            cchild.lib.tr_check_cmem(tr.h, o.ctypes.data)
            st["steps"] += 1; st["sensed"] += int(o[0]); st["wrong"] += int(o[1]); st["bad_value"] += int(o[2])
    check("3 the colour memory holds only colours, and every cell sensed this step holds the land's colour now",
          st["wrong"] == 0 and st["bad_value"] == 0 and st["sensed"] > 0, str(st))


def c4():
    zeros = True
    for ls in (920031, 920032, 920033):
        m = world_trainer(ls).obs()
        zeros = zeros and not np.any(m[0]) and not np.any(m[2]) and not np.any(m[3])
    check("4 the meaning table starts empty on every land", zeros, "3 lands, learned channels all 0 at the start")


def c5():
    out = {}
    for nf in (0.5, 1.0):
        tr = world_trainer(920041)
        cchild.lib.tr_set_nf(tr.h, nf)
        rows = []
        for a in (4, 4, 4):                       # staying (no move, not on the shelter): cost 1 x nf, tiredness +nf
            s0 = tr.state()
            tr.step(a)
            s1 = tr.state()
            rows.append((float(s0[1] - s1[1]), float(s1[2] - s0[2])))
        out[nf] = rows
    ok = all(abs(dE - 0.5) < 1e-12 and abs(dF - 0.5) < 1e-12 for dE, dF in out[0.5]) and         all(dE == 1.0 and dF == 1.0 for dE, dF in out[1.0])
    check("5 the nursery factor: cost and tiredness x nf", ok, str(out))


def c6_7_9(steps):
    new = HERE.parents[1] / "fast"
    m_c = child_params(new, steps, SCR / "c6_clean", v234.EYE, v234.clean_of("CLEAN"))
    m_b = child_params(new, steps, SCR / "c6_both", v234.EYE, v234.clean_of("BOTH"))
    u_c = json.loads((SCR / "c6_clean" / "K_1_lives.json").read_text())["updates"]
    u_b = json.loads((SCR / "c6_both" / "K_1_lives.json").read_text())["updates"]
    check("6 the parent: no copy step without it, copy steps with it; replay on rest runs",
          u_c["copy"] == 0 and u_b["copy"] > 0 and u_c["replay"] > 0, f"CLEAN {u_c}; BOTH {u_b}")
    net = v234.load5(SCR / "c6_clean" / "K_1.npz")
    lands = list(range(920051, 920061))
    off, on = tests_of(net, ("CMEM", 0), lands), tests_of(net, ("CMEM", 1), lands)
    check("7 the walking reflexes off: the brain's own actions (the test differs from the same brain with them)",
          off != on, f"10 lives: off {sum(x[0] for x in off)} survived, on {sum(x[0] for x in on)}")
    ident = v234.test_brain(net, 1, ("CMEM", 0), lands=(("x", lands),))["x"]
    A = v234.adult_for(net, 1)
    v234.body_set(A, ("CMEM", 0))
    idr = []
    for ls in lands:
        A.start(W.World(W.make_land(ls), R3.regrowth()), sick_on=False)
        A.set_pshuf(list(range(8)))
        A.set_rng(np.random.default_rng(ls))
        r = A.test_life()
        idr.append(r["t"])
    der = tests_of(net, ("CMEM", 0), lands, shuffle=True)
    check("8 the shuffle: the identity changes nothing; a derangement changes the test",
          idr == [x["t"] for x in ident] and der != off, f"identity equal {idr == [x['t'] for x in ident]}; "
          f"deranged differs {der != off}")
    again = child_params(new, steps, SCR / "c9_again", v234.EYE, v234.clean_of("CLEAN"))
    check("9 determinism: a CLEAN childhood twice", same(m_c, again), f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 30_000
    SCR.mkdir(parents=True, exist_ok=True)
    c1(steps)
    net = c2(steps)
    c3()
    c4()
    c5()
    c6_7_9(steps)
    host = v234.host()
    print(f"{sum(RES)}/{len(RES)} checks pass on {host}")
    (HERE / f"checks_v234_{host}.log").write_text("\n".join(LOG + [f"{sum(RES)}/{len(RES)} pass"]) + "\n")
