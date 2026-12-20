"""V2-35's gates before any training (questions.md, "Gates"; each a stop-and-redraft rule).
    python gates_v235.py L           -> output/gates/pilot_L{L}.json for every L, then output/gates/L.json
    python gates_v235.py detect      -> output/gates/detect.json   (needs L.json)
Pilot lands only (V2-15's 999101-150); the eye-matched scripts act through the same eye, colour memory and body as Bob.
FROZEN's pilot lives use brains 1-4 (amendment A2).
"""
from __future__ import annotations

import ctypes
import json
import sys

import numpy as np

import v235
from v235 import W, R3, lib, OUT, v215

L_LIST = (150, 165, 180, 195, 210)
LANDS = list(v215.PILOT_LANDS)
PILOT_BRAINS = (1, 2, 3, 4)


def script_life(ls, fill):
    """One life of an eye-matched script: survived both winters, energy at each winter's onset."""
    tr = v235.trainer(v235.clean_net(1, "FROZEN"), "FROZEN", np.random.default_rng(ls), 1, learn=False)
    pw = W.World(W.make_land(ls), R3.regrowth())
    tr.start(pw)
    wins, L = list(pw.wins), int(pw.L)
    resting = ctypes.c_int(0)
    onset = []
    while True:
        s = tr.state()                    # t, E, F, pos, dead, ...
        t, E, dead = int(s[0]), float(s[1]), bool(s[4])
        if dead or t >= W.LIFE:
            break
        if t + 1 in wins:
            onset.append(E)
        a = lib.tr_script_act(tr.h, int(fill), ctypes.byref(resting))
        tr.step(a)
    s = tr.state()
    t, dead = int(s[0]), bool(s[4])
    survived = (not dead) and t >= max(w0 + L for w0 in wins)
    return {"land": ls, "survived": bool(survived), "t": t, "onset": onset}


def frozen_life(ls, seed):
    net = v235.clean_net(seed, "FROZEN")
    tr = v235.trainer(net, "FROZEN", np.random.default_rng(ls), 1, learn=False)
    pw = W.World(W.make_land(ls), R3.regrowth())
    tr.start(pw)
    m = tr.test_life(False)
    return {"land": ls, "seed": seed, "survived": bool(m["past_last_winter"]), "t": m["lifespan"], "onset": m["onsetE"]}


def pilot(L):
    v235.L_WINTER["L"] = L
    res = {"L": L}
    for who in ("INFORMED", "HUNGRY"):
        lives = []
        for ls in LANDS:
            v235.configure(1, "W")
            lives.append(script_life(ls, who == "INFORMED"))
        res[who] = lives
    lives = []
    for seed in PILOT_BRAINS:
        for ls in LANDS:
            v235.configure(seed, "W")
            lives.append(frozen_life(ls, seed))
    res["FROZEN"] = lives
    summ = {k: float(np.mean([x["survived"] for x in res[k]])) for k in ("INFORMED", "HUNGRY", "FROZEN")}
    first = {k: float(np.mean([x["onset"][0] for x in res[k] if x["onset"]])) for k in ("INFORMED", "HUNGRY")}
    res["summary"] = {"survival": summ, "first_onset": first}
    (OUT / "gates" / f"pilot_L{L}.json").write_text(json.dumps(res))
    print(L, json.dumps(res["summary"]), flush=True)
    return summ, first


def choose_L():
    (OUT / "gates").mkdir(parents=True, exist_ok=True)
    rows = {}
    for L in L_LIST:
        rows[L] = pilot(L)
    chosen = None
    for L in L_LIST:
        s, f = rows[L]
        if s["INFORMED"] >= 0.90 and s["HUNGRY"] <= 0.50 and s["FROZEN"] <= 0.50:
            chosen = L
            break
    out = {"rule": "smallest L with INFORMED >= 0.90, HUNGRY <= 0.50, FROZEN <= 0.50", "L": chosen,
           "rows": {str(L): {"survival": rows[L][0], "first_onset": rows[L][1]} for L in L_LIST}}
    if chosen is not None:
        f = rows[chosen][1]
        out["overeat"] = {"informed_minus_hungry": f["INFORMED"] - f["HUNGRY"],
                          "pass": f["INFORMED"] - f["HUNGRY"] >= 15.0}
    out["pass"] = chosen is not None and out["overeat"]["pass"]
    (OUT / "gates" / "L.json").write_text(json.dumps(out, indent=1))
    print("L gate", json.dumps(out), flush=True)


# ---------------------------------------------------------------- detectability
def trace(seed, ls, dark=1):
    net = v235.clean_net(seed, "FROZEN")
    tr = v235.trainer(net, "FROZEN", np.random.default_rng(ls), 1, learn=False)
    if not dark:
        lib.tr_set_v235(tr.h, 1, 1, 0, 0, 0.97)
    pw = W.World(W.make_land(ls), R3.regrowth())
    tr.start(pw)
    nx = tr.nx
    X = np.zeros((W.LIFE + 1) * nx)
    sea, win = np.zeros(W.LIFE + 1), np.zeros(W.LIFE + 1, np.int32)
    n = lib.tr_trace_life(tr.h, X.ctypes.data, sea.ctypes.data, win.ctypes.data, W.LIFE + 1)
    return X[:n * nx].reshape(n, nx), sea[:n], win[:n]


def auroc(score, y):
    order = np.argsort(score)
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def logistic(X, y, lr=0.5, iters=400, l2=1e-3):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    w = np.zeros(Z.shape[1])
    b = 0.0
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-(Z @ w + b)))
        g = p - y
        w -= lr * (Z.T @ g / len(y) + l2 * w)
        b -= lr * g.mean()
    return lambda Xn: ((Xn - mu) / sd) @ w + b


def cv_auroc(rows, cols, folds=5):
    lands = sorted({r[0] for r in rows})
    scores, ys = [], []
    for k in range(folds):
        test_l = set(lands[k::folds])
        tr_ = [r for r in rows if r[0] not in test_l]
        te_ = [r for r in rows if r[0] in test_l]
        Xtr = np.array([r[1][cols] for r in tr_]); ytr = np.array([r[2] for r in tr_], float)
        Xte = np.array([r[1][cols] for r in te_]); yte = np.array([r[2] for r in te_], float)
        f = logistic(Xtr, ytr)
        scores.append(f(Xte)); ys.append(yte)
    return auroc(np.concatenate(scores), np.concatenate(ys).astype(int))


def detect():
    v235.L_WINTER["L"] = json.loads((OUT / "gates" / "L.json").read_text())["L"]
    out = {}
    for dark in (1, 0):
        rows = []
        for seed in PILOT_BRAINS:
            for ls in LANDS:
                v235.configure(seed, "W")
                X, sea, win = trace(seed, ls, dark)
                for i in range(len(sea)):
                    if sea[i] > 0.5:
                        rows.append((ls, X[i], 1))
                    elif sea[i] == 0 and not win[i]:
                        rows.append((ls, X[i], 0))
        nx = rows[0][1].shape[0]
        full = list(range(1, nx))                          # every input but the constant
        body = [1, 2, 3, 4] + [7 + 6 * i + j for i in range(len(v235.TAUS)) for j in range(4)]
        out["dark" if dark else "no_dark"] = {"full": cv_auroc(rows, full), "body_only": cv_auroc(rows, body),
                                              "n_late_autumn": int(sum(r[2] for r in rows)),
                                              "n_summer": int(sum(1 - r[2] for r in rows))}
        print(dark, json.dumps(out["dark" if dark else "no_dark"]), flush=True)
    out["pass"] = out["dark"]["full"] >= 0.70
    (OUT / "gates" / "detect.json").write_text(json.dumps(out, indent=1))
    print("detect gate", json.dumps(out), flush=True)


if __name__ == "__main__":
    {"L": choose_L, "detect": detect}[sys.argv[1]]()
