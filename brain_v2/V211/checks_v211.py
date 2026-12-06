"""V2-11 checks before data.  exam_crafter/.venv python checks_v211.py"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v211  # noqa: E402
import v211_home  # noqa: E402
from v211 import BR, B3, cx2, cx3  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def run_steps(net, learner, steps=1500, seed_base=cx3.ADAPT_BASE + 10_000):
    import crafter
    total, life = 0, 0
    while total < steps:
        life += 1
        s = seed_base + life
        env = crafter.Env(seed=s)
        pl = cx3.AdaptPlayer(net, np.random.default_rng(s), learner)
        env.reset()
        pl.reset()
        info, done, n = v211.P.first_info(env), False, 0
        while not done:
            act = pl.act(env, info)
            _, _, done, info = env.step(act)
            pl.after(env)
            n += 1
        learner.end_life(info, n < env._length)
        total += n
    return life


def main():
    scr = HERE / "output_checks"
    shutil.rmtree(scr, ignore_errors=True)
    scr.mkdir()

    # 1. 0k equivalence: SEP-HEAD and CAPACITY-CTRL match BEST on held-out states
    best = cx3.brain("BEST", 1)
    sep0 = v211.build_net("SEP-HEAD", 1)
    cap0 = v211.build_net("CAPACITY-CTRL", 1)
    rng = np.random.default_rng(42)
    maps = rng.uniform(0, 1, (32, B3.C, B3.N, B3.N))
    levels = rng.uniform(0, 1, (32, 3))
    rows = np.full(32, BR.H * BR.N + BR.H) + np.arange(32) * B3.N * B3.N

    zb, vb = best.head(best.plan(maps, levels), rows)
    zs, vs = sep0.head(sep0.plan(maps, levels), rows)
    zc, vc = cap0.head(cap0.plan(maps, levels), rows)
    pib = np.array([BR.softmax(z) for z in zb])
    pis = np.array([BR.softmax(z) for z in zs])
    pic = np.array([BR.softmax(z) for z in zc])
    pi_err = max(float(np.abs(pib - pis).max()), float(np.abs(pib - pic).max()))
    v_err = max(float(np.abs(vb - vs).max()), float(np.abs(vb - vc).max()))
    check("1 0k equivalence: SEP-HEAD and CAPACITY-CTRL match BEST pi_0 and V_0",
          pi_err < 1e-12 and v_err < 1e-12, f"pi diff {pi_err:.2e}, V diff {v_err:.2e}")

    # 2. FREE matches CX3's ADAPT side-by-side
    import crafter
    na, nb = cx3.brain("BEST", 1), v211.build_net("FREE", 1)
    La, Lb = cx3.Learner(na), cx3.Learner(nb)

    class Twin(cx2.LearnPlayer):
        def choose(self, m, info):
            lev = BR.levels(info["inventory"], m)
            za, va = na.head(na.plan(m[None], lev[None]), np.array([BR.H * BR.N + BR.H]))
            zb, vb = nb.head(nb.plan(m[None], lev[None]), np.array([BR.H * BR.N + BR.H]))
            a = int(self.rng.choice(5, p=BR.softmax(za[0])))
            La.decide(m, lev, a, float(va[0]))
            Lb.decide(m, lev, a, float(vb[0]))
            return a

    total, life, same = 0, 0, True
    while total < 1500:
        life += 1
        s = cx3.ADAPT_BASE + 10_000 + life
        env = crafter.Env(seed=s)
        pl = Twin(na, np.random.default_rng(s), "learn")
        env.reset()
        pl.reset()
        info, done, n = v211.P.first_info(env), False, 0
        while not done:
            act = pl.act(env, info)
            _, _, done, info = env.step(act)
            pl.after(env)
            n += 1
        La.end_life(info, n < env._length)
        Lb.end_life(info, n < env._length)
        total += n
        same &= all(np.array_equal(na.p[k], nb.p[k]) for k in na.p)
    check("2 FREE = CX3 ADAPT: identical weights after every life",
          same and La.updates == Lb.updates and La.updates > 0, f"{life} lives, {La.updates} updates")

    # 3. SEP-HEAD keeps planner (228) + home head (8) bit-identical while adapting Crafter head
    sep = v211.build_net("SEP-HEAD", 1)
    Lsep = cx3.Learner(sep)
    run_steps(sep, Lsep, steps=1500)
    frozen_keys = ("W0", "br", "Ws", "Wf", "Wc", "Wp", "bp", "g", "lb", "bo", "wv", "bv")
    frozen_ok = all(np.array_equal(sep.p[k], best.p[k]) for k in frozen_keys)
    crafter_moved = any(np.abs(sep.p[k] - sep0.p[k]).max() > 0 for k in ("Wr", "br_a", "wc_l", "wv_c", "bv_c"))
    check("3 SEP-HEAD: planner + home head frozen bit-identical, Crafter head adapts",
          frozen_ok and crafter_moved and Lsep.updates > 0, f"updates {Lsep.updates}")

    # 4. CAPACITY-CTRL updates both planner and expanded head
    cap = v211.build_net("CAPACITY-CTRL", 1)
    Lcap = cx3.Learner(cap)
    run_steps(cap, Lcap, steps=1500)
    planner_moved = any(np.abs(cap.p[k] - best.p[k]).max() > 0 for k in ("W0", "Wp", "g"))
    head_moved = any(np.abs(cap.p[k] - cap0.p[k]).max() > 0 for k in ("Wr", "br_a", "wc_l"))
    check("4 CAPACITY-CTRL: both planner and expanded head update",
          planner_moved and head_moved and Lcap.updates > 0, f"updates {Lcap.updates}")

    # 5. Finite-difference gradient check for RoomMoveVIN (capacity_ctrl)
    g_net = v211.build_net("CAPACITY-CTRL", 1)
    g_net.p["Wr"] = rng.normal(0, 0.1, (5, 9))
    g_net.p["wc_l"] = rng.normal(0, 0.1, 9)
    m_fd = rng.uniform(0, 1, (4, B3.C, B3.N, B3.N))
    l_fd = rng.uniform(0, 1, (4, 3))
    r_fd = np.arange(4) * B3.N * B3.N + (BR.H * B3.N + BR.H)
    dl = rng.normal(0, 1, (4, 5))
    dv = rng.normal(0, 1, 4)
    fw = g_net.plan(m_fd, l_fd)
    g_an = g_net.backprop(fw, r_fd, dl, dv)
    eps = 1e-6
    max_fd_err = 0.0
    for k, idx in [("Wr", (2, 7)), ("br_a", (3,)), ("wc_l", (6,)), ("wv_c", (0,)), ("bv_c", (0,)),
                   ("lb", (0,)), ("bo", (1,)), ("W0", (0, 2, 1, 1)), ("Wp", (0, 0, 1, 1)), ("g", (0,))]:
        orig = float(g_net.p[k][idx])
        g_net.p[k][idx] = orig + eps
        zp, vp = g_net.head(g_net.plan(m_fd, l_fd), r_fd)
        lp = float((dl * zp).sum() + (dv * vp).sum())
        g_net.p[k][idx] = orig - eps
        zm, vm = g_net.head(g_net.plan(m_fd, l_fd), r_fd)
        lm = float((dl * zm).sum() + (dv * vm).sum())
        g_net.p[k][idx] = orig
        fd = (lp - lm) / (2 * eps)
        err = abs(fd - float(g_an[k][idx]))
        max_fd_err = max(max_fd_err, err)
    check("5 Finite-difference check on RoomMoveVIN.backprop", max_fd_err < 1e-6, f"max err {max_fd_err:.2e}")

    # 6. Home routing: SEP-HEAD uses home head (= BEST), FROZEN-SHARED uses Crafter head (!= BEST)
    ckpt_path = scr / "SEP-HEAD_1_250k.npz"
    np.savez(ckpt_path, **sep.p)
    old_src = dict(v211_home.cx3_home.SRC)
    v211_home.cx3_home.SRC["SEP-HEAD"] = ckpt_path
    v211_home.cx3_home.SRC["FROZEN-SHARED"] = ckpt_path
    try:
        n_home = v211_home.load_v211("SEP-HEAD", 1)
        n_fsh = v211_home.load_v211("FROZEN-SHARED", 1)
    finally:
        v211_home.cx3_home.SRC.update(old_src)
    zh, vh = n_home.head(n_home.plan(maps, levels), rows)
    zf, vf = n_fsh.head(n_fsh.plan(maps, levels), rows)
    home_same = float(np.abs(zh - zb).max()) < 1e-12 and float(np.abs(vh - vb).max()) < 1e-12
    fsh_diff = float(np.abs(zf - zb).max()) > 1e-4 or float(np.abs(vf - vb).max()) > 1e-4
    check("6 Home routing: SEP-HEAD = BEST, FROZEN-SHARED != BEST on same checkpoint",
          home_same and fsh_diff, f"home diff {np.abs(zh - zb).max():.2e}, fsh diff {np.abs(zf - zb).max():.2e}")

    shutil.rmtree(scr, ignore_errors=True)
    print(f"\nAll: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")
    sys.exit(0 if all(RES) else 1)


if __name__ == "__main__":
    main()
