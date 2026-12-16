"""V2-28b checks before data (questions.md, "Method"): V2-28's five checks under V2-28b's settings, plus the chosen
sickness size lost exactly at bite + D, and new adult lands. python checks_v228b.py -> checks_v228b_<host>.log"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v228b  # noqa: E402,F401  (sets V2-28b's settings on v228)
import v228  # noqa: E402
from v228 import np, W, R3, w3m, w3r  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="v228bchk_"))
(TMP / "pilot").mkdir()
v228.OUT = TMP
LOG = []


def report(name, ok, detail=""):
    LOG.append(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    print(LOG[-1], flush=True)


def set_choice(H, Ds=15, Dl=45):
    (TMP / "pilot" / "choice.json").write_text(json.dumps({"Ds": Ds, "Dl": Dl, "H": H}))


def same(a, b):
    return all(np.array_equal(a.p[k], b.p[k]) for k in a.p)


# 1. zero check: with H = 0 the three rules train bit-identically (hurt stays 0 everywhere)
set_choice(0.0)
nets = {arm: v228.adult(arm, 1, steps=3000, out=TMP / f"a_{arm}") for arm in ("NOW-L", "MEM-L", "SHUF-L")}
report("1 H = 0: NOW-L = MEM-L = SHUF-L after 3,000 adult steps", same(nets["NOW-L"], nets["MEM-L"]) and same(nets["NOW-L"], nets["SHUF-L"]))

# 2. sickness exactly D steps after each poison bite, and only then
set_choice(45.0, Ds=14, Dl=42)
v228.configure("NOW-L", 1, bumps=False)
D = v228.SICK["D"]
ok, nb, ns = True, 0, 0
for ls in range(910001, 910011):
    w = W.World(W.make_land(ls), R3.regrowth())
    rng = np.random.default_rng(ls)
    bites, sick = [], []
    while not w.done():
        # walk randomly, but step onto poison when next to it (to get bites)
        x, y = w.pos
        nb_p = [a for a, (dx, dy) in enumerate(W.MOVES[:4]) if (x + dx, y + dy) in w.poison_cells and w.food_full((x + dx, y + dy))]
        a = nb_p[0] if nb_p and w.E < W.EMAX else int(rng.integers(5))
        b0, s0 = w.bites_p, w.sick_n
        w.step(a)
        if w.bites_p > b0:
            bites.append(w.t)
        if w.sick_n > s0:
            sick += [w.t] * (w.sick_n - s0)
    expect = sorted(t + D for t in bites if t + D <= w.t and not (w.dead and t + D > w.t))
    ok &= sorted(sick) == [t for t in expect if t <= w.t][:len(sick)] and len(sick) <= len(bites)
    ok &= all((t - D) in bites for t in sick)
    nb, ns = nb + len(bites), ns + len(sick)
report("2 sickness strikes exactly D steps after a poison bite, and only then", ok and nb > 0 and ns > 0, f"bites {nb}, sicknesses {ns}")

# 3. the MEM rule: trace, split, per-bite dilution, 200-step cap
v228.RULE["kind"] = "MEM"
w = W.World(W.make_land(910001), R3.regrowth())
w.mod = v228.Table4()
P, S = w.c_poison, w.c_safe
w.t = 0
w.hist = [(0, P)]; w.mod.neg[P, 3] += 1
w.hist.append((10, S)); w.mod.neg[S, 3] += 1
w.t = 60
w.blame(1)
wp, ws = 0.98 ** 60, 0.98 ** 50
exp_p, exp_s = wp / (wp + ws), ws / (wp + ws)
ok3 = abs(w.hurt_of(P) - exp_p) < 1e-9 and abs(w.hurt_of(S) - exp_s) < 1e-9
for k in range(5):                                       # five clean bites of the safe colour dilute its blame
    w.hist.append((70 + k, S)); w.mod.neg[S, 3] += 1
ok3 &= abs(w.hurt_of(S) - exp_s / 6) < 1e-9
w.t = 400                                                # every bite older than 200 steps: nothing to blame
before = w.mod.pos.copy()
w.blame(1)
ok3 &= np.array_equal(before, w.mod.pos)
report("3 MEM: split by trace weight, per-bite dilution, 200-step cap", ok3, f"P {exp_p:.3f} S {exp_s:.3f}")

# 4. SHUF: the blame goes only to colours bitten so far this life
v228.RULE["kind"] = "SHUF"
v228.SHUF_RNG["r"] = np.random.default_rng(5)
w = W.World(W.make_land(910002), R3.regrowth())
w.mod = v228.Table4()
w.hist = [(0, 3), (5, 3), (9, w.c_safe)]
for c in (3, 3, w.c_safe):
    w.mod.neg[c, 3] += 1
w.t = 20
for _ in range(50):
    w.blame(1)
blamed = {c for c in range(8) if w.mod.pos[c, 3] > 0}
report("4 SHUF: blame only on colours already bitten", blamed <= {3, w.c_safe} and len(blamed) >= 1, f"blamed {sorted(blamed)}")

# 5. determinism
set_choice(50.0)
a1 = v228.adult("MEM-L", 2, steps=2500, out=TMP / "d1")
a2 = v228.adult("MEM-L", 2, steps=2500, out=TMP / "d2")
report("5 determinism: MEM-L seed 2, 2,500 steps twice", same(a1, a2))

# 6. the sickness costs exactly H (45 here) per poison bite due that step, and nothing at other steps
set_choice(45.0, Ds=14, Dl=42)
v228.configure("MEM-L", 1, bumps=False)
ok6, n6 = True, 0
for ls in range(910011, 910041):
    w = W.World(W.make_land(ls), R3.regrowth())
    rng = np.random.default_rng(ls)
    while not w.done():
        x, y = w.pos
        nb_p = [a for a, (dx, dy) in enumerate(W.MOVES[:4]) if (x + dx, y + dy) in w.poison_cells and w.food_full((x + dx, y + dy))]
        a = nb_p[0] if nb_p and w.E < W.EMAX else int(rng.integers(5))
        due = sum(1 for t in w.pending if t == w.t + 1)
        s0 = w.sick_n
        w.step(a)
        k = w.sick_n - s0
        ok6 &= k == due and w.harm_now == 45.0 * k
        n6 += k
report("6 each sickness costs exactly H = 45, only when due", ok6 and n6 > 0, f"sicknesses {n6}")

# 7. new adult lands, never V2-28's (86,000,000) or V2-27's (85,000,000)
report("7 adult lands 87,000,000 + 1,000 seed + life", v228.ADULT_LANDS == 87_000_000 and v228.OUT == TMP)

ok = all(x.startswith("PASS") for x in LOG)
LOG.append(f"All: {'PASS' if ok else 'FAIL'} ({sum(x.startswith('PASS') for x in LOG)}/{len(LOG)})")
(HERE / f"checks_v228b_{v228.host()}.log").write_text("\n".join(LOG) + "\n")
print(LOG[-1])
