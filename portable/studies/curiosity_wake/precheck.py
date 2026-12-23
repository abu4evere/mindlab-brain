"""Read-only pre-check for the draft "a curiosity that wakes up": do Bob's own prediction errors tell him, soon enough, that
the buttons have new jobs? Uses the saved v1.1 runs (32 seeds, 5 lives, REAL and random presses). Designs only; tests nothing.
Surprise at a step: this error minus what he is used to for this situation and button (running mean, rate 1/20, known after 20
visits), summed over the last W known steps, divided by the root of the summed running variances."""
import json, sys
import numpy as np
P = "D:/mindlab/portable/output/curiosity_v12_check/"
W = int(sys.argv[1]) if len(sys.argv) > 1 else 20


def load(arm, s):
    d = json.load(open(P + f"{arm}_{s}.json")); c = {k: i for i, k in enumerate(d["cols"])}
    r = d["rows"]
    return d, {k: np.array([x[c[k]] for x in r]) for k in ("life", "t", "situation", "a", "e_action", "lp_sig")}


def surprise(x):
    m, v, n, D, V, out = {}, {}, {}, [], [], np.full(len(x["t"]), np.nan)
    for i, (l, s, a, e) in enumerate(zip(x["life"], x["situation"], x["a"], x["e_action"])):
        k = (s, a); n[k] = n.get(k, 0) + 1
        if n[k] > 20:
            D.append(e - m[k]); V.append(v[k])
            if len(D) >= W: out[i] = sum(D[-W:]) / np.sqrt(sum(V[-W:]) + 1e-12)
        if n[k] == 1: m[k], v[k] = e, 0.0
        else:
            r = max(1 / n[k], 0.05); d = e - m[k]; m[k] += r * d; v[k] = (1 - r) * (v[k] + r * d * d)
    return out


if __name__ == "__main__":
    for arm in ("v11-real", "v11-sham"):
        S = [(d, x, surprise(x)) for d, x in (load(arm, s) for s in range(400, 432))]
        print(f"== {arm}, window {W}")
        for q in (2, 3, 4, 5, 6, 8):
            first, fatal, quiet, hit = [], [], [], 0; n = 0
            for d, x, z in S:
                for l in range(5):
                    on = x["life"] == l; t, zz = x["t"][on], z[on]; al = t[np.nan_to_num(zz) > q]
                    if l:
                        n += 1; early = al[al <= 150]; hit += len(early) > 0
                        if len(early): first.append(early[0])
                        if not d["lives"][l]["survived"]: fatal.append(len(early) > 0)
                    late = t > 1500
                    if late.sum() > 500:          # separate alarms (at least 100 steps apart) per 1,000 settled steps
                        k = 0; last = -1e9
                        for u in al[al > 1500]:
                            if u - last >= 100: k += 1; last = u
                        quiet.append(1000 * k / late.sum())
            print(f"  z>{q}: alarm within 150 steps of a change {hit}/{n}, median step {np.median(first) if first else None}; "
                  f"in lives he then lost {sum(fatal)}/{len(fatal)}; false-looking alarms per 1,000 settled steps {np.mean(quiet):.2f}")
        mf = [[x["lp_sig"][x["life"] < l].max() for l in range(1, 5)] for d, x, z in S]
        print("  strongest progress felt before lives 2-5 (mean, min):", np.round(np.mean(mf, 0), 2), np.round(np.min(mf, 0), 2))
        k1 = [len(set(x["situation"][(x["life"] == l) & (x["t"] <= 210)])) for d, x, z in S for l in range(1, 5)]
        k2 = [len(set(zip(x["situation"][(x["life"] == l) & (x["t"] <= 210)], x["a"][(x["life"] == l) & (x["t"] <= 210)]))) for d, x, z in S for l in range(1, 5)]
        print(f"  first 210 steps of lives 2-5: situations visited {np.mean(k1):.1f}, situation-button pairs tried {np.mean(k2):.1f}")
        dead = [(d["seed"], l + 1, d["lives"][l]["steps"]) for d, x, z in S for l in range(5) if not d["lives"][l]["survived"]]
        print("  lost lives:", len(dead), "life 1:", sum(q[1] == 1 for q in dead), "median step", np.median([q[2] for q in dead]) if dead else None)
