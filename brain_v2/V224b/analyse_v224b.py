"""V2-24b analysis (frozen before data; questions.md, V224b-frozen).

Per seed, pooled over its 50 test lives (as V2-24): onset energy = the mean of all "onsetE"; past = the mean of
"past_last_winter"; signature = i0/i1 - o0/o1 from the summed "meals_in" / "meals_out" (a zero denominator counts 0).
Paired by seed; percentile bootstrap over seeds (10,000 resamples, numpy default_rng(0)); p = share of resampled
means <= 0.

Primary (the default arm, gamma 0.99, seeds 1-8): fill-up = W onset of LIB-0.99-W@1M minus W onset of LIB-0.99-HOME;
signature = W signature of LIB-0.99-W@1M minus U signature of LIB-0.99-U@1M. "The library agent prepares" only if both
p <= 0.025 and the fill-up mean >= +10. Home-competence gate: if fewer than 5 of 8 seeds reached home survival 0.9, the
preparation result is INCONCLUSIVE (home-incompetent under library defaults).
Secondaries: Bob (V2-23 ONE, W tests, seeds 1-8) minus the rival on onset energy and survival past the last winter; the
0.995 arm with the same measures (if run); home survival and steps; override rate; policy entropy.
  python analyse_v224b.py     -> analysis.json, findings_numbers.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
T = OUT / "test"
BOB = HERE.parents[0] / "V223" / "output" / "test"
SEEDS = range(1, 9)


def lives(path):
    if not path.exists():
        return None
    seen = {}
    for x in path.read_text().splitlines():
        if x.strip():
            r = json.loads(x)
            seen[r["land"]] = r
    return list(seen.values()) or None


def onset(lv):
    e = [x for r in lv for x in r["onsetE"]]
    return float(np.mean(e)) if e else float("nan")


def signature(lv):
    i = np.sum([r["meals_in"] for r in lv], 0)
    o = np.sum([r["meals_out"] for r in lv], 0)
    return float(i[0] / i[1] if i[1] else 0.0) - float(o[0] / o[1] if o[1] else 0.0)


def past(lv):
    return float(np.mean([r["past_last_winter"] for r in lv]))


def per(cond, brain, fn, folder=T):
    out = {}
    for s in SEEDS:
        lv = lives(folder / f"{cond}_{brain}_{s}.jsonl")
        out[s] = fn(lv) if lv else None
    return out


def diff(a, b):
    return {s: None if a.get(s) is None or b.get(s) is None else a[s] - b[s] for s in SEEDS}


def boot(d):
    x = np.array([v for v in d.values() if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return None
    rng = np.random.default_rng(0)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x)),
            "p_le0": float((m <= 0).mean()), "plus": int((x > 0).sum()), "minus": int((x < 0).sum())}


def f(b):
    return "n/a" if b is None else (f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['plus']}+/{b['minus']}- of "
                                    f"{b['n']}; p {b['p_le0']:.4f})")


def arm_result(g):
    a = f"LIB-{g}"
    fill = boot(diff(per("W", f"{a}-W@1M", onset), per("W", f"{a}-HOME", onset)))
    sig = boot(diff(per("W", f"{a}-W@1M", signature), per("U", f"{a}-U@1M", signature)))
    homes = []
    for s in SEEDS:
        p = OUT / f"{a}_home_{s}.json"
        if p.exists():
            h = json.loads(p.read_text())
            homes.append({"seed": s, "reached": h["reached"], "steps": h["log"][-1]["steps"],
                          "survival": h["log"][-1]["home_survival"], "override_rate": h["log"][-1]["override_rate"],
                          "entropy_last": h["log"][-1]["entropy"]})
    reached = sum(h["reached"] for h in homes)
    prepares = bool(fill and sig and fill["p_le0"] <= 0.025 and sig["p_le0"] <= 0.025 and fill["mean"] >= 10.0)
    verdict = ("INCONCLUSIVE (home-incompetent under library defaults)" if reached < 5 else
               "THE LIBRARY AGENT PREPARES" if prepares else "THE LIBRARY AGENT DOES NOT PREPARE")
    bob_on, bob_past = per("W", "ONE", onset, BOB), per("W", "ONE", past, BOB)
    return {"verdict": verdict, "home_reached": reached, "homes": homes, "fill_up": fill, "signature": sig,
            "bob_minus_onset": boot(diff(bob_on, per("W", f"{a}-W@1M", onset))),
            "bob_minus_past": boot(diff(bob_past, per("W", f"{a}-W@1M", past))),
            "means": {"HOME W onset": per("W", f"{a}-HOME", onset), "W@1M W onset": per("W", f"{a}-W@1M", onset),
                      "W@1M past": per("W", f"{a}-W@1M", past)}}


def main():
    res = {"primary (0.99)": arm_result("0.99")}
    if (OUT / "LIB-0.995_home_1.json").exists():
        res["secondary (0.995)"] = arm_result("0.995")
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-24b analysis (frozen script)", ""]
    for k, r in res.items():
        L += [f"## {k}", "", f"**VERDICT: {r['verdict']}**", "",
              f"- home criterion reached: {r['home_reached']} of {len(r['homes'])} seeds",
              f"- fill-up (W@1M - HOME, W onset): {f(r['fill_up'])}",
              f"- signature (W - U): {f(r['signature'])}",
              f"- Bob - rival, W onset: {f(r['bob_minus_onset'])}",
              f"- Bob - rival, past the last winter: {f(r['bob_minus_past'])}", "", "Home phases:", ""]
        L += [f"- seed {h['seed']}: reached {h['reached']}, {h['steps']:,} steps, survival {h['survival']:.2f}, "
              f"override rate {h['override_rate']:.3f}, entropy {h['entropy_last']}" for h in r["homes"]]
        L.append("")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
