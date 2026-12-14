"""V2-24 blind recompute, written from scratch from recompute_prompt.md only.

Does not read analyse_v224.py, analysis.json or findings. Raw JSONL only.
"""
import json
import os
import numpy as np

HERE = "D:/mindlab/brain_v2/V224"
TEST = HERE + "/output/test"
BOB = "D:/mindlab/brain_v2/V223/output/test"

BRAINS = ["GRU-HOME-0.97", "GRU-HOME-0.995", "GRU-0.97-W@1M", "GRU-0.995-W@1M",
          "GRU-0.97-U@1M", "GRU-0.995-U@1M", "GRU-MEM-HURTS@1M", "PPO-HOME", "PPO-LSTM-W@1M"]
CONDS = ["W", "U", "AO", "WO"]


def load(path):
    """One life per line keyed by land; a repeated land keeps the last line."""
    if not os.path.exists(path):
        return None
    lives = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            lives[d["land"]] = d
    return list(lives.values())


def share(a, b):
    return a / b if b else 0.0


def seed_stats(lives):
    onset_vals = [v for L in lives for v in L["onsetE"]]
    onset = float(np.mean(onset_vals)) if onset_vals else float("nan")
    past = float(np.mean([L["past_last_winter"] for L in lives]))
    i0 = sum(L["meals_in"][0] for L in lives)
    i1 = sum(L["meals_in"][1] for L in lives)
    o0 = sum(L["meals_out"][0] for L in lives)
    o1 = sum(L["meals_out"][1] for L in lives)
    sig = share(i0, i1) - share(o0, o1)
    return {"onset": onset, "past": past, "sig": sig, "n": len(lives), "n_onset": len(onset_vals)}


def get(cond, brain, seed):
    lives = load(f"{TEST}/{cond}_{brain}_{seed}.jsonl")
    return None if lives is None else seed_stats(lives)


def get_bob(seed):
    lives = load(f"{BOB}/W_ONE_{seed}.jsonl")
    return None if lives is None else seed_stats(lives)


def boot(diffs):
    x = np.asarray(diffs, dtype=float)
    n = len(x)
    rng = np.random.default_rng(0)
    idx = rng.integers(0, n, size=(10000, n))
    means = x[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    p = float(np.mean(means <= 0))
    return float(x.mean()), float(lo), float(hi), p


def paired(a_key, b_key, metric, seeds, label):
    diffs, lifeinfo = [], []
    for s in seeds:
        a = a_key(s)
        b = b_key(s)
        if a is None or b is None:
            print(f"  [missing seed {s} for {label}]")
            continue
        da, db = a[metric], b[metric]
        if np.isnan(da) or np.isnan(db):
            print(f"  [seed {s} has no onset values for {label}; dropped]")
            continue
        diffs.append(da - db)
        lifeinfo.append((a["n"], b["n"]))
    m, lo, hi, p = boot(diffs)
    na = sorted(set(x[0] for x in lifeinfo))
    nb = sorted(set(x[1] for x in lifeinfo))
    print(f"{label}: mean {m:+.3f}  95% [{lo:+.3f}, {hi:+.3f}]  p(<=0) {p:.4f}  "
          f"(seeds n={len(diffs)}; lives/seed A={na} B={nb})")
    return {"mean": m, "lo": lo, "hi": hi, "p": p, "n": len(diffs)}


def main():
    seeds16 = list(range(1, 17))
    seeds8 = list(range(1, 9))

    # per-condition means
    print("=== Per-condition seed means (mean over seeds of per-seed values) ===")
    for brain in BRAINS:
        seeds = seeds8 if brain.startswith("PPO") else seeds16
        for cond in CONDS:
            rows = [get(cond, brain, s) for s in seeds]
            rows = [r for r in rows if r is not None]
            if not rows:
                continue
            on = [r["onset"] for r in rows if not np.isnan(r["onset"])]
            print(f"{cond:>2} {brain:<18} seeds={len(rows):2d} lives/seed={sorted(set(r['n'] for r in rows))} "
                  f"onset={np.mean(on) if on else float('nan'):7.2f} (seeds w/ onset {len(on)}) "
                  f"past={np.mean([r['past'] for r in rows]):.4f} sig={np.mean([r['sig'] for r in rows]):+.4f} "
                  f"onset-values total={sum(r['n_onset'] for r in rows)}")
    brow = [get_bob(s) for s in seeds16]
    brow = [r for r in brow if r is not None]
    print(f" W Bob(V223 ONE)      seeds={len(brow):2d} lives/seed={sorted(set(r['n'] for r in brow))} "
          f"onset={np.mean([r['onset'] for r in brow]):7.2f} past={np.mean([r['past'] for r in brow]):.4f} "
          f"sig={np.mean([r['sig'] for r in brow]):+.4f}")

    print()
    print("=== PRIMARY ===")
    res = {}
    for g in ["0.97", "0.995"]:
        print(f"-- discount {g} --")
        fill = paired(lambda s: get("W", f"GRU-{g}-W@1M", s), lambda s: get("W", f"GRU-HOME-{g}", s),
                      "onset", seeds16, f"fill-up W onset GRU-{g}-W@1M - GRU-HOME-{g}")
        sig = paired(lambda s: get("W", f"GRU-{g}-W@1M", s), lambda s: get("U", f"GRU-{g}-U@1M", s),
                     "sig", seeds16, f"signature W GRU-{g}-W@1M - U GRU-{g}-U@1M")
        res[g] = (fill, sig)

    print()
    print("=== Holm over two discounts (one-sided 0.025) ===")
    pg = {g: max(res[g][0]["p"], res[g][1]["p"]) for g in res}
    order = sorted(pg, key=lambda g: pg[g])
    thresholds = {order[0]: 0.0125, order[1]: 0.025}
    passed_first = pg[order[0]] <= 0.0125
    for g in ["0.97", "0.995"]:
        if g == order[0]:
            holm_ok = passed_first
        else:
            holm_ok = passed_first and pg[g] <= 0.025
        fill_ok = res[g][0]["mean"] >= 10
        print(f"discount {g}: p(per-g)=max(fill p, sig p)={pg[g]:.4f} rank threshold={thresholds[g]} "
              f"Holm pass={holm_ok}; fill-up mean {res[g][0]['mean']:+.3f} >= +10: {fill_ok}; "
              f"PREPARES={holm_ok and fill_ok}")

    print()
    print("=== Bob - GRU W@1M (W condition) ===")
    for g in ["0.97", "0.995"]:
        paired(get_bob, lambda s: get("W", f"GRU-{g}-W@1M", s), "onset", seeds16,
               f"Bob - GRU-{g}-W@1M W onset")
        paired(get_bob, lambda s: get("W", f"GRU-{g}-W@1M", s), "past", seeds16,
               f"Bob - GRU-{g}-W@1M W past")

    print()
    print("=== PPO (seeds 1-8) ===")
    paired(lambda s: get("W", "PPO-LSTM-W@1M", s), lambda s: get("W", "PPO-HOME", s), "onset", seeds8,
           "PPO fill-up W onset PPO-LSTM-W@1M - PPO-HOME")
    paired(lambda s: get("W", "PPO-LSTM-W@1M", s), lambda s: get("W", "PPO-HOME", s), "past", seeds8,
           "PPO past PPO-LSTM-W@1M - PPO-HOME")
    paired(get_bob, lambda s: get("W", "PPO-LSTM-W@1M", s), "onset", seeds8,
           "Bob - PPO-LSTM-W@1M W onset (seeds 1-8)")


if __name__ == "__main__":
    main()
