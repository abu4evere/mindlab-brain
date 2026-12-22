"""Analyse the read-only diagnosis reruns (diagnose_splits.py). Post-hoc and descriptive; three guesses about why no cut
separated the food switch's "lamp on" from "lamp off":

  G1 other differences win: the chooser's score ranks the lamp-aligned dimension low inside real 40-visit buffers;
  G2 not along one dimension: a linear read-out of the whole code tells the lamp states apart, single dimensions do not;
  G3 the median: the lamp states are far from 50/50, so a cut at the median cannot fall on the lamp boundary even
     along a good dimension.

  python portable/studies/curiosity_v12/diagnose_splits_analyse.py 400 401 ...
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

IN = Path(r"D:\mindlab\portable\output\curiosity_v12_diag")


def best_threshold_acc(xtr, ytr, xte, yte):
    """Best single threshold (either direction) on the training half, scored on the test half."""
    order = np.unique(np.quantile(xtr, np.linspace(0.02, 0.98, 49)))
    best, bacc = None, -1
    for t in order:
        for sgn in (1, -1):
            acc = np.mean(((sgn * (xtr - t)) > 0) == ytr)
            if acc > bacc:
                best, bacc = (t, sgn), acc
    t, sgn = best
    return float(np.mean(((sgn * (xte - t)) > 0) == yte))


def main(seeds):
    S = defaultdict(list)
    dims_chosen, dims_confirmed = Counter(), Counter()
    sep_confirmed = []
    for s in seeds:
        d = json.loads((IN / f"diag_{s}.json").read_text(encoding="utf-8"))
        c = {k: i for i, k in enumerate(d["cols"])}
        S["match"].append(all(v if isinstance(v, bool) else True for v in d["match_frozen"].values()))
        rows = d["rows"]
        for cut in d["cuts"]:
            if cut["event"] == "chosen":
                dims_chosen[cut["dim"]] += 1
            elif cut["event"] == "confirmed":
                dims_confirmed[cut["dim"]] += 1
                # does the kept cut separate lamp-on from lamp-off enabling presses (after it, after step 1000)?
                R = [r for r in rows if r[c["enabling"]] == 1 and r[c["t"]] > 1000 and r[c["z"]] is not None
                     and (r[c["life"]], r[c["t"]]) > (cut["life"], cut["t"])]
                for life in range(5):              # per life: the lamps are dealt anew every life
                    on = [r[c["z"]][cut["dim"]] <= cut["cut"] for r in R
                          if r[c["life"]] == life and r[c["lamp_pressed"]] == 1]
                    off = [r[c["z"]][cut["dim"]] <= cut["cut"] for r in R
                           if r[c["life"]] == life and r[c["lamp_pressed"]] == 0]
                    if len(on) >= 10 and len(off) >= 10:
                        sep_confirmed.append(abs(np.mean(on) - np.mean(off)))
        for life in range(5):
            R = [r for r in rows if r[c["life"]] == life and r[c["enabling"]] == 1 and r[c["t"]] > 1000
                 and r[c["z"]] is not None]
            if len(R) < 60:
                continue
            X = np.array([r[c["z"]] for r in R])
            y = np.array([r[c["lamp_pressed"]] for r in R]) == 1
            if y.all() or not y.any():
                continue
            h = len(R) // 2
            S["on_share"].append(float(y.mean()))
            S["base"].append(float(max(y[h:].mean(), 1 - y[h:].mean())))
            A = np.c_[X[:h], np.ones(h)]
            w, *_ = np.linalg.lstsq(A, y[:h].astype(float), rcond=None)
            S["linear"].append(float(np.mean((np.c_[X[h:], np.ones(len(R) - h)] @ w > 0.5) == y[h:])))
            accs = [best_threshold_acc(X[:h, k], y[:h], X[h:, k], y[h:]) for k in range(X.shape[1])]
            # the dimension is picked on the first half only (picking it on the scored half would flatter it)
            kbest = int(np.argmax([best_threshold_acc(X[:h, k], y[:h], X[:h, k], y[:h]) for k in range(X.shape[1])]))
            S["best_dim_picked_on_test"].append(float(max(accs)))
            S["best_dim"].append(float(accs[kbest]))
            med = np.median(X[:h, kbest])
            side = np.mean((X[:h, kbest] <= med) == y[:h]) >= 0.5      # direction from the first half
            S["median_cut_best_dim"].append(float(np.mean(((X[h:, kbest] <= med) == side) == y[h:])))
            # G1: inside real 40-visit situation buffers (all buttons, as the chooser sees them), where does the
            # lamp-aligned dimension rank under the chooser's score (median cut, residual errors within action)?
            byreg = defaultdict(list)
            for r in rows:
                if r[c["life"]] == life and r[c["t"]] > 1000 and r[c["z"]] is not None:
                    byreg[r[c["situation"]]].append(r)
            for reg in byreg.values():
                for i in range(0, len(reg) - 39, 40):
                    B = reg[i:i + 40]
                    Z = np.array([r[c["z"]] for r in B])
                    a = np.array([r[c["a"]] for r in B])
                    e = np.array([r[c["e_action"]] for r in B])
                    res = e.copy()
                    for act in np.unique(a):
                        res[a == act] -= e[a == act].mean()
                    sc = []
                    for k in range(Z.shape[1]):
                        left = Z[:, k] <= np.median(Z[:, k])
                        nl, nr = left.sum(), (~left).sum()
                        sc.append(nl * nr * (res[left].mean() - res[~left].mean()) ** 2 if nl >= 15 and nr >= 15
                                  else -1)
                    rank = int(np.sum(np.array(sc) > sc[kbest]))
                    S["lamp_dim_rank"].append(rank)
                    S["enabling_share_in_buffer"].append(float(np.mean([r[c["enabling"]] == 1 for r in B])))
                    S["lamp_on_enabling_in_buffer"].append(sum(r[c["enabling"]] == 1 and r[c["lamp_pressed"]] == 1
                                                              for r in B))
            # how big is the lamp effect on the switch's action error, against the residual spread?
            en_on = [r[c["e_action"]] for r in R if r[c["lamp_pressed"]] == 1]
            en_off = [r[c["e_action"]] for r in R if r[c["lamp_pressed"]] == 0]
            allres = [r[c["e_action"]] for r in rows if r[c["life"]] == life and r[c["t"]] > 1000]
            S["lamp_err_gap"].append(float(abs(np.mean(en_on) - np.mean(en_off))))
            S["err_sd_all"].append(float(np.std(allres)))

    m = lambda k: float(np.mean(S[k])) if S[k] else float("nan")
    out = {
        "seeds": seeds, "reruns_match_frozen": f"{sum(S['match'])}/{len(S['match'])}",
        "lives_used": len(S["linear"]),
        "lamp_on_share_of_enabling_presses": m("on_share"),
        "accuracy_majority_guess": m("base"),
        "accuracy_linear_whole_code": m("linear"),
        "accuracy_best_single_dimension": m("best_dim"),
        "accuracy_best_dimension_if_picked_on_the_scored_half": m("best_dim_picked_on_test"),
        "accuracy_median_cut_on_that_dimension": m("median_cut_best_dim"),
        "cuts_chosen_by_dimension": dict(sorted(dims_chosen.items())),
        "cuts_confirmed_by_dimension": dict(sorted(dims_confirmed.items())),
        "kept_cuts_lamp_separation_mean": float(np.mean(sep_confirmed)) if sep_confirmed else None,
        "kept_cuts_lamp_separation_max": float(np.max(sep_confirmed)) if sep_confirmed else None,
        "kept_cuts_measured": len(sep_confirmed),
        "lamp_dim_rank_in_buffers_median": float(np.median(S["lamp_dim_rank"])) if S["lamp_dim_rank"] else None,
        "lamp_dim_ranked_first_share": float(np.mean(np.array(S["lamp_dim_rank"]) == 0)) if S["lamp_dim_rank"] else None,
        "buffers_scored": len(S["lamp_dim_rank"]),
        "enabling_presses_share_of_a_buffer": m("enabling_share_in_buffer"),
        "lamp_on_enabling_presses_per_buffer_mean": m("lamp_on_enabling_in_buffer"),
        "cuts_chosen_total": sum(dims_chosen.values()), "cuts_confirmed_total": sum(dims_confirmed.values()),
        "switch_error_gap_lamp_on_vs_off": m("lamp_err_gap"),
        "action_error_sd_all_presses": m("err_sd_all"),
    }
    (IN / "diagnosis.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or list(range(400, 408)))
