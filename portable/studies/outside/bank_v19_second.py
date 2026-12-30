"""Blind second count for v19 (design/memory_outside_v19.md). Independent of bank_v19.py.
  python bank_v19_second.py cifar <output_root> <''|self|blind> <winner_way> <ways_csv>
  python bank_v19_second.py insects <output_dir> <csv_path> <winner_way> <ways_csv>
"""
import json
import sys
from pathlib import Path
import numpy as np

PLAN = {"turned": "HAHAHA", "many": "HABHCABCHA"}
SEEDS_CIFAR = list(range(700, 708))
SEEDS_INSECTS = list(range(1500, 1508))
LOOK = 10
START = 2000
TURN = 27700
BLOCK = 2000
BOOT = np.random.default_rng(20261231)


def ci99(d, axis=0):
    n = d.shape[axis]
    idx = BOOT.integers(0, n, (10_000, n))
    if axis == 0:
        s = d[idx].mean(1)
    else:
        s = d[:, idx].mean(2).mean(0)
    lo, hi = np.percentile(s, [0.5, 99.5])
    return float(d.mean()), float(lo), float(hi)


def cifar_metrics(j, world):
    r = np.asarray(j["right"], float)
    e = [0] + [v // LOOK for v in j["ends"]]
    plan = PLAN[world]
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    whole = float(r[e[1]:].mean())
    back = float(np.mean([r[e[p] + 1:e[p] + 11].mean() for p in known]))
    b30 = float(np.mean([r[e[p] + 1:e[p] + 4].mean() for p in known]))
    new = float(np.mean([r[e[p] + 1:e[p] + 11].mean() for p in fresh]))
    end_s = float(np.mean([r[e[p + 1] - 10:e[p + 1]].mean() for p in range(1, len(plan))]))
    return np.array([whole, back, b30, new, end_s])


def check_cifar(root, eye_dir, winner_way, ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    tag = "named" if eye_dir == "" else eye_dir
    sub = "outside_cifar" if eye_dir == "" else f"outside_cifar_{eye_dir}"
    rivals = [w for w in ways if w != winner_way]

    res_by_world = {}
    for world in ("turned", "many"):
        print(f"\n=== SECOND COUNT v19: {tag} | {world} ===")
        M = {}
        for way in ways:
            arr, proms, secs, nlls, gss, fks = [], [], [], [], [], []
            for s in SEEDS_CIFAR:
                j = json.loads((Path(root) / sub / world / way / f"{s}.json").read_text())
                arr.append(cifar_metrics(j, world))
                proms.append(len(j.get("promotions", j.get("caught", []))))
                secs.append(j.get("sec", 0.0))
                nlls.append(j.get("preq_nll", 0.0))
                gss.append(j.get("grad_steps", 0))
                fks.append(j.get("final_k", 1))
            M[way] = np.array(arr)
            v = M[way].mean(0)
            print(
                f"  {way:14s}: whole {v[0]:5.2f}  back {v[1]:5.2f}  b30 {v[2]:5.2f}  new {v[3]:5.2f}  "
                f"nll {np.mean(nlls):.4f}  gs {np.mean(gss):6.0f}  prom {np.mean(proms):4.1f}  k {np.mean(fks):3.1f}  sec {np.mean(secs):5.1f}"
            )
        res_by_world[world] = M
        for rv in rivals:
            parts = []
            for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                m, lo, hi = ci99(M[winner_way][:, idx] - M[rv][:, idx])
                st = "CLEAR" if lo > 0 else "WORSE" if hi < 0 else "open"
                parts.append(f"{lbl} {m:+5.2f} [{lo:+5.2f},{hi:+5.2f}] {st}")
            print(f"    {winner_way} - {rv:12s}: " + " | ".join(parts))

    def c_gt(rv, w, idx):
        return ci99(res_by_world[w][winner_way][:, idx] - res_by_world[w][rv][:, idx])[1] > 0

    def c_not_worse(rv, w, idx):
        return ci99(res_by_world[w][winner_way][:, idx] - res_by_world[w][rv][:, idx])[2] >= 0

    line1 = all(c_gt("long", w, idx) for w in ("turned", "many") for idx in (0, 1, 3))
    line2 = (
        all(c_gt("swapfair", w, idx) for w in ("turned", "many") for idx in (0, 1))
        and all(c_gt("recent_best", w, idx) for w in ("turned", "many") for idx in (0, 1))
        and all(c_not_worse("recent_best", w, 3) for w in ("turned", "many"))
    )
    line3 = (
        all(c_gt("together", w, idx) for w in ("turned", "many") for idx in (0, 1))
        and all(c_not_worse("together", w, 3) for w in ("turned", "many"))
        and all(c_gt("scouts_only", w, idx) for w in ("turned", "many") for idx in (0, 1))
    )
    print(f"Line 1 ({winner_way} beats long on whole, back, new): {line1}")
    print(f"Line 2 ({winner_way} beats swapfair & recent_best): {line2}")
    print(f"Line 3 ({winner_way} beats together & scouts_only): {line3}")


def check_insects(out_dir, csv_path, winner_way, ways_csv):
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    y = np.unique(np.loadtxt(csv_path, delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(Path(out_dir) / w / f"{s}.npz")["right"] for s in SEEDS_INSECTS]) * 100.0 for w in ways}
    S = {w: round(float(np.mean([float(np.load(Path(out_dir) / w / f"{s}.npz")["sec"]) for s in SEEDS_INSECTS])), 1) for w in ways}
    P = {w: round(float(np.mean([len(np.load(Path(out_dir) / w / f"{s}.npz")["promotions"]) for s in SEEDS_INSECTS])), 1) for w in ways}
    K = {w: round(float(np.mean([int(np.load(Path(out_dir) / w / f"{s}.npz")["final_k"]) for s in SEEDS_INSECTS])), 1) for w in ways}
    NLL = {w: round(float(np.mean([float(np.load(Path(out_dir) / w / f"{s}.npz")["preq_nll"]) for s in SEEDS_INSECTS])), 4) for w in ways}
    GS = {w: int(np.mean([int(np.load(Path(out_dir) / w / f"{s}.npz")["grad_steps"]) for s in SEEDS_INSECTS])) for w in ways}
    print(f"\nMean sec: {S} | prom: {P} | final_k: {K}")
    print(f"Mean preq_nll: {NLL} | grad_steps: {GS}")
    at = np.arange(n)
    rivals = [w for w in ways if w != winner_way]
    line4_ok = S["long"] / max(S[winner_way], 1e-6) >= 5.0
    for name, mask in (("all", np.ones(n, bool)), ("no_long_rows", row < 20)):
        parts = {"whole": mask & (at >= START), "new": mask & (at >= START) & (at < TURN), "known": mask & (at >= TURN)}
        print(f"\n=== SECOND COUNT v19 INSECTS ({name}) ===")
        for k, m in parts.items():
            print(f"  {k:6s}: " + "  ".join(f"{w}={V[w][:, m].mean():.2f}" for w in ways))
        for rv in rivals:
            out = []
            for k in ("whole", "new", "known"):
                m = parts[k]
                D = V[winner_way] - V[rv]
                m1, a1, b1 = ci99(D[:, m].mean(1), 0)
                blk = at // BLOCK
                blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                _, a2, b2 = ci99(blocks, 1)
                st = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {st}")
                if name == "all" and k == "whole" and rv in ("plain", "long", "recent"):
                    if not (a1 > 0 and a2 > 0):
                        line4_ok = False
            print(f"    {winner_way} - {rv:12s}: " + " | ".join(out))
    speedup = S["long"] / max(S[winner_way], 1e-6)
    print(f"Line 4 ({winner_way}: {speedup:.1f}x faster than long, CLEAR over plain, long, recent on whole): {line4_ok}")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "cifar":
        check_cifar(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif mode == "insects":
        check_insects(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
