"""V2-6's checks before data (questions.md, "Checks before data"; all must pass).
  1 zero check: with the new weights at 0, the channel empty, g = 0 and no flash food (and V2-2's hunger line 80):
    a) every arm's life is V2-2's FT-NOGOAL life step for step (RMS seeds 1-2, lands 950001-950002);
    b) a short NO-SIGNAL fine-tuning gives V2-2's FT-NOGOAL parameters bit for bit (same machine);
    c) with the flash food on and the new weights 0, SIGNAL, SHAM and NO-SIGNAL live identical lives (the new input
       does nothing until learned)
  2 flash food follows its rule (timing, distance, lifetime, one meal, never regrows); the sham cell is at the same
    distance and never a food cell; FOODMARK changes only the food channel at the flash cell (the world's memory and
    the reflexes untouched); the hunger reflex starts at 20 in every arm
  3 determinism and resume (SIGNAL, flash on)
  4 the reward is the drive reward unchanged (one R3.reward call, kind D3)
  python checks_v26.py
"""
from __future__ import annotations

import inspect
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v26  # noqa: E402
import numpy as np  # noqa: E402
from v26 import v22, W, R3, w3m, w3n  # noqa: E402

OK = []
CHK = HERE / "output_checks"


def check(name, cond, detail=""):
    OK.append(bool(cond))
    print(f"{name}: {'PASS' if cond else 'FAIL'} {detail}", flush=True)


def traj():
    rec = []
    return rec, (lambda w, a, d0, cur: rec.append((int(a), tuple(w.pos), float(w.E), float(w.F))))


def zero_check():
    v26.FLASH["on"], v26.BODY["h_line"] = False, 80.0
    try:
        for s in (1, 2):
            for ls in (950001, 950002):
                v22.configure(s)
                ref, f = traj()
                v22.life(v22.goalvin_from_rms(s), s, ls, "FT-NOGOAL", on_step=f)
                for arm, kind in v26.ARMS.items():
                    v26.configure(s)
                    got, f = traj()
                    v26.life(v22.goalvin_from_rms(s), s, ls, kind, on_step=f)
                    check(f"1a zero check seed {s} land {ls} {arm}", got == ref, f"({len(ref)} steps)")
        shutil.rmtree(CHK, ignore_errors=True)
        v22.OUT = v26.OUT = CHK
        v22.train("FT-NOGOAL", 2, 3000, "_z22")
        v26.train("NO-SIGNAL", 2, 3000, "_z26")
        with np.load(CHK / "net_FT-NOGOAL_2_z22.npz") as a, np.load(CHK / "net_NO-SIGNAL_2_z26.npz") as b:
            same = all(np.array_equal(a[k], b[k]) for k in a.files) and set(a.files) == set(b.files)
            moved = not np.array_equal(a["Wo"], v22.goalvin_from_rms(2).p["Wo"])
        check("1b NO-SIGNAL fine-tuning (no flash, line 80) = V2-2's FT-NOGOAL bit for bit", same and moved)
    finally:
        v26.FLASH["on"], v26.BODY["h_line"] = True, 20.0
    for s, ls in ((1, 950001), (2, 950002)):
        runs = {}
        for arm, kind in v26.ARMS.items():
            v26.configure(s)
            got, f = traj()
            _, m = v26.life(v22.goalvin_from_rms(s), s, ls, kind, on_step=f)
            runs[arm] = (got, m["flash_spawned"], m["mark_steps"])
        same = runs["SIGNAL"][0] == runs["SHAM"][0] == runs["NO-SIGNAL"][0]
        check(f"1c flash on, new weights 0: SIGNAL = SHAM = NO-SIGNAL step for step (seed {s}, land {ls})",
              same and runs["SIGNAL"][1] > 0 and runs["SIGNAL"][2] > 0,
              f"(flashes {runs['SIGNAL'][1]}, marked steps {runs['SIGNAL'][2]}; FOODMARK differs: "
              f"{runs['FOODMARK'][0] != runs['NO-SIGNAL'][0]})")


def flash_rules():
    lo_g, hi_g = v26.FLASH["gap"]
    lo_d, hi_d = v26.FLASH["dist"]
    bad, n_sp, n_end, ends = [], 0, 0, {"eaten": 0, "expired": 0, "absorbed": 0}
    fm = {"n": 0, "bad": 0}
    for s, ls, kind in ((1, 950001, "signal"), (1, 950002, "foodmark"), (2, 950003, "sham"), (2, 950004, "none"),
                        (3, 950005, "signal")):
        v26.configure(s)
        log = []

        def spy(w, a, d0, cur, kind=kind):
            if w.flash is None or fm["n"] >= 40:
                return
            mem = w.m_food.copy()
            m_fm, l_fm = v26.observe(w, "foodmark")
            m_no, l_no = v26.observe(w, "none")
            c = w.flash["cell"]
            diff = np.argwhere(m_fm != m_no)
            fm["n"] += 1
            fm["bad"] += not (l_fm == l_no and np.array_equal(mem, w.m_food) and
                              (len(diff) == 0 or (len(diff) == 1 and tuple(diff[0]) == (W.CH_FOOD, c[1], c[0]))) and
                              m_fm[W.CH_FOOD, c[1], c[0]] == 1.0)
        w, m = v26.life(v22.goalvin_from_rms(s), s, ls, kind, on_step=spy, flash_log=log)
        spawns = [e for e in log if e[0] == "spawn"]
        endl = [e for e in log if e[0] == "end"]
        n_sp += len(spawns)
        n_end += len(endl)
        prev = 0
        for e in spawns:
            _, t, f, sham_d, badcells, food0 = e
            gap = t - prev
            prev = t
            if m["flash_skipped"] == 0 and not (lo_g <= gap <= hi_g):
                bad.append(("gap", ls, gap))
            if not (lo_d <= f["dist"] <= hi_d) or f["cell"] in badcells or w.walls[f["cell"][1], f["cell"][0]]:
                bad.append(("cell", ls, f))
            if f["sham"] is None or f["sham"] == f["cell"] or f["sham"] in food0:
                bad.append(("sham", ls, f))
            if sham_d != f["dist"]:
                bad.append(("sham distance", ls, sham_d, f["dist"]))
        for e in endl:
            _, how, t, f, E, pos = e
            ends[how] += 1
            if how == "expired" and t - f["born"] != v26.FLASH["last"]:
                bad.append(("lifetime", ls, t - f["born"]))
            if how == "eaten" and (pos != f["cell"] or t - f["born"] > v26.FLASH["last"]):
                bad.append(("eaten", ls, pos, f))
            if how == "eaten" and f["cell"] in w.food and not any(f["cell"] in W.block_cells(p) for p in w.patches):
                bad.append(("regrows", ls, f))
        if len(spawns) - len(endl) > 1 or m["flash_eaten"] != ends_count(endl, "eaten"):
            bad.append(("count", ls, len(spawns), len(endl)))
    check("2a flash food: gaps 100-200, distance 8-14 on an allowed cell, lifetime, one meal, no regrowth",
          not bad and n_sp > 20 and ends["eaten"] > 0, f"({n_sp} flashes, ends {ends}; problems {bad[:3]})")
    check("2b the sham cell: same path distance, never the flash's cell or a food cell", not [b for b in bad if b[0].startswith("sham")])
    check("2c FOODMARK changes only the food channel at the flash cell (memory, levels untouched)",
          fm["n"] > 0 and fm["bad"] == 0, f"({fm['n']} states)")
    # the hunger reflex: the same body for every arm (configure does not depend on the arm), line 20
    v26.configure(1)
    w = W.World(W.make_land(950001), R3.regrowth())
    w.F = 0.0
    free = [(x, y) for y in range(W.N) for x in range(W.N) if not w.walls[y, x] and abs(x - w.pos[0]) + abs(y - w.pos[1]) > 3]
    w.m_food[:] = False
    w.m_food[free[0][1], free[0][0]] = True
    w.m_seen[:] = True
    w.m_wall[:] = w.walls
    body = w3m.Reflex()
    w.E = 20.5
    a1 = body.act(w, 4)
    h1 = body.hungry
    body2 = w3m.Reflex()
    w.E = 20.0
    a2 = body2.act(w, 4)
    check("2d the hunger reflex starts at 20 (W3n's Body, hunger on)",
          w3m.Reflex is w3n.Body and w3n.BODY["hunger"] and w3n.H_LINE == 20.0 and not h1 and a1 == 4 and body2.hungry
          and a2 != 4, f"(H_LINE {w3n.H_LINE}, hunger {w3n.BODY['hunger']})")


def ends_count(endl, how):
    return sum(1 for e in endl if e[1] == how)


def resume_and_determinism():
    v26.OUT = CHK
    v26.CKPT_EVERY = 1000
    v26.train("SIGNAL", 2, 1500, "_ck")
    ck = CHK / "ckpt_SIGNAL_2_ck.pkl"
    saved = ck.read_bytes()
    v26.train("SIGNAL", 2, 4500, "_ck")
    with np.load(CHK / "net_SIGNAL_2_ck.npz") as z:
        a = {k: z[k].copy() for k in z.files}
    ck.write_bytes(saved)
    v26.train("SIGNAL", 2, 4500, "_ck")
    with np.load(CHK / "net_SIGNAL_2_ck.npz") as z:
        b = {k: z[k].copy() for k in z.files}
    check("3a two resumes from the same checkpoint give identical parameters", all(np.array_equal(a[k], b[k]) for k in a))
    for tag in ("_d1", "_d2"):
        v26.train("SIGNAL", 2, 2000, tag)
    with np.load(CHK / "net_SIGNAL_2_d1.npz") as z1, np.load(CHK / "net_SIGNAL_2_d2.npz") as z2:
        same = all(np.array_equal(z1[k], z2[k]) for k in z1.files)
        moved = not np.array_equal(z1["Wo"], v22.goalvin_from_rms(2).p["Wo"])
    check("3b the same fine-tuning twice gives identical parameters (and learning moves them)", same and moved)


def reward_unchanged():
    src = inspect.getsource(v26)
    check("4 the reward is R3.reward('D3', ...) only", src.count("R3.reward(") == 1 and 'R3.reward("D3"' in src)


if __name__ == "__main__":
    reward_unchanged()
    zero_check()
    flash_rules()
    resume_and_determinism()
    print("All:", "PASS" if all(OK) else "FAIL", f"({sum(OK)}/{len(OK)})")
