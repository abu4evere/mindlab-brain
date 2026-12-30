"""Independent blind second count for v18 (written before any life ran).
Zero imports from context_v18.py, clean_v17.py, or rivals.py.
  python context_v18_second.py cifar <output_root> <''|self|blind> <ways_csv>
  python context_v18_second.py insects <output_dir> <csv_path> <ways_csv>
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

PLANS = {"turned": "HAHAHA", "many": "HABHCABCHA"}
CIFAR_SEEDS = list(range(600, 608))
INSECTS_SEEDS = list(range(1400, 1408))


def boot99(diffs, seed):
    rng = np.random.default_rng(seed)
    v = np.asarray(diffs, dtype=float)
    draws = rng.integers(0, len(v), size=(20_000, len(v)))
    means = np.sort(v[draws].mean(axis=1))
    return float(v.mean()), float(means[100]), float(means[-101])


def cifar_metrics(path, plan):
    d = json.loads(Path(path).read_text())
    r = np.asarray(d["right"], dtype=float)
    ends = [0] + [int(x) // 10 for x in d["ends"]]
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    whole = float(r[ends[1]:].mean())
    back = float(np.mean([r[ends[p] + 1:ends[p] + 11].mean() for p in known]))
    new = float(np.mean([r[ends[p] + 1:ends[p] + 11].mean() for p in fresh]))
    pr = len(d.get("promotions", d.get("caught", [])))
    return whole, back, new, pr, d.get("sec", 0.0)


def count_cifar(root, eyes, ways_csv):
    folder = Path(root) / ("outside_cifar" + (f"_{eyes}" if eyes else ""))
    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    cands = [w for w in ways if w in ("bank", "lora", "heads")]
    rivals = [w for w in ways if w not in cands]

    res = {}
    for w, plan in PLANS.items():
        print(f"\n=== SECOND COUNT v18: {eyes or 'named'} | {w} ===")
        res[w] = {}
        for way in ways:
            arr = np.array([cifar_metrics(folder / w / way / f"{s}.json", plan) for s in CIFAR_SEEDS])
            res[w][way] = arr
            print(f"  {way:14s}: whole {arr[:,0].mean():5.2f}  back {arr[:,1].mean():5.2f}  new {arr[:,2].mean():5.2f}  prom/sgn {arr[:,3].mean():5.1f}  sec {arr[:,4].mean():5.1f}")
        for cand in cands:
            for rv in rivals:
                msg = []
                for idx, lbl in ((0, "whole"), (1, "back"), (2, "new")):
                    m, lo, hi = boot99(res[w][cand][:, idx] - res[w][rv][:, idx], 81 + idx)
                    tag = "CLEAR" if lo > 0 else "WORSE" if hi < 0 else "open"
                    msg.append(f"{lbl} {m:+.2f} [{lo:+.2f},{hi:+.2f}] {tag}")
                print(f"    {cand} - {rv:13s}: " + " | ".join(msg))
        if "lora" in ways and "bank" in ways:
            msg = []
            for idx, lbl in ((0, "whole"), (1, "back"), (2, "new")):
                m, lo, hi = boot99(res[w]["lora"][:, idx] - res[w]["bank"][:, idx], 81 + idx)
                msg.append(f"{lbl} {m:+.2f} [{lo:+.2f},{hi:+.2f}]")
            print(f"    lora - bank         : " + " | ".join(msg))

    for cand in cands:
        if "long" in res["turned"]:
            l1 = all(boot99(res[w][cand][:, idx] - res[w]["long"][:, idx], 81 + idx)[1] > 0 for w in PLANS for idx in (0, 1, 2))
            print(f"Line 1 ({cand} beats long everywhere): {l1}")
        if all(rv in res["turned"] for rv in ("swapfair", "swapfair_long", "recent_best")):
            l2 = (
                all(boot99(res[w][cand][:, idx] - res[w][rv][:, idx], 81 + idx)[1] > 0 for w in PLANS for rv in ("swapfair", "swapfair_long", "recent_best") for idx in (0, 1))
                and all(boot99(res[w][cand][:, 2] - res[w]["recent_best"][:, 2], 83)[2] >= 0 for w in PLANS)
            )
            print(f"Line 2 ({cand} beats swapfair/swapfair_long/recent_best): {l2}")
    if "lora" in ways and "bank" in ways:
        l3 = all(boot99(res[w]["lora"][:, idx] - res[w]["bank"][:, idx], 81 + idx)[1] >= -1.0 for w in PLANS for idx in (0, 1))
        print(f"Line 3 (lora within 1.0 of bank): {l3}")


def count_insects(out_dir, csv_path, ways_csv):
    folder = Path(out_dir) / "incremental_reoccurring_balanced"
    with open(csv_path, newline="") as f:
        labels = [float(row[-1]) for row in csv.reader(f)]
    n = len(labels)
    long_row = np.zeros(n, dtype=bool)
    i = 0
    while i < n:
        j = i
        while j < n and labels[j] == labels[i]:
            j += 1
        if j - i >= 20:
            long_row[i:j] = True
        i = j

    ways = [w.strip() for w in ways_csv.split(",") if w.strip()]
    V, secs, proms = {}, {}, {}
    for w in ways:
        V[w] = np.array([np.load(folder / w / f"{s}.npz")["right"] for s in INSECTS_SEEDS], dtype=float) * 100.0
        secs[w] = float(np.mean([float(np.load(folder / w / f"{s}.npz")["sec"]) for s in INSECTS_SEEDS]))
        proms[w] = float(np.mean([len(np.load(folder / w / f"{s}.npz")["promotions"]) for s in INSECTS_SEEDS]))
    print("Mean sec:", {k: round(v, 1) for k, v in secs.items()}, "| mean prom/signs:", {k: round(v, 1) for k, v in proms.items()})

    start, turn, block = 2000, 26568, 2000
    at = np.arange(n)
    cands = [w for w in ways if w in ("bank", "lora", "heads")]
    ok_map = {}
    for view, may in (("all", np.ones(n, bool)), ("no_long_rows", ~long_row)):
        parts = {"whole": may & (at >= start), "new": may & (at >= start) & (at < turn), "known": may & (at >= turn)}
        print(f"\n=== SECOND COUNT v18 INSECTS ({view}) ===")
        for k, m in parts.items():
            print(f"  {k:6s}: " + "  ".join(f"{w}={V[w][:, m].mean():.2f}" for w in ways))
        for cand in cands:
            for b in [w for w in ("long", "plain", "recent") if w in ways]:
                out = []
                for k in ("whole", "new", "known"):
                    m = parts[k]
                    D = V[cand] - V[b]
                    nets = D[:, m].mean(1)
                    blk = at // block
                    blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                    m1, a1, b1 = boot99(nets, 81)
                    _, a2, b2 = boot99(blocks, 82)
                    tag = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                    ok_map[(view, cand, b, k)] = (a1, b1, a2, b2)
                    out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {tag}")
                print(f"    {cand} - {b:6s}: " + " | ".join(out))

    if "long" in secs and "plain" in ways and "recent" in ways:
        for cand in cands:
            sp = secs["long"] / max(secs[cand], 1e-6)
            l4 = (
                sp >= 5.0
                and ok_map[("all", cand, "plain", "whole")][0] > 0 and ok_map[("all", cand, "plain", "whole")][2] > 0
                and ok_map[("all", cand, "long", "whole")][0] > 0 and ok_map[("all", cand, "long", "whole")][2] > 0
                and not (ok_map[("all", cand, "recent", "whole")][1] < 0 and ok_map[("all", cand, "recent", "whole")][3] < 0)
                and not (ok_map[("all", cand, "recent", "known")][1] < 0 and ok_map[("all", cand, "recent", "known")][3] < 0)
            )
            print(f"Line 4 ({cand}: {sp:.1f}x faster than long, beats plain/long, not worse than recent): {l4}")


if __name__ == "__main__":
    if sys.argv[1] == "cifar":
        count_cifar(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        count_insects(sys.argv[2], sys.argv[3], sys.argv[4])
