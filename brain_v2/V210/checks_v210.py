"""V2-10 checks before data.  exam_crafter/.venv python checks_v210.py  (needs output/bank_home_1.npz; scratch output)"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
import v210  # noqa: E402
from v210 import B3, BR, cx2, cx3  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def fresh(code):
    out = subprocess.run([sys.executable, "-c", code], cwd=str(HERE), capture_output=True, text=True)
    if out.returncode:
        print(out.stderr[-2000:])
    return out.stdout.strip().splitlines()[-1]


def main():
    scr = HERE / "output_checks"
    shutil.rmtree(scr, ignore_errors=True)
    scr.mkdir()
    # 1. FREE's learner = CX3's learner: both learn side by side from the same Crafter lives (one process, so Crafter's
    #    own non-repeatability, CX3 A1.3, cannot enter); their two brains must stay identical, update for update
    import crafter
    na, nb = cx3.brain("BEST", 1), cx3.brain("BEST", 1)
    La, Lb = cx3.Learner(na), v210.Learner(nb, "FREE", 1)

    class Twin(cx2.LearnPlayer):
        def choose(self, m, info):
            lev = BR.levels(info["inventory"], m)
            za, va = na.head(na.plan(m[None], lev[None]), np.array([BR.H * BR.N + BR.H]))
            zb, vb = nb.head(nb.plan(m[None], lev[None]), np.array([BR.H * BR.N + BR.H]))
            a = int(self.rng.choice(5, p=BR.softmax(za[0])))
            La.decide(m, lev, a, float(va[0]))
            Lb.decide(m, lev, a, float(vb[0]), BR.softmax(zb[0]))
            return a
    total, life, same = 0, 0, True
    while total < 3000:
        life += 1
        s = cx3.ADAPT_BASE + 10_000 + life
        env = crafter.Env(seed=s)
        pl = Twin(na, np.random.default_rng(s), "learn")
        env.reset()
        pl.reset()
        info, done, n = v210.P.first_info(env), False, 0
        while not done:
            act = pl.act(env, info)
            _, _, done, info = env.step(act)
            pl.after(env)
            n += 1
        La.end_life(info, n < env._length)
        Lb.end_life(info, n < env._length)
        total += n
        same &= all(np.array_equal(na.p[k], nb.p[k]) for k in na.p)
    check("1 FREE's learner = CX3's learner: identical brains after every life (3,000 steps, side by side)",
          same and La.updates == Lb.updates and La.updates > 0, f"{life} lives, {La.updates} updates")
    # 2. V-trace with mu = pi reduces to the brain's own A2C gradient on n-step returns
    net = cx3.brain("BEST", 1)
    bank = v210.HomeBank(1)
    rng = np.random.default_rng(1)
    seg, boot = bank.sample(rng)
    while boot is None:
        seg, boot = bank.sample(rng)
    T = len(seg["acts"])
    fw = net.plan(np.asarray(seg["maps"]), np.asarray(seg["levels"], float))
    rows = np.arange(T) * B3.N * B3.N + np.array([int(c[1]) * B3.N + int(c[0]) for c in seg["cells"]])
    z, _ = net.head(fw, rows)
    seg_on = dict(seg, mu=np.array([BR.softmax(z[t]) for t in range(T)]))
    g1, d1 = v210.segment_grads(net, seg_on, boot)
    fb = net.plan(np.asarray(boot[0])[None], np.asarray(boot[1], float)[None])
    G = float(net.head(fb, np.array([int(boot[2][1]) * B3.N + int(boot[2][0])]))[1][0])
    rets = []
    for r in reversed(list(seg["rews"])):
        G = r + B3.GAMMA * G
        rets.append(G)
    g2 = v210.a2c_grads(net, seg["maps"], seg["levels"], [tuple(int(x) for x in c) for c in seg["cells"]],
                        list(seg["acts"]), rets[::-1])
    err = max(float(np.abs(g1[k] - g2[k]).max()) for k in g1)
    check("2 V-trace with mu = pi equals the A2C gradient on bootstrapped returns", err < 1e-9 and d1["rho"] == 1.0,
          f"max diff {err:.2e}, T {T}")
    # 3. critic only: no actor-head gradient
    g3, _ = v210.segment_grads(net, seg, boot, critic_only=True)
    check("3 CRITIC-REPLAY: the actor head gets no gradient, the critic does",
          not g3["lb"].any() and not g3["bo"].any() and g3["wv"].any())
    # 4. the home bank: BEST's probabilities as recorded = the Crafter-side brain's, lives whole, lands disjoint
    d = bank.d
    idx = np.random.default_rng(0).choice(bank.n, 200, replace=False)
    mx = 0.0
    for i in idx:
        c = d["cells"][i]
        p = BR.softmax(net.head(net.plan(d["maps"][i][None], d["levels"][i][None]),
                                np.array([int(c[1]) * B3.N + int(c[0])]))[0][0])
        mx = max(mx, float(np.abs(p - d["mu"][i]).max()))
    ends = np.flatnonzero(d["done"])
    whole = ends[-1] == bank.n - 1 and all(d["life"][e] != d["life"][e + 1] for e in ends[:-1])
    meta = json.loads((HERE / "output" / "bank_home_1.json").read_text())
    lands_ok = all(x["land"] >= 87_000_000 for x in meta["lives"])
    check("4 home bank: mu = the brain's probabilities (Mind Lab = Crafter side), whole lives, >= 20,000, lands disjoint",
          mx < 1e-9 and whole and bank.n >= 20_000 and lands_ok, f"max diff {mx:.1e}, {bank.n} decisions")
    # 5. home segments: contiguous, one life, <= 64, boot None only at a life's end
    ok, seg_ok = True, True
    for _ in range(300):
        i = int(rng.integers(bank.n))
        sub = v210.HomeBank.__new__(v210.HomeBank)
        sub.d, sub.n = d, bank.n
        r1 = np.random.default_rng(i)
        s, bt = sub.sample(r1)
        j = int(np.random.default_rng(i).integers(bank.n))
        n = len(s["acts"])
        lives = d["life"][j:j + n]
        seg_ok &= len(set(lives.tolist())) == 1 and np.array_equal(s["acts"], d["acts"][j:j + n])
        seg_ok &= (bt is None) == bool(d["done"][j + n - 1])
        ok &= 1 <= n <= 64
    check("5 home segments: contiguous, within one life, the tail 0 exactly at a life's end", ok and seg_ok)
    # 6. the Crafter bank: first in first out, segments within one life, replay starts at 640
    keep = v210.CAP
    v210.CAP = 100
    cb = v210.CrafterBank()
    for t in range(250):
        cb.add(np.full((5, BR.N, BR.N), t, float), np.zeros(3), (7, 7), t % 5, np.full(5, 0.2), float(t),
               t % 37 == 36, t // 37)
    order = [int(cb.at(j)[5]) for j in range(len(cb))]
    fifo = order == list(range(150, 250))
    within = True
    for _ in range(200):
        s, bt = cb.sample(rng)
        rs = [int(x) for x in s["rews"]]
        within &= rs == list(range(rs[0], rs[0] + len(rs))) and len({r // 37 for r in rs}) == 1
    v210.CAP = keep
    check("6 the Crafter bank keeps the last CAP decisions in order; segments stay within one life", fifo and within)
    # 7. short runs of every replay arm learn and log; learning rate 0 leaves REPLAY-IS = BEST
    v210.OUT = scr / "v210"
    lr = B3.LR
    B3.LR = 0.0
    v210.adapt("REPLAY-IS", 1, 2000)
    B3.LR = lr
    z0 = np.load(scr / "v210" / "REPLAY-IS_1_final.npz")
    same = all(np.array_equal(z0[k], net.p[k]) for k in net.p)
    logs = {}
    for arm in ("REPLAY-IS", "CRITIC-REPLAY", "CRAFTER-REPLAY"):
        v210.START = 64 if arm == "CRAFTER-REPLAY" else 640
        v210.adapt(arm, 1, 3000)
        logs[arm] = json.loads((scr / "v210" / f"{arm}_1_log.json").read_text())
    v210.START = 640
    good = all(lg["replays"] > 0 and lg["replay"]["rho"] is not None for lg in logs.values())
    check("7 learning rate 0: REPLAY-IS stays BEST; each replay arm replays and logs its diagnostics", same and good,
          {k: (v["replays"], round(v["replay"]["rho"], 3)) for k, v in logs.items()})
    # 8. eval of BEST at 0k writes lives
    keep_e = cx3.EVAL_SEEDS
    cx3.EVAL_SEEDS = range(300001, 300003)
    v210.evaluate("BEST", 1, 0)
    cx3.EVAL_SEEDS = keep_e
    ev = [json.loads(x) for x in open(scr / "v210" / "eval_BEST_1_0.jsonl")]
    check("8 eval writes lives", len(ev) == 2)
    shutil.rmtree(scr, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
