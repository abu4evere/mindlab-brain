"""Blind recompute of the 3D Snake transfer main study (frozen plan
`design/portable_brain/study_snake3d_transfer_main_frozen.md`).

Written from the plan's words and the raw per-seed files only. It reads
D:\\mindlab\\portable\\output\\snake3d_main\\seed_600..647.json and
snake3d_main_all.json, and prints everything to stdout and to
recompute_snake3d_main_blind_out.txt next to this file. It changes no other file.

Primary (per the plan): whole-curve reach = share of the 120 lives of an
arm/board that reach either initial apple (`initial_apple_reached`), per seed.
gain_same = snake - fresh (same_layer, headline), gain_cross = snake - fresh
(cross_layer), interaction = gain_cross - gain_same, spec_same / spec_cross =
snake - buttons, and buttons - fresh per board. 10,000-draw percentile bootstrap
over the 48 seeds with numpy default_rng(0); every contrast from the same
resampled seeds; 95% CI = 2.5th / 97.5th percentiles (np.percentile, linear).
Robustness: exact two-sided sign-flip p (all 2^48 sign patterns, by exact
convolution on the integer lattice of life counts).
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter

import numpy as np

DATA = r"D:\mindlab\portable\output\snake3d_main"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "recompute_snake3d_main_blind_out.txt")

SEEDS = list(range(600, 648))
BOARDS = ["same_layer", "cross_layer"]
ARMS = ["snake", "buttons", "fresh"]
N_LIVES = 120
LIFE_CAP = 600
B = 10_000
THIRDS = [(1, 40), (41, 80), (81, 120)]
FIELDS = [
    "life", "steps", "apples_eaten", "first_apple_step", "first_other_layer_apple_step",
    "initial_apple_reached", "layer_changes", "death_reason", "vertical_opportunities",
    "neck_reversal",
]

_lines: list[str] = []


def out(*args):
    s = " ".join(str(a) for a in args)
    print(s)
    _lines.append(s)


def hdr(title):
    out("")
    out("=" * 100)
    out(title)
    out("=" * 100)


# --------------------------------------------------------------------------------------------
# Load
# --------------------------------------------------------------------------------------------
def load():
    per_seed = {}
    for s in SEEDS:
        p = os.path.join(DATA, f"seed_{s}.json")
        with open(p, "r", encoding="utf-8") as f:
            per_seed[s] = json.load(f)
    with open(os.path.join(DATA, "snake3d_main_all.json"), "r", encoding="utf-8") as f:
        allj = json.load(f)
    return per_seed, allj


# --------------------------------------------------------------------------------------------
# Data checks
# --------------------------------------------------------------------------------------------
def data_checks(per_seed, allj):
    hdr("1. DATA CHECKS")
    problems = []

    files_present = sorted(int(fn[5:-5]) for fn in os.listdir(DATA)
                           if fn.startswith("seed_") and fn.endswith(".json"))
    out(f"seed files present: {len(files_present)} ({files_present[0]}..{files_present[-1]}); "
        f"exactly 600..647: {files_present == SEEDS}")
    if files_present != SEEDS:
        problems.append("seed file set is not exactly 600..647")

    # all.json
    out(f"all.json keys: {sorted(allj.keys())}")
    out(f"all.json seeds == 600..647: {allj.get('seeds') == SEEDS}; pretrain_lives={allj.get('pretrain_lives')}, "
        f"eval_lives={allj.get('eval_lives')}, life_steps={allj.get('life_steps')}")
    if allj.get("seeds") != SEEDS:
        problems.append("all.json seeds list differs")
    n_same = sum(1 for s in SEEDS if allj["per_seed"].get(str(s)) == per_seed[s])
    out(f"all.json per_seed identical to seed files (deep equality): {n_same}/48")
    if n_same != 48:
        problems.append("all.json per_seed differs from seed files")
    extra_keys = set(allj["per_seed"].keys()) - {str(s) for s in SEEDS}
    if extra_keys:
        problems.append(f"all.json has extra per_seed keys {extra_keys}")

    # per-seed headers
    bad_seed_field = [s for s in SEEDS if per_seed[s].get("seed") != s]
    mism = {s: per_seed[s].get("board_mismatches") for s in SEEDS}
    out(f"seed field matches file name: {48 - len(bad_seed_field)}/48")
    out(f"board_mismatches: all zero = {all(v == 0 for v in mism.values())}; sum = {sum(mism.values())}")
    if bad_seed_field:
        problems.append(f"seed field mismatch {bad_seed_field}")
    if any(v != 0 for v in mism.values()):
        problems.append("nonzero board_mismatches")

    st2d = np.array([per_seed[s]["pretrain_2d"]["total_steps"] for s in SEEDS])
    stbt = np.array([per_seed[s]["pretrain_buttons"]["total_steps"] for s in SEEDS])
    lives_bt = np.array([per_seed[s]["pretrain_buttons"].get("lives_started", -1) for s in SEEDS])
    eq = int(np.sum(st2d == stbt))
    out(f"ButtonWorld pretrain steps == 2D Snake pretrain steps: {eq}/48")
    if eq != 48:
        problems.append("pretrain step mismatch at seeds " + str([s for s, a, b in zip(SEEDS, st2d, stbt) if a != b]))
    out(f"2D Snake pretrain total_steps: mean {st2d.mean():.1f}, median {np.median(st2d):.1f}, "
        f"min {st2d.min()} (seed {SEEDS[int(st2d.argmin())]}), max {st2d.max()} (seed {SEEDS[int(st2d.argmax())]}), "
        f"sum {st2d.sum()}")
    out(f"ButtonWorld lives_started: min {lives_bt.min()}, max {lives_bt.max()}, mean {lives_bt.mean():.2f}")
    l1_20 = np.array([per_seed[s]["pretrain_2d"]["l1_20_apples"] for s in SEEDS])
    l51_80 = np.array([per_seed[s]["pretrain_2d"]["l51_80_apples"] for s in SEEDS])
    out(f"2D pretrain apples/life: lives 1-20 mean {l1_20.mean():.3f}; lives 51-80 mean {l51_80.mean():.3f}; "
        f"seeds where 51-80 < 1-20: {int(np.sum(l51_80 < l1_20))}/48")
    secs = np.array([per_seed[s].get("seconds", np.nan) for s in SEEDS], dtype=float)
    out(f"seconds per seed: mean {np.nanmean(secs):.0f}, min {np.nanmin(secs):.0f}, max {np.nanmax(secs):.0f}, "
        f"sum {np.nansum(secs):.0f} s = {np.nansum(secs) / 3600:.2f} h of worker time")

    # lives
    n_lists = 0
    life_order_ok = 0
    field_ok = 0
    counts = Counter()
    death_set = Counter()
    for s in SEEDS:
        for b in BOARDS:
            if set(per_seed[s][b].keys()) != set(ARMS):
                problems.append(f"seed {s} {b} arms {sorted(per_seed[s][b].keys())}")
            for a in ARMS:
                L = per_seed[s][b][a]
                n_lists += 1
                if len(L) == N_LIVES and [x["life"] for x in L] == list(range(1, N_LIVES + 1)):
                    life_order_ok += 1
                else:
                    problems.append(f"seed {s} {b} {a}: {len(L)} lives / bad numbering")
                for x in L:
                    if set(x.keys()) == set(FIELDS):
                        field_ok += 1
                    else:
                        problems.append(f"seed {s} {b} {a} life {x.get('life')}: fields {sorted(x.keys())}")
                    death_set[x["death_reason"]] += 1
                    far = x["first_apple_step"]
                    reached = x["initial_apple_reached"]
                    # iff checks
                    counts["reach_iff_first_apple"] += int(bool(reached) == (far is not None))
                    counts["eaten_pos_iff_first_apple"] += int((x["apples_eaten"] > 0) == (far is not None))
                    counts["neck_rev_only_self"] += int((not x["neck_reversal"]) or x["death_reason"] == "self")
                    counts["neck_rev_has_opportunity"] += int((not x["neck_reversal"]) or x["vertical_opportunities"] >= 1)
                    counts["steps_in_1_600"] += int(1 <= x["steps"] <= LIFE_CAP)
                    counts["survived_iff_600"] += int((x["death_reason"] == "survived") == (x["steps"] == LIFE_CAP))
                    counts["first_apple_le_steps"] += int(far is None or 1 <= far <= x["steps"])
                    counts["first_apple_ge_3"] += int(far is None or far >= 3)
                    counts["opp_le_layer_changes"] += int(x["vertical_opportunities"] <= x["layer_changes"])
                    counts["layer_changes_minus_opp_in_0_1"] += int(0 <= x["layer_changes"] - x["vertical_opportunities"] <= 1)
                    counts["layer_changes_le_steps"] += int(x["layer_changes"] <= x["steps"])
                    counts["no_apple_steps_le_140"] += int(x["apples_eaten"] > 0 or x["steps"] <= 140)
                    counts["no_apple_starved_at_140"] += int(not (x["apples_eaten"] == 0 and x["death_reason"] == "starved") or x["steps"] == 140)
                    fol = x["first_other_layer_apple_step"]
                    if b == "same_layer":
                        counts["same_other_layer_null"] += int(fol is None)
                    else:
                        counts["cross_other_layer_eq_first"] += int(fol == far)
                    counts["types_ok"] += int(isinstance(x["initial_apple_reached"], bool) and isinstance(x["neck_reversal"], bool))
                    if x["death_reason"] == "survived":
                        counts["n_survived"] += 1
                    if x["neck_reversal"]:
                        counts["n_neck_reversal"] += 1
                    if x["steps"] == LIFE_CAP and x["death_reason"] != "survived":
                        counts["n_died_on_step_600"] += 1
    total_lives = n_lists * N_LIVES
    out(f"arm/board lists: {n_lists} (expected 48*2*3 = 288); lists with exactly 120 lives numbered 1..120: {life_order_ok}/{n_lists}")
    out(f"lives with exactly the 10 expected fields: {field_ok}/{total_lives}")
    out(f"death_reason values: {dict(death_set)}")
    unknown = set(death_set) - {"wall", "self", "starved", "survived", "full"}
    if unknown:
        problems.append(f"unknown death reasons {unknown}")
    checks = [
        ("initial_apple_reached iff first_apple_step not null", "reach_iff_first_apple", total_lives),
        ("apples_eaten > 0 iff first_apple_step not null", "eaten_pos_iff_first_apple", total_lives),
        ("neck_reversal only on 'self' deaths", "neck_rev_only_self", total_lives),
        ("neck_reversal => vertical_opportunities >= 1", "neck_rev_has_opportunity", total_lives),
        ("1 <= steps <= 600", "steps_in_1_600", total_lives),
        ("death 'survived' iff steps == 600", "survived_iff_600", total_lives),
        ("first_apple_step within 1..steps", "first_apple_le_steps", total_lives),
        ("first_apple_step >= 3 (initial apples at 3..7 legal moves)", "first_apple_ge_3", total_lives),
        ("vertical_opportunities <= layer_changes", "opp_le_layer_changes", total_lives),
        ("layer_changes - vertical_opportunities in {0,1}", "layer_changes_minus_opp_in_0_1", total_lives),
        ("layer_changes <= steps", "layer_changes_le_steps", total_lives),
        ("lives with no apple have steps <= 140 (starvation at step 140)", "no_apple_steps_le_140", total_lives),
        ("starved with no apple => steps == 140", "no_apple_starved_at_140", total_lives),
        ("same_layer: first_other_layer_apple_step is null", "same_other_layer_null", total_lives // 2),
        ("cross_layer: first_other_layer_apple_step == first_apple_step", "cross_other_layer_eq_first", total_lives // 2),
        ("initial_apple_reached and neck_reversal are booleans", "types_ok", total_lives),
    ]
    for name, key, n in checks:
        ok = counts[key]
        flag = "" if ok == n else "   <-- CHECK"
        out(f"  {name}: {ok}/{n}{flag}")
        if ok != n:
            problems.append(f"{name}: {n - ok} violations")
    out(f"lives that survived to 600: {counts['n_survived']}; neck-reversal lives: {counts['n_neck_reversal']}; "
        f"died on step 600 (not 'survived'): {counts['n_died_on_step_600']}")
    out("")
    out("PROBLEMS: " + ("none" if not problems else ""))
    for p in problems:
        out("  - " + p)
    return problems


# --------------------------------------------------------------------------------------------
# Arrays
# --------------------------------------------------------------------------------------------
def to_arrays(per_seed):
    S, NB, NA = len(SEEDS), len(BOARDS), len(ARMS)
    shp = (S, NB, NA, N_LIVES)
    A = {
        "steps": np.zeros(shp, dtype=np.int64),
        "apples": np.zeros(shp, dtype=np.int64),
        "first": np.full(shp, np.nan),
        "reach": np.zeros(shp, dtype=np.int64),
        "lc": np.zeros(shp, dtype=np.int64),
        "opp": np.zeros(shp, dtype=np.int64),
        "nrev": np.zeros(shp, dtype=np.int64),
        "death": np.empty(shp, dtype=object),
    }
    for i, s in enumerate(SEEDS):
        for j, b in enumerate(BOARDS):
            for k, a in enumerate(ARMS):
                for l, x in enumerate(per_seed[s][b][a]):
                    A["steps"][i, j, k, l] = x["steps"]
                    A["apples"][i, j, k, l] = x["apples_eaten"]
                    if x["first_apple_step"] is not None:
                        A["first"][i, j, k, l] = x["first_apple_step"]
                    A["reach"][i, j, k, l] = int(bool(x["initial_apple_reached"]))
                    A["lc"][i, j, k, l] = x["layer_changes"]
                    A["opp"][i, j, k, l] = x["vertical_opportunities"]
                    A["nrev"][i, j, k, l] = int(bool(x["neck_reversal"]))
                    A["death"][i, j, k, l] = x["death_reason"]
    return A


BI = {b: j for j, b in enumerate(BOARDS)}
AI = {a: k for k, a in enumerate(ARMS)}


def sl(lo, hi):
    return slice(lo - 1, hi)


# --------------------------------------------------------------------------------------------
# Statistics
# --------------------------------------------------------------------------------------------
def boot_mean(d, idx):
    """d: (n_seeds,) per-seed values; idx: (B, n) resample matrix. Returns bootstrap means (B,)."""
    return d[idx].mean(axis=1)


def ci(bs):
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return float(lo), float(hi)


def reading(lo, hi, pos="transfer", neg="interference"):
    if lo > 0:
        return f"CI above 0 ({pos})"
    if hi < 0:
        return f"CI below 0 ({neg})"
    return "spans 0 (INCONCLUSIVE)"


def exact_signflip_p(d_int):
    """Exact two-sided sign-flip p over all 2^n sign patterns for integer per-seed differences.
    p = P(|sum s_i d_i| >= |sum d_i|)."""
    d_int = np.asarray(d_int, dtype=np.int64)
    a = np.abs(d_int)
    T = int(a.sum())
    counts = np.zeros(2 * T + 1, dtype=np.int64)
    counts[T] = 1
    for v in a:
        v = int(v)
        if v == 0:
            counts = counts * 2
            continue
        new = np.zeros_like(counts)
        new[v:] += counts[:-v]
        new[:-v] += counts[v:]
        counts = new
    total = int(counts.sum())
    assert total == 2 ** len(d_int)
    sums = np.arange(-T, T + 1)
    obs = abs(int(d_int.sum()))
    k = int(counts[np.abs(sums) >= obs].sum())
    return k / total


def mc_signflip_p(d, n=100_000, seed=1):
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n, len(d)))
    null = (signs * d).sum(axis=1)
    obs = abs(d.sum())
    return (int(np.sum(np.abs(null) >= obs - 1e-12)) + 1) / (n + 1)


def seed_dependence(d, name, scale=100.0):
    """Leave-one-out range; drop the k seeds that push the mean the most; sign counts."""
    n = len(d)
    loo = np.array([(d.sum() - d[i]) / (n - 1) for i in range(n)])
    order_desc = np.argsort(-d)  # largest first
    order_asc = np.argsort(d)
    res = {
        "n_pos": int(np.sum(d > 0)), "n_zero": int(np.sum(d == 0)), "n_neg": int(np.sum(d < 0)),
        "median": float(np.median(d)), "loo_min": float(loo.min()), "loo_max": float(loo.max()),
    }
    drops = {}
    for k in (1, 3, 5):
        # drop the k seeds in the direction of the observed mean
        if d.mean() >= 0:
            keep = np.setdiff1d(np.arange(n), order_desc[:k])
        else:
            keep = np.setdiff1d(np.arange(n), order_asc[:k])
        dk = d[keep]
        rng = np.random.default_rng(0)
        idx = rng.integers(0, len(dk), size=(B, len(dk)))
        lo, hi = ci(dk[idx].mean(axis=1))
        drops[k] = (float(dk.mean()), lo, hi)
    res["drops"] = drops
    # symmetric 10% trimmed mean (5 lowest and 5 highest seeds dropped), bootstrap on the same IDX shape
    def trim(x, axis=-1, t=5):
        xs = np.sort(x, axis=axis)
        return xs[..., t:xs.shape[-1] - t].mean(axis=-1)
    rng = np.random.default_rng(0)
    idx = rng.integers(0, n, size=(B, n))
    tm = float(trim(d))
    tlo, thi = ci(trim(d[idx]))
    out(f"    {name}: seeds +/0/- = {res['n_pos']}/{res['n_zero']}/{res['n_neg']}; median {res['median'] * scale:+.3f}; "
        f"leave-one-out mean range [{res['loo_min'] * scale:+.3f}, {res['loo_max'] * scale:+.3f}]; "
        f"10% trimmed mean {tm * scale:+.3f} [{tlo * scale:+.3f}, {thi * scale:+.3f}]")
    for k, (m, lo, hi) in drops.items():
        out(f"      drop the {k} most {'positive' if d.mean() >= 0 else 'negative'} seed(s): mean {m * scale:+.3f}, "
            f"95% CI [{lo * scale:+.4f}, {hi * scale:+.4f}] -> {reading(lo, hi, pos='above 0', neg='below 0')}")
    return res


# --------------------------------------------------------------------------------------------
# Main analysis
# --------------------------------------------------------------------------------------------
def main():
    per_seed, allj = load()
    problems = data_checks(per_seed, allj)
    A = to_arrays(per_seed)
    nS = len(SEEDS)

    # One resample matrix for the whole analysis (primary and the bootstrap secondaries).
    rng = np.random.default_rng(0)
    IDX = rng.integers(0, nS, size=(B, nS))
    out("")
    out(f"Bootstrap: rng = np.random.default_rng(0); IDX = rng.integers(0, 48, size=({B}, 48)); "
        f"every contrast uses IDX; CI = np.percentile(..., [2.5, 97.5]).")
    out(f"IDX[0, :8] = {IDX[0, :8].tolist()} (for reproducibility)")

    # ----------------------------------------------------------------------------------------
    hdr("2. PRIMARY: whole-curve reach (share of all 120 lives reaching either initial apple)")
    cnt = A["reach"].sum(axis=3)  # (S, NB, NA) integer counts out of 120
    reach = cnt / N_LIVES
    out("Mean reach per arm and board (mean over 48 seeds of the per-seed share; = pooled share):")
    out(f"  {'board':<12} " + " ".join(f"{a:>10}" for a in ARMS) + "   (pooled lives reached / 5760)")
    for b in BOARDS:
        j = BI[b]
        out(f"  {b:<12} " + " ".join(f"{reach[:, j, AI[a]].mean():>10.5f}" for a in ARMS)
            + "   (" + ", ".join(f"{a} {int(cnt[:, j, AI[a]].sum())}" for a in ARMS) + ")")
    out("  per-arm/board per-seed SD of reach: " + "; ".join(
        f"{b[:5]}-{a} {reach[:, BI[b], AI[a]].std(ddof=1):.4f}" for b in BOARDS for a in ARMS))

    def c(b, a1, a2):
        return cnt[:, BI[b], AI[a1]] - cnt[:, BI[b], AI[a2]]

    contrasts_int = {
        "gain_same (snake-fresh, same_layer) HEADLINE": c("same_layer", "snake", "fresh"),
        "gain_cross (snake-fresh, cross_layer)": c("cross_layer", "snake", "fresh"),
        "interaction (gain_cross - gain_same)": c("cross_layer", "snake", "fresh") - c("same_layer", "snake", "fresh"),
        "spec_same (snake-buttons, same_layer)": c("same_layer", "snake", "buttons"),
        "spec_cross (snake-buttons, cross_layer)": c("cross_layer", "snake", "buttons"),
        "buttons-fresh, same_layer": c("same_layer", "buttons", "fresh"),
        "buttons-fresh, cross_layer": c("cross_layer", "buttons", "fresh"),
        "spec interaction (spec_cross - spec_same)": c("cross_layer", "snake", "buttons") - c("same_layer", "snake", "buttons"),
        "buttons-fresh interaction (cross - same)": c("cross_layer", "buttons", "fresh") - c("same_layer", "buttons", "fresh"),
    }
    out("")
    out("Contrasts in percentage points (pp = share x 100). Per-seed difference of shares; mean over seeds;")
    out("95% percentile bootstrap CI (10,000 draws, default_rng(0), same seeds for all); exact two-sided sign-flip p.")
    out(f"  {'contrast':<46} {'mean pp':>9} {'95% CI pp':>22} {'sign-flip p':>12}  reading")
    prim = {}
    for name, dint in contrasts_int.items():
        d = dint / N_LIVES
        bs = boot_mean(d, IDX)
        lo, hi = ci(bs)
        p = exact_signflip_p(dint)
        if name.startswith("spec") and "interaction" not in name:
            rd = reading(lo, hi, pos="2D-Snake-specific: above the ButtonWorld arm",
                         neg="ButtonWorld arm better")
        elif name.startswith("buttons-fresh") and "interaction" not in name:
            rd = reading(lo, hi, pos="generic warm start helps", neg="ButtonWorld start hurts")
        else:
            rd = reading(lo, hi)
        prim[name] = (d.mean(), lo, hi, p, d)
        out(f"  {name:<46} {d.mean() * 100:>+9.3f} [{lo * 100:>+8.3f}, {hi * 100:>+8.3f}] {p:>12.5f}  {rd}")
    out("  (secondary rows below the first 7 are extra, not in the plan.)")

    out("")
    out("Seed dependence of the primary contrasts (pp):")
    for name in list(contrasts_int)[:7]:
        seed_dependence(prim[name][4], name)

    # check the exact sign-flip against Monte Carlo
    out("")
    out("Check of the exact sign-flip p against a Monte Carlo sign flip (200,000 draws, default_rng(1)):")
    for name in list(contrasts_int)[:7]:
        out(f"  {name:<46} exact {prim[name][3]:.5f}  MC {mc_signflip_p(prim[name][4], n=200_000, seed=1):.5f}")

    # collapsed seeds: how often does an arm do badly over the whole curve
    out("")
    out("Spread across seeds: seeds with whole-curve reach below 0.25 / 0.35, and below 0.35 in lives 81-120:")
    for b in BOARDS:
        j = BI[b]
        late = A["reach"][:, j, :, 80:120].mean(axis=2)
        out(f"  {b:<12} " + "; ".join(
            f"{a}: {int(np.sum(reach[:, j, AI[a]] < 0.25))}/{int(np.sum(reach[:, j, AI[a]] < 0.35))} "
            f"(late<0.35: {int(np.sum(late[:, AI[a]] < 0.35))}), min {reach[:, j, AI[a]].min():.3f}"
            for a in ARMS))
    out("  Per-seed SD of whole-curve reach, differences (bootstrap over seeds, IDX):")
    for b in BOARDS:
        j = BI[b]
        for a1, a2 in [("snake", "fresh"), ("snake", "buttons")]:
            x1 = reach[:, j, AI[a1]][IDX]
            x2 = reach[:, j, AI[a2]][IDX]
            dsd = x1.std(axis=1, ddof=1) - x2.std(axis=1, ddof=1)
            obs = reach[:, j, AI[a1]].std(ddof=1) - reach[:, j, AI[a2]].std(ddof=1)
            lo, hi = ci(dsd)
            out(f"    {b:<12} SD({a1}) - SD({a2}) = {obs:+.4f} [{lo:+.4f}, {hi:+.4f}]")

    # bootstrap SE and alternative resampler check
    out("")
    out("Implementation sensitivity (not the plan's numbers): same contrasts with rng.choice(48, (10000, 48)) from default_rng(0):")
    rng2 = np.random.default_rng(0)
    IDX2 = rng2.choice(nS, size=(B, nS), replace=True)
    same_as_integers = bool(np.array_equal(IDX, IDX2))
    out(f"  choice() resample identical to integers() resample: {same_as_integers}")
    for name in list(contrasts_int)[:7]:
        lo, hi = ci(boot_mean(prim[name][4], IDX2))
        out(f"  {name:<46} [{lo * 100:>+8.3f}, {hi * 100:>+8.3f}]")

    # per-seed table
    out("")
    out("Per-seed reach counts (out of 120): seed | same: snake buttons fresh | cross: snake buttons fresh | gain_same gain_cross (lives) | 2D pretrain steps")
    st2d = np.array([per_seed[s]["pretrain_2d"]["total_steps"] for s in SEEDS])
    for i, s in enumerate(SEEDS):
        out(f"  {s} | {cnt[i, 0, 0]:>3} {cnt[i, 0, 1]:>3} {cnt[i, 0, 2]:>3} | {cnt[i, 1, 0]:>3} {cnt[i, 1, 1]:>3} {cnt[i, 1, 2]:>3} | "
            f"{cnt[i, 0, 0] - cnt[i, 0, 2]:>+4} {cnt[i, 1, 0] - cnt[i, 1, 2]:>+4} | {st2d[i]}")

    # correlation with pretraining amount
    def spearman(x, y):
        rx = np.argsort(np.argsort(x)).astype(float)
        ry = np.argsort(np.argsort(y)).astype(float)
        return float(np.corrcoef(rx, ry)[0, 1])

    out("")
    out("Does the gain track the amount of 2D pretraining (steps, = ButtonWorld steps)? (descriptive)")
    for name in ["gain_same (snake-fresh, same_layer) HEADLINE", "gain_cross (snake-fresh, cross_layer)",
                 "spec_same (snake-buttons, same_layer)", "spec_cross (snake-buttons, cross_layer)",
                 "buttons-fresh, same_layer", "buttons-fresh, cross_layer"]:
        d = prim[name][4]
        out(f"  {name:<46} Pearson r {np.corrcoef(st2d, d)[0, 1]:+.3f}, Spearman rho {spearman(st2d, d):+.3f}")
    l51 = np.array([per_seed[s]["pretrain_2d"]["l51_80_apples"] for s in SEEDS])
    for name in ["gain_same (snake-fresh, same_layer) HEADLINE", "gain_cross (snake-fresh, cross_layer)"]:
        d = prim[name][4]
        out(f"  vs 2D apples/life in lives 51-80: {name:<46} Spearman rho {spearman(l51, d):+.3f}")

    # ----------------------------------------------------------------------------------------
    hdr("3. SECONDARIES")

    # 3a: thirds
    out("3a. Reach per third (lives 1-40, 41-80, 81-120); means over seeds and contrasts in pp with 95% bootstrap CI (IDX)")
    out("    and exact sign-flip p. Lives 1-40 = the pilot's window; lives 81-120 = the late measure.")
    thirds_res = {}
    for b in BOARDS:
        j = BI[b]
        out(f"  board {b}:")
        for (lo_l, hi_l) in THIRDS:
            ct = A["reach"][:, j, :, sl(lo_l, hi_l)].sum(axis=2)  # (S, NA)
            n = hi_l - lo_l + 1
            means = ct.mean(axis=0) / n
            out(f"    lives {lo_l:>3}-{hi_l:<3} reach: " + ", ".join(f"{a} {means[AI[a]]:.4f}" for a in ARMS))
            for a1, a2 in [("snake", "fresh"), ("snake", "buttons"), ("buttons", "fresh")]:
                dint = ct[:, AI[a1]] - ct[:, AI[a2]]
                d = dint / n
                lo, hi = ci(boot_mean(d, IDX))
                p = exact_signflip_p(dint)
                thirds_res[(b, lo_l, a1, a2)] = (d.mean(), lo, hi, p, d)
                out(f"        {a1}-{a2:<8} {d.mean() * 100:>+8.3f} pp  [{lo * 100:>+8.3f}, {hi * 100:>+8.3f}]  p={p:.5f}  "
                    f"{reading(lo, hi, pos='above 0', neg='below 0')}")
    out("  Interaction per third (gain_cross - gain_same, snake-fresh):")
    for (lo_l, hi_l) in THIRDS:
        n = hi_l - lo_l + 1
        ct_s = A["reach"][:, 0, :, sl(lo_l, hi_l)].sum(axis=2)
        ct_c = A["reach"][:, 1, :, sl(lo_l, hi_l)].sum(axis=2)
        for a1, a2 in [("snake", "fresh"), ("snake", "buttons")]:
            dint = (ct_c[:, AI[a1]] - ct_c[:, AI[a2]]) - (ct_s[:, AI[a1]] - ct_s[:, AI[a2]])
            d = dint / n
            lo, hi = ci(boot_mean(d, IDX))
            p = exact_signflip_p(dint)
            out(f"    lives {lo_l:>3}-{hi_l:<3} ({a1}-{a2}) cross - same: {d.mean() * 100:>+8.3f} pp  [{lo * 100:>+8.3f}, {hi * 100:>+8.3f}]  p={p:.5f}")
    out("  Change of the gain from lives 1-40 to lives 81-120 (third 3 - third 1):")
    for b in BOARDS:
        for a1, a2 in [("snake", "fresh"), ("snake", "buttons"), ("buttons", "fresh")]:
            d = thirds_res[(b, 81, a1, a2)][4] - thirds_res[(b, 1, a1, a2)][4]
            lo, hi = ci(boot_mean(d, IDX))
            out(f"    {b:<12} {a1}-{a2:<8} {d.mean() * 100:>+8.3f} pp  [{lo * 100:>+8.3f}, {hi * 100:>+8.3f}]")

    # 3b: learning curve in blocks of 10 lives; levelling off
    out("")
    out("3b. Learning curve: mean reach per block of 10 lives (seed mean)")
    for b in BOARDS:
        j = BI[b]
        out(f"  {b}:")
        out("    block    " + " ".join(f"{10 * q + 1:>3}-{10 * q + 10:<3}" for q in range(12)))
        for a in ARMS:
            k = AI[a]
            vals = [A["reach"][:, j, k, 10 * q:10 * q + 10].mean() for q in range(12)]
            out(f"    {a:<8} " + " ".join(f"{v:>7.3f}" for v in vals))
    out("  Has the curve levelled off? reach in lives 101-120 minus lives 81-100 (pp, CI over seeds):")
    for b in BOARDS:
        j = BI[b]
        for a in ARMS:
            k = AI[a]
            d = A["reach"][:, j, k, 100:120].mean(axis=1) - A["reach"][:, j, k, 80:100].mean(axis=1)
            lo, hi = ci(boot_mean(d, IDX))
            # linear slope over lives 81-120 per seed (pp per 10 lives)
            x = np.arange(81, 121)
            y = A["reach"][:, j, k, 80:120].astype(float)
            xc = x - x.mean()
            slope = (y * xc).sum(axis=1) / (xc ** 2).sum() * 10
            slo, shi = ci(boot_mean(slope, IDX))
            out(f"    {b:<12} {a:<8} 101-120 minus 81-100: {d.mean() * 100:>+7.3f} pp [{lo * 100:>+7.3f}, {hi * 100:>+7.3f}];"
                f"  slope 81-120: {slope.mean() * 100:>+6.3f} pp/10 lives [{slo * 100:>+6.3f}, {shi * 100:>+6.3f}]")

    # 3c: neck reversals per opportunity; layer changes per life
    out("")
    out("3c. Neck reversals per opportunity (sum reversals / sum vertical_opportunities, pooled over seeds and lives),")
    out("    layer changes per life, vertical opportunities per life, neck-reversal deaths per 100 lives.")
    out("    Differences: bootstrap over seeds of the ratio of sums (IDX).")
    nrev, opp, lc = A["nrev"], A["opp"], A["lc"]
    periods = [(1, 40), (41, 80), (81, 120), (1, 120)]
    for b in BOARDS:
        j = BI[b]
        out(f"  board {b}:")
        for (lo_l, hi_l) in periods:
            n = hi_l - lo_l + 1
            R = nrev[:, j, :, sl(lo_l, hi_l)].sum(axis=2)  # (S, NA)
            O = opp[:, j, :, sl(lo_l, hi_l)].sum(axis=2)
            LC = lc[:, j, :, sl(lo_l, hi_l)].sum(axis=2)
            parts = []
            for a in ARMS:
                k = AI[a]
                parts.append(f"{a}: rev/opp {R[:, k].sum()}/{O[:, k].sum()} = {R[:, k].sum() / max(O[:, k].sum(), 1):.4f}, "
                             f"LC/life {LC[:, k].sum() / (nS * n):.3f}, opp/life {O[:, k].sum() / (nS * n):.3f}, "
                             f"rev/100 lives {100 * R[:, k].sum() / (nS * n):.2f}")
            out(f"    lives {lo_l:>3}-{hi_l:<3}")
            for p_ in parts:
                out(f"      {p_}")
            for a1, a2 in [("snake", "fresh"), ("snake", "buttons"), ("buttons", "fresh")]:
                k1, k2 = AI[a1], AI[a2]
                r1 = R[:, k1][IDX].sum(axis=1) / np.maximum(O[:, k1][IDX].sum(axis=1), 1)
                r2 = R[:, k2][IDX].sum(axis=1) / np.maximum(O[:, k2][IDX].sum(axis=1), 1)
                obs = R[:, k1].sum() / O[:, k1].sum() - R[:, k2].sum() / O[:, k2].sum()
                lo, hi = ci(r1 - r2)
                # layer changes per life difference
                dlc = (LC[:, k1] - LC[:, k2]) / n
                llo, lhi = ci(boot_mean(dlc, IDX))
                # reversal deaths per life difference (integer lattice -> exact sign flip)
                drv = R[:, k1] - R[:, k2]
                rlo, rhi = ci(boot_mean(drv / n, IDX))
                prv = exact_signflip_p(drv)
                out(f"      {a1}-{a2:<8} rev/opp {obs * 100:>+7.3f} pp [{lo * 100:>+7.3f}, {hi * 100:>+7.3f}]  | "
                    f"LC/life {dlc.mean():>+7.3f} [{llo:>+7.3f}, {lhi:>+7.3f}]  | "
                    f"rev/100 lives {drv.mean() / n * 100:>+6.2f} [{rlo * 100:>+6.2f}, {rhi * 100:>+6.2f}] p={prv:.4f}")
    # alternative estimator for the habit window
    out("  Alternative estimator, lives 1-40: mean over seeds of the per-seed rate (seeds with >=1 opportunity in both arms):")
    for b in BOARDS:
        j = BI[b]
        R = nrev[:, j, :, 0:40].sum(axis=2)
        O = opp[:, j, :, 0:40].sum(axis=2)
        for a1, a2 in [("snake", "fresh"), ("snake", "buttons")]:
            k1, k2 = AI[a1], AI[a2]
            ok = (O[:, k1] > 0) & (O[:, k2] > 0)
            d = R[ok, k1] / O[ok, k1] - R[ok, k2] / O[ok, k2]
            rng3 = np.random.default_rng(0)
            idx3 = rng3.integers(0, len(d), size=(B, len(d)))
            lo, hi = ci(d[idx3].mean(axis=1))
            p = mc_signflip_p(d)
            out(f"    {b:<12} {a1}-{a2:<8} n={ok.sum()} seeds: {d.mean() * 100:+.3f} pp [{lo * 100:+.3f}, {hi * 100:+.3f}], "
                f"MC sign-flip p={p:.4f}; seeds +/0/- {int((d > 0).sum())}/{int((d == 0).sum())}/{int((d < 0).sum())}")
    out("  Habit gap change (lives 81-120 gap minus lives 1-40 gap, rev/opp, snake-fresh and snake-buttons; ratio of sums):")
    for b in BOARDS:
        j = BI[b]
        for a1, a2 in [("snake", "fresh"), ("snake", "buttons")]:
            k1, k2 = AI[a1], AI[a2]
            vals = []
            obs_vals = []
            for (lo_l, hi_l) in [(1, 40), (81, 120)]:
                R = nrev[:, j, :, sl(lo_l, hi_l)].sum(axis=2)
                O = opp[:, j, :, sl(lo_l, hi_l)].sum(axis=2)
                r1 = R[:, k1][IDX].sum(axis=1) / np.maximum(O[:, k1][IDX].sum(axis=1), 1)
                r2 = R[:, k2][IDX].sum(axis=1) / np.maximum(O[:, k2][IDX].sum(axis=1), 1)
                vals.append(r1 - r2)
                obs_vals.append(R[:, k1].sum() / O[:, k1].sum() - R[:, k2].sum() / O[:, k2].sum())
            lo, hi = ci(vals[1] - vals[0])
            out(f"    {b:<12} {a1}-{a2:<8} gap 1-40 {obs_vals[0] * 100:+.3f} pp -> 81-120 {obs_vals[1] * 100:+.3f} pp; "
                f"change {(obs_vals[1] - obs_vals[0]) * 100:+.3f} pp [{lo * 100:+.3f}, {hi * 100:+.3f}]")

    # 3d: time to first apple censored at 600; apples; steps
    out("")
    out("3d. Time to first apple (censored at 600: lives with no apple count 600), apples per life, steps per life.")
    out("    Per-seed means over lives, then mean over seeds; contrasts with 95% bootstrap CI (IDX).")
    tfa = np.where(np.isnan(A["first"]), float(LIFE_CAP), A["first"])
    metrics = {
        "time to first apple (cens. 600)": tfa,
        "apples per life": A["apples"].astype(float),
        "steps per life": A["steps"].astype(float),
    }
    for (lo_l, hi_l) in periods:
        out(f"  lives {lo_l}-{hi_l}:")
        for mname, M in metrics.items():
            for b in BOARDS:
                j = BI[b]
                v = M[:, j, :, sl(lo_l, hi_l)].mean(axis=2)  # (S, NA)
                line = f"    {mname:<32} {b:<12} " + ", ".join(f"{a} {v[:, AI[a]].mean():.3f}" for a in ARMS)
                diffs = []
                for a1, a2 in [("snake", "fresh"), ("snake", "buttons"), ("buttons", "fresh")]:
                    d = v[:, AI[a1]] - v[:, AI[a2]]
                    lo, hi = ci(boot_mean(d, IDX))
                    diffs.append(f"{a1[0]}-{a2[0]} {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]")
                out(line)
                out("        " + "; ".join(diffs))
    out("  Conditional time to first apple (only lives that ate; pooled over seeds and lives), whole curve:")
    for b in BOARDS:
        j = BI[b]
        parts = []
        for a in ARMS:
            f = A["first"][:, j, AI[a], :]
            parts.append(f"{a} mean {np.nanmean(f):.2f}, median {np.nanmedian(f):.1f} (n={int(np.sum(~np.isnan(f)))})")
        out(f"    {b:<12} " + "; ".join(parts))

    # 3e: deaths by cause
    out("")
    out("3e. Deaths by cause (counts pooled over 48 seeds; share of the lives in the window). 'self' split into")
    out("    neck reversal / other self.")
    causes = ["wall", "self", "starved", "survived", "full"]
    for b in BOARDS:
        j = BI[b]
        out(f"  board {b}:")
        for (lo_l, hi_l) in periods:
            n = hi_l - lo_l + 1
            out(f"    lives {lo_l}-{hi_l} (n = {nS * n} per arm):")
            for a in ARMS:
                k = AI[a]
                D = A["death"][:, j, k, sl(lo_l, hi_l)].ravel()
                NR = A["nrev"][:, j, k, sl(lo_l, hi_l)].ravel()
                cn = Counter(D)
                tot = len(D)
                nr = int(NR.sum())
                parts = [f"{cname} {cn.get(cname, 0)} ({100 * cn.get(cname, 0) / tot:.1f}%)" for cname in causes if cn.get(cname, 0) or cname != "full"]
                out(f"      {a:<8} " + ", ".join(parts) + f"; self = neck reversal {nr} + other self {cn.get('self', 0) - nr}")
        # wall / self contrast whole curve
        for cname in ["wall", "self", "starved", "survived"]:
            v = (A["death"][:, j, :, :] == cname).sum(axis=2)  # (S, NA)
            diffs = []
            for a1, a2 in [("snake", "fresh"), ("snake", "buttons"), ("buttons", "fresh")]:
                dint = v[:, AI[a1]] - v[:, AI[a2]]
                d = dint / N_LIVES
                lo, hi = ci(boot_mean(d, IDX))
                diffs.append(f"{a1[0]}-{a2[0]} {d.mean() * 100:+.2f} pp [{lo * 100:+.2f}, {hi * 100:+.2f}]")
            out(f"    whole curve, share of lives ending '{cname}': " + "; ".join(diffs))

    # 3f: cumulative 3D steps
    out("")
    out("3f. Cumulative 3D steps per arm (sum of steps over the lives of a board, per seed; mean over seeds; grand total)")
    for b in BOARDS + ["both"]:
        if b == "both":
            v = A["steps"].sum(axis=(1, 3))  # (S, NA)
        else:
            v = A["steps"][:, BI[b], :, :].sum(axis=2)
        out(f"  {b:<12} " + ", ".join(f"{a} mean {v[:, AI[a]].mean():.1f} (total {int(v[:, AI[a]].sum())})" for a in ARMS))
        for a1, a2 in [("snake", "fresh"), ("snake", "buttons"), ("buttons", "fresh")]:
            d = (v[:, AI[a1]] - v[:, AI[a2]]).astype(float)
            lo, hi = ci(boot_mean(d, IDX))
            out(f"      {a1}-{a2:<8} {d.mean():+.1f} steps [{lo:+.1f}, {hi:+.1f}]")
    out("  Cumulative steps at the end of each third (mean over seeds):")
    for b in BOARDS:
        j = BI[b]
        cs = np.cumsum(A["steps"][:, j, :, :], axis=2)
        out(f"    {b:<12} " + "; ".join(
            f"{a}: " + "/".join(f"{cs[:, AI[a], hi_l - 1].mean():.0f}" for (_, hi_l) in THIRDS) for a in ARMS))
    out("  Total 3D steps incl. pretraining (2D or ButtonWorld steps for the two warm arms), both boards, mean per seed:")
    v = A["steps"].sum(axis=(1, 3)).astype(float)
    out(f"    snake {v[:, 0].mean() + st2d.mean():.1f} (3D {v[:, 0].mean():.1f} + 2D {st2d.mean():.1f}); "
        f"buttons {v[:, 1].mean() + st2d.mean():.1f}; fresh {v[:, 2].mean():.1f}")

    # ----------------------------------------------------------------------------------------
    hdr("4. SUMMARY LINES")
    for name in list(contrasts_int)[:7]:
        m, lo, hi, p, _ = prim[name]
        out(f"  {name:<46} {m * 100:+.3f} pp [{lo * 100:+.3f}, {hi * 100:+.3f}], sign-flip p = {p:.5f}")
    out(f"  data problems: {len(problems)}")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(_lines) + "\n")


if __name__ == "__main__":
    main()
