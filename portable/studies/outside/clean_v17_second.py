"""Independent blind second count for v17 (written before any life ran).
Zero imports from clean_v17.py, rivals.py, or insects.py.
  python clean_v17_second.py cifar <output_root> <''|self|blind> <clean_way>
  python clean_v17_second.py insects <output_dir> <csv_path> <clean_way>
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

PLANS = {"turned": "HAHAHA", "many": "HABHCABCHA"}
CIFAR_SEEDS = list(range(500, 508))
INSECTS_SEEDS = list(range(1300, 1308))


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
    return whole, back, new, len(d["caught"]), d.get("reloads", 0), d.get("sec", 0.0)


def count_cifar(root, eyes, clean_way):
    folder = Path(root) / ("outside_cifar" + (f"_{eyes}" if eyes else ""))
    ways = ["long", "swapfair", "swapfair_long", "catch1k", "res1k", "allres1k", "recent_best", "recent_plain"]
    if clean_way != "none":
        ways += [clean_way, "swapfair_clean"]

    res = {}
    for w, plan in PLANS.items():
        print(f"\n=== SECOND COUNT: {eyes or 'named'} | {w} ===")
        res[w] = {}
        for way in ways:
            rows = [cifar_metrics(folder / w / way / f"{s}.json", plan) for s in CIFAR_SEEDS]
            arr = np.array(rows)
            res[w][way] = arr
            print(
                f"  {way:14s}: whole {arr[:,0].mean():5.2f}  back {arr[:,1].mean():5.2f}  new {arr[:,2].mean():5.2f}"
                f"  signs {arr[:,3].mean():5.1f}  reloads {arr[:,4].mean():4.1f}  sec {arr[:,5].mean():5.1f}"
            )

        pairs = [("long", "swapfair"), ("long", "swapfair_long"), ("res1k", "catch1k"), ("res1k", "allres1k")]
        if clean_way != "none":
            pairs += [(clean_way, "long"), (clean_way, "recent_best"), (clean_way, "recent_plain"), (clean_way, "swapfair_long")]
        for a, b in pairs:
            msg = []
            for idx, lbl in ((0, "whole"), (1, "back"), (2, "new")):
                m, lo, hi = boot99(res[w][a][:, idx] - res[w][b][:, idx], 77 + idx)
                tag = "CLEAR" if lo > 0 else "WORSE" if hi < 0 else "open"
                msg.append(f"{lbl} {m:+.2f} [{lo:+.2f},{hi:+.2f}] {tag}")
            print(f"    {a} - {b:13s}: " + " | ".join(msg))

    line1_ok = all(
        boot99(res[w]["long"][:, idx] - res[w][rv][:, idx], 77 + idx)[2] >= 0
        for w in PLANS for rv in ("swapfair", "swapfair_long") for idx in (0, 1)
    )
    line2_ok = (
        all(boot99(res[w]["res1k"][:, 1] - res[w]["catch1k"][:, 1], 78)[1] > 0 for w in PLANS)
        and all(boot99(res[w]["res1k"][:, idx] - res[w]["allres1k"][:, idx], 77 + idx)[1] > 0 for w in PLANS for idx in (0, 1))
    )
    print(f"\nLine 1 (long not clearly worse than fair swap): {line1_ok}")
    print(f"Line 2 (res1k beats catch1k on return & beats allres1k): {line2_ok}")
    if clean_way != "none":
        line3_new = all(boot99(res[w][clean_way][:, 2] - res[w]["long"][:, 2], 79)[1] > 0 for w in PLANS)
        line3_back_many = boot99(res["many"][clean_way][:, 1] - res["many"]["long"][:, 1], 78)[1] > 0
        line3_safe = all(boot99(res[w][clean_way][:, idx] - res[w]["long"][:, idx], 77 + idx)[2] >= 0 for w in PLANS for idx in (0, 1))
        print(f"Line 3 ({clean_way} beats long): {(line3_new or line3_back_many) and line3_safe}")


def count_insects(out_dir, csv_path, clean_way):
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

    ways = ("long", clean_way, f"{clean_way}_res2k", "all", "plain", "recent")
    V, secs = {}, {}
    for w in ways:
        V[w] = np.array([np.load(folder / w / f"{s}.npz")["right"] for s in INSECTS_SEEDS], dtype=float) * 100.0
        secs[w] = float(np.mean([float(np.load(folder / w / f"{s}.npz")["sec"]) for s in INSECTS_SEEDS]))

    fast_w = f"{clean_way}_res2k"
    speedup = secs["long"] / max(secs[fast_w], 1e-6)
    print(f"Mean seconds: { {k: round(v, 1) for k, v in secs.items()} } | speedup: {speedup:.1f}x")

    start, turn, block = 2000, 26568, 2000
    at = np.arange(n)
    ok_map = {}
    for view, may in (("all", np.ones(n, bool)), ("no_long_rows", ~long_row)):
        parts = {"whole": may & (at >= start), "new": may & (at >= start) & (at < turn), "known": may & (at >= turn)}
        print(f"\n=== SECOND COUNT INSECTS ({view}) ===")
        for k, m in parts.items():
            print(f"  {k:6s}: " + "  ".join(f"{w}={V[w][:, m].mean():.2f}" for w in ways))
        for b in ("long", "all", "plain", "recent"):
            out = []
            for k in ("whole", "new", "known"):
                m = parts[k]
                D = V[fast_w] - V[b]
                nets = D[:, m].mean(1)
                blk = at // block
                blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                m1, a1, b1 = boot99(nets, 77)
                _, a2, b2 = boot99(blocks, 78)
                tag = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                ok_map[(view, b, k)] = (a1, b1, a2, b2)
                out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {tag}")
            print(f"    {fast_w} - {b:6s}: " + " | ".join(out))

    l4 = (
        speedup >= 5.0
        and ok_map[("all", "plain", "whole")][0] > 0 and ok_map[("all", "plain", "whole")][2] > 0
        and ok_map[("all", "all", "whole")][0] > 0 and ok_map[("all", "all", "whole")][2] > 0
        and not (ok_map[("all", "recent", "whole")][1] < 0 and ok_map[("all", "recent", "whole")][3] < 0)
        and not (ok_map[("all", "recent", "known")][1] < 0 and ok_map[("all", "recent", "known")][3] < 0)
    )
    print(f"\nLine 4 (fast bounded clean matches recent at >=5x speed): {l4}")


if __name__ == "__main__":
    if sys.argv[1] == "cifar":
        count_cifar(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        count_insects(sys.argv[2], sys.argv[3], sys.argv[4])
