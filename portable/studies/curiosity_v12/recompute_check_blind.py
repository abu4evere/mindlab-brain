"""Blind recompute of the curiosity v1.2 check.

Written BLIND from the frozen plan's words
(design/portable_brain/study_curiosity_v12_check_frozen.md) and the raw run
files only (D:/mindlab/portable/output/curiosity_v12_check/{arm}_{seed}.json,
128 files: arms v12-real, v12-sham, v11-real, v11-sham; seeds 400..431).
Field meanings were taken from portable/worlds/buttons.py and the survival
lines of portable/checks.py. The study's own analysis script, run script,
run log, analysis outputs and any findings / roundtable / handoff files were
NOT opened. This script reads only the 128 raw files, built by name.

Conventions (from the plan and the recompute brief):
- Intervals: 10,000-draw percentile bootstrap over seeds on per-seed paired
  differences; numpy default_rng(0), re-created fresh for every interval;
  95% = 2.5th / 97.5th percentiles (np.percentile, linear). Seeds where a
  value is undefined are dropped (pairwise).
- "Presses of the enabling switch after step 1000" = rows with enabling == 1
  and t > 1000; "lamp on" = lamp_on == 1, "lamp off" = lamp_on == 0.
- "V12" / "V11" in P1, P2 and P4 d-e = the REAL arms (V12-REAL, V11-REAL);
  the SHAM pair is reported beside.
Readings chosen where the wording allows more than one are printed with each
rule, and the other readings are printed beside them.
"""

from __future__ import annotations

import json
import os
import re

import numpy as np

DATA = "D:/mindlab/portable/output/curiosity_v12_check"
ARMS = ["v12-real", "v12-sham", "v11-real", "v11-sham"]
SEEDS = list(range(400, 432))
N_LIVES = 5
LIFE_LEN = 3000
N_BOOT = 10_000
EXPECTED_COLS = ["life", "t", "situation", "a", "role", "lamp_on", "enabling",
                 "e_action", "lp_sig"]

NAN = float("nan")


# ----------------------------------------------------------------- helpers
def boot_mean_ci(x):
    """Mean and 95% percentile bootstrap CI of the mean of x (finite only)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n == 0:
        return NAN, NAN, NAN, 0
    rng = np.random.default_rng(0)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    m = x[idx].mean(axis=1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return float(x.mean()), float(lo), float(hi), n


def paired(a, b):
    """Per-seed paired differences a - b over seeds where both are finite."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    return a[ok] - b[ok], ok


def fmt_ci(res, nd=4):
    m, lo, hi, n = res
    return f"mean {m:.{nd}f}  95% CI [{lo:.{nd}f}, {hi:.{nd}f}]  n={n}"


def nanmean(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(x.mean()) if len(x) else NAN


def pf(ok):
    return "PASS" if ok else "FAIL"


# -------------------------------------------------------------------- load
class Run:
    def __init__(self, arm, seed):
        path = os.path.join(DATA, f"{arm}_{seed}.json")
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        self.arm, self.seed, self.raw = arm, seed, d
        self.cols = d["cols"]
        ci = {c: i for i, c in enumerate(self.cols)}
        rows = d["rows"]
        self.n_rows = len(rows)
        cols = list(zip(*rows)) if rows else [()] * len(self.cols)

        def col(name, dtype):
            vals = cols[ci[name]]
            if dtype is float:
                return np.array([NAN if v is None else v for v in vals], float)
            return np.array(vals, dtype=dtype)

        self.life = col("life", int)
        self.t = col("t", int)
        self.sit = col("situation", int)
        self.a = col("a", int)
        self.role = col("role", object).astype(str)
        self.lamp = col("lamp_on", int)
        self.en = col("enabling", int)
        self.e = col("e_action", float)
        self.lp = col("lp_sig", float)
        self.lives = d["lives"]
        self.life_end = d["life_end"]
        self.total_steps = d["total_steps"]
        self.lp_sum = d["lp_sum"]
        self.steps = np.array([L["steps"] for L in self.lives], int)


def main():
    print("Blind recompute: curiosity v1.2 check (frozen plan "
          "study_curiosity_v12_check_frozen.md)")
    print(f"data: {DATA}")
    print()

    # ------------------------------------------------------- data checks
    print("=" * 78)
    print("DATA CHECKS")
    print("=" * 78)
    names = [n for n in os.listdir(DATA)
             if re.fullmatch(r"v1[12]-(real|sham)_\d+\.json", n)]
    print(f"raw run files in folder matching {{arm}}_{{seed}}.json: {len(names)}")
    want = {f"{a}_{s}.json" for a in ARMS for s in SEEDS}
    print(f"expected arm x seed files present: {len(want & set(names))}/128;"
          f" unexpected extra: {sorted(set(names) - want)}")

    runs = {(a, s): Run(a, s) for a in ARMS for s in SEEDS}
    problems = []
    lp_life_diff = 0.0
    lp_run_diff = 0.0
    lpmean_diff = 0.0
    n_nan_rows = 0
    n_nan_lives = 0
    surv_mismatch = 0
    short_lives = {a: 0 for a in ARMS}
    lp_min = np.inf
    e_min = np.inf
    e_max = -np.inf
    roles_seen = set()
    lamp_neg_roles = set()
    lamp_val_roles = set()
    two_enabling = {a: 0 for a in ARMS}
    no_enabling_press = {a: 0 for a in ARMS}
    for (arm, seed), r in runs.items():
        d = r.raw
        if d.get("arm") != arm or d.get("seed") != seed:
            problems.append(f"{arm}_{seed}: arm/seed field {d.get('arm')}/{d.get('seed')}")
        if r.cols != EXPECTED_COLS:
            problems.append(f"{arm}_{seed}: cols {r.cols}")
        if len(r.lives) != N_LIVES:
            problems.append(f"{arm}_{seed}: {len(r.lives)} lives")
        if len(r.life_end) != N_LIVES:
            problems.append(f"{arm}_{seed}: {len(r.life_end)} life_end entries")
        if r.total_steps != r.n_rows or r.total_steps != int(r.steps.sum()):
            problems.append(f"{arm}_{seed}: total_steps {r.total_steps}, rows "
                            f"{r.n_rows}, sum steps {r.steps.sum()}")
        if np.any(np.diff(r.life) < 0):
            problems.append(f"{arm}_{seed}: life index not in order")
        for i, L in enumerate(r.lives):
            m = r.life == i
            st = L["steps"]
            if not (1 <= st <= LIFE_LEN):
                problems.append(f"{arm}_{seed} life {i}: steps {st}")
            if m.sum() != st:
                problems.append(f"{arm}_{seed} life {i}: rows {m.sum()} != steps {st}")
            if not np.array_equal(r.t[m], np.arange(1, st + 1)):
                problems.append(f"{arm}_{seed} life {i}: t not 1..steps in order")
            lp_life_diff = max(lp_life_diff, abs(np.nansum(r.lp[m]) - L["lp_sum"]))
            lpmean_diff = max(lpmean_diff, abs(L["lp_sum"] / st - L["lp_mean"]))
            if bool(L["survived"]) != (st == LIFE_LEN):
                surv_mismatch += 1
            if st < LIFE_LEN:
                short_lives[arm] += 1
            for k, v in L.items():
                if isinstance(v, float) and not np.isfinite(v):
                    n_nan_lives += 1
        lp_run_diff = max(lp_run_diff, abs(np.nansum(r.lp) - r.lp_sum))
        n_nan_rows += int((~np.isfinite(r.e)).sum() + (~np.isfinite(r.lp)).sum())
        lp_min = min(lp_min, float(np.nanmin(r.lp)))
        e_min = min(e_min, float(np.nanmin(r.e)))
        e_max = max(e_max, float(np.nanmax(r.e)))
        roles_seen |= set(np.unique(r.role))
        lamp_neg_roles |= set(np.unique(r.role[r.lamp == -1]))
        lamp_val_roles |= set(np.unique(r.role[r.lamp >= 0]))
        en_roles = set(np.unique(r.role[r.en == 1]))
        if en_roles - {"switch"}:
            problems.append(f"{arm}_{seed}: enabling rows with roles {en_roles}")
        if set(np.unique(r.lamp[r.en == 1])) - {0, 1}:
            problems.append(f"{arm}_{seed}: enabling rows with lamp_on outside 0/1")
        for i in range(N_LIVES):
            btn = np.unique(r.a[(r.life == i) & (r.en == 1)])
            # Not an error: in buttons.py the non-enabling switch's lamp is
            # drawn at random and can be the enabling lamp too (p = 1/6), and
            # then both switches are flagged enabling. Counted, kept in.
            if len(btn) > 1:
                two_enabling[arm] += 1
            elif len(btn) == 0:
                no_enabling_press[arm] += 1
        spl = [le["splits"] for le in r.life_end]
        if np.any(np.diff(spl) < 0):
            problems.append(f"{arm}_{seed}: splits not cumulative {spl}")
        if arm.startswith("v11") and any(spl):
            problems.append(f"{arm}_{seed}: V11 arm has splits {spl}")
        if max(le["situations"] for le in r.life_end) > 16:
            problems.append(f"{arm}_{seed}: more than 16 situations")

    # same land per seed across the four arms: enabling button and the
    # button -> role map per life must match
    land_mismatch = 0
    for s in SEEDS:
        ref = None
        for arm in ARMS:
            r = runs[(arm, s)]
            sig = []
            for i in range(N_LIVES):
                m = r.life == i
                rm = {}
                for b, ro in zip(r.a[m], r.role[m]):
                    rm.setdefault(int(b), ro)
                enb = tuple(np.unique(r.a[m & (r.en == 1)]).tolist())
                sig.append((enb, tuple(sorted(rm.items()))))
            if ref is None:
                ref = sig
            else:
                for i in range(N_LIVES):
                    # compare enabling button; compare roles on buttons seen in both
                    if ref[i][0] and sig[i][0] and ref[i][0] != sig[i][0]:
                        land_mismatch += 1
                    d1, d2 = dict(ref[i][1]), dict(sig[i][1])
                    if any(d1[b] != d2[b] for b in set(d1) & set(d2)):
                        land_mismatch += 1

    # SHAM arms: are V12-SHAM and V11-SHAM action sequences identical?
    sham_same = 0
    for s in SEEDS:
        a1, a2 = runs[("v12-sham", s)], runs[("v11-sham", s)]
        if a1.n_rows == a2.n_rows and np.array_equal(a1.a, a2.a):
            sham_same += 1
    real_same = 0
    for s in SEEDS:
        a1, a2 = runs[("v12-real", s)], runs[("v11-real", s)]
        if a1.n_rows == a2.n_rows and np.array_equal(a1.a, a2.a):
            real_same += 1

    print(f"runs loaded: {len(runs)}; each with {N_LIVES} lives and "
          f"{N_LIVES} life_end entries: "
          f"{all(len(r.lives) == 5 and len(r.life_end) == 5 for r in runs.values())}")
    print(f"structural problems found: {len(problems)}")
    for p in problems[:30]:
        print("   ", p)
    print(f"rows per life == steps, t runs 1..steps in order, total_steps == "
          f"rows == sum(steps): {'yes' if not problems else 'see problems'}")
    tot = {a: int(sum(runs[(a, s)].total_steps for s in SEEDS)) for a in ARMS}
    print("total steps per arm:", tot)
    print("lives shorter than 3000 steps per arm (of 160):", short_lives)
    print(f"'survived' flag disagrees with steps == 3000 in {surv_mismatch} lives")
    print(f"NaN/None in rows (e_action, lp_sig): {n_nan_rows}; non-finite "
          f"numbers in 'lives': {n_nan_lives}")
    print(f"max |sum(lp_sig) - lives.lp_sum| per life: {lp_life_diff:.3g}; "
          f"per run vs lp_sum: {lp_run_diff:.3g}; "
          f"max |lp_sum/steps - lp_mean|: {lpmean_diff:.3g}")
    print(f"lp_sig min {lp_min:.4g}; e_action range [{e_min:.4g}, {e_max:.4g}]")
    print(f"roles seen: {sorted(roles_seen)}; lamp_on == -1 for roles "
          f"{sorted(lamp_neg_roles)}; lamp_on in 0/1 for roles {sorted(lamp_val_roles)}")
    print(f"enabling == 1 rows are all role 'switch' with lamp_on 0/1: "
          f"{'yes' if not [p for p in problems if 'enabling' in p] else 'no'}")
    print(f"lives where TWO switches carry enabling == 1 (both switches wired to the "
          f"enabling lamp; possible in buttons.py, p = 1/6 per life), per arm of 160: "
          f"{two_enabling}; kept in, as 'enabling == 1' defines the presses")
    print(f"lives with no enabling-switch press at all, per arm: {no_enabling_press}")
    print(f"same land per seed across the 4 arms (enabling button and role map "
          f"per life): mismatches {land_mismatch}")
    print(f"V12-SHAM vs V11-SHAM: identical button sequence in {sham_same}/32 seeds; "
          f"V12-REAL vs V11-REAL identical in {real_same}/32 seeds")
    print()

    def per_seed(arm, fn):
        return np.array([fn(runs[(arm, s)]) for s in SEEDS], float)

    # ------------------------------------------------------------------ P1
    def p1(r, off_any_t=False, return_n=False, single_only=False, n_sits=False):
        vals = []
        for i in range(N_LIVES):
            m = (r.life == i) & (r.en == 1) & (r.t > 1000)
            if single_only and len(np.unique(r.a[(r.life == i) & (r.en == 1)])) > 1:
                continue
            if n_sits:
                on = m & (r.lamp == 1)
                off = m & (r.lamp == 0)
                if on.sum() >= 10 and off.sum() >= 10:
                    vals.append(len(np.unique(r.sit[m])))
                continue
            on = m & (r.lamp == 1)
            off = m & (r.lamp == 0)
            if on.sum() >= 10 and off.sum() >= 10:
                if off_any_t:
                    off_src = (r.life == i) & (r.en == 1) & (r.lamp == 0)
                else:
                    off_src = off
                s_off = np.unique(r.sit[off_src])
                vals.append(float(np.isin(r.sit[on], s_off).mean()))
        if return_n:
            return len(vals)
        return float(np.mean(vals)) if vals else NAN

    print("=" * 78)
    print("P1  Told apart")
    print("=" * 78)
    print("Reading: presses = enabling==1 and t>1000 in a life; a life counts if it "
          "has >=10 lamp-on and >=10 lamp-off such presses; share = fraction of its "
          "lamp-on presses whose situation is among the situations of that life's "
          "lamp-off presses (also t>1000); seed value = mean over its counted lives.")
    p1v = {a: per_seed(a, p1) for a in ARMS}
    p1n = {a: per_seed(a, lambda r: p1(r, return_n=True)) for a in ARMS}
    for a in ARMS:
        print(f"  {a:9s}: seeds defined {int(np.isfinite(p1v[a]).sum())}/32, lives "
              f"counted {int(p1n[a].sum())}/160, mean share {nanmean(p1v[a]):.4f}")
    d1, ok1 = paired(p1v["v12-real"], p1v["v11-real"])
    r1 = boot_mean_ci(d1)
    v12_mean = nanmean(p1v["v12-real"])
    v12_mean_paired = float(p1v["v12-real"][ok1].mean()) if ok1.any() else NAN
    p1_pass = (v12_mean < 0.5) and (r1[2] < 0)
    print(f"  V12-REAL mean share: {v12_mean:.4f} (over its defined seeds); over the "
          f"paired seeds: {v12_mean_paired:.4f}; V11-REAL over paired seeds "
          f"{float(p1v['v11-real'][ok1].mean()):.4f}")
    print(f"  V12-REAL - V11-REAL: {fmt_ci(r1)}")
    print(f"  rule: V12 mean < 0.5 [{v12_mean < 0.5}] and CI upper < 0 [{r1[2] < 0}]"
          f"  -> P1 {pf(p1_pass)}")
    p1alt = {a: per_seed(a, lambda r: p1(r, off_any_t=True)) for a in ["v12-real", "v11-real"]}
    d1a, _ = paired(p1alt["v12-real"], p1alt["v11-real"])
    r1a = boot_mean_ci(d1a)
    print(f"  [other reading: lamp-off situation set from lamp-off presses at ANY step of "
          f"the life] V12 mean {nanmean(p1alt['v12-real']):.4f}; V12-V11 {fmt_ci(r1a)}; "
          f"would be {pf(nanmean(p1alt['v12-real']) < 0.5 and r1a[2] < 0)}")
    p1single = {a: per_seed(a, lambda r: p1(r, single_only=True)) for a in ["v12-real", "v11-real"]}
    d1b, _ = paired(p1single["v12-real"], p1single["v11-real"])
    r1b = boot_mean_ci(d1b)
    print(f"  [other reading: only lives with ONE enabling switch] V12 mean "
          f"{nanmean(p1single['v12-real']):.4f}; V12-V11 {fmt_ci(r1b)}; would be "
          f"{pf(nanmean(p1single['v12-real']) < 0.5 and r1b[2] < 0)}")
    d1s, _ = paired(p1v["v12-sham"], p1v["v11-sham"])
    print(f"  [beside] SHAM pair V12-SHAM - V11-SHAM: {fmt_ci(boot_mean_ci(d1s))}")
    for a in ["v12-real", "v11-real"]:
        ns = per_seed(a, lambda r: p1(r, n_sits=True))
        print(f"  [beside] {a}: mean distinct situations used by the enabling-switch "
              f"presses after step 1000, per counted life: {nanmean(ns):.2f}")
    print()

    # ------------------------------------------------------------------ P2
    def p2_rate(r, denom="after1000", num="after1000"):
        if num == "after1000":
            cnt = int(((r.en == 1) & (r.lamp == 1) & (r.t > 1000)).sum())
        else:
            cnt = int(((r.en == 1) & (r.lamp == 1)).sum())
        if denom == "after1000":
            liv = int(np.maximum(0, r.steps - 1000).sum())
        else:
            liv = int(r.steps.sum())
        return 1000.0 * cnt / liv if liv > 0 else NAN

    def p2_err(r, lo_incl=True, per_life=False):
        if lo_incl:
            win = (r.t >= 2000) & (r.t <= 3000)
        else:
            win = (r.t > 2000) & (r.t <= 3000)
        m = (r.en == 1) & (r.lamp == 1) & win
        if not m.any():
            return NAN
        if per_life:
            vals = [float(r.e[m & (r.life == i)].mean())
                    for i in range(N_LIVES) if (m & (r.life == i)).any()]
            return float(np.mean(vals))
        return float(r.e[m].mean())

    print("=" * 78)
    print("P2  Found")
    print("=" * 78)
    print("Part 1 reading: lamp-on enabling-switch presses with t>1000, per 1,000 "
          "living steps after step 1000 (denominator = sum over the 5 lives of "
          "max(0, steps-1000)); per seed over its 5 lives pooled.")
    rate = {a: per_seed(a, p2_rate) for a in ARMS}
    for a in ARMS:
        print(f"  {a:9s}: mean rate {nanmean(rate[a]):.3f} per 1,000 living steps "
              f"after step 1000")
    d2a, _ = paired(rate["v12-real"], rate["v11-real"])
    r2a = boot_mean_ci(d2a)
    p2a_pass = r2a[1] > 0
    print(f"  V12-REAL - V11-REAL: {fmt_ci(r2a, 3)}  -> CI lower > 0 [{p2a_pass}]")
    for lab, kw in [("numerator t>1000, denominator ALL living steps",
                     dict(denom="all", num="after1000")),
                    ("numerator all lamp-on enabling presses (any t), denominator all living steps",
                     dict(denom="all", num="all"))]:
        ra = {a: per_seed(a, lambda r, kw=kw: p2_rate(r, **kw)) for a in ["v12-real", "v11-real"]}
        dd, _ = paired(ra["v12-real"], ra["v11-real"])
        rr = boot_mean_ci(dd)
        print(f"  [other reading: {lab}] V12 {nanmean(ra['v12-real']):.3f}, V11 "
              f"{nanmean(ra['v11-real']):.3f}; V12-V11 {fmt_ci(rr, 3)}; "
              f"CI lower > 0 [{rr[1] > 0}]")
    print("Part 2 reading: mean e_action over all lamp-on enabling-switch presses with "
          "2000 <= t <= 3000, pooled over the seed's lives; seeds with such presses "
          "in both arms.")
    err = {a: per_seed(a, p2_err) for a in ARMS}
    for a in ARMS:
        print(f"  {a:9s}: seeds with such presses {int(np.isfinite(err[a]).sum())}/32, "
              f"mean error {nanmean(err[a]):.5f}")
    d2b, ok2b = paired(err["v12-real"], err["v11-real"])
    r2b = boot_mean_ci(d2b)
    p2b_pass = r2b[2] < 0
    print(f"  V12-REAL - V11-REAL: {fmt_ci(r2b, 5)}  -> CI upper < 0 [{p2b_pass}]")
    for lab, kw in [("per-life means averaged per seed", dict(per_life=True)),
                    ("window 2000 < t <= 3000", dict(lo_incl=False))]:
        ea = {a: per_seed(a, lambda r, kw=kw: p2_err(r, **kw)) for a in ["v12-real", "v11-real"]}
        dd, _ = paired(ea["v12-real"], ea["v11-real"])
        rr = boot_mean_ci(dd)
        print(f"  [other reading: {lab}] V12-V11 {fmt_ci(rr, 5)}; CI upper < 0 [{rr[2] < 0}]")
    p2_pass = p2a_pass and p2b_pass
    print(f"  -> P2 part 1 {pf(p2a_pass)}, part 2 {pf(p2b_pass)}: P2 {pf(p2_pass)}")
    dsr, _ = paired(rate["v12-sham"], rate["v11-sham"])
    dse, _ = paired(err["v12-sham"], err["v11-sham"])
    print(f"  [beside] SHAM pair rate V12-V11 {fmt_ci(boot_mean_ci(dsr), 3)}; "
          f"error V12-V11 {fmt_ci(boot_mean_ci(dse), 5)}")
    print()

    # ------------------------------------------------------------------ P3
    def p3(r):
        lev, fal = [], []
        n_keys = 0
        edge = 0
        for i in range(N_LIVES):
            m = r.life == i
            sit, a, e, lp = r.sit[m], r.a[m], r.e[m], r.lp[m]
            key = sit.astype(np.int64) * 1000 + a
            for k in np.unique(key):
                idx = np.nonzero(key == k)[0]
                if len(idx) < 160:
                    continue
                n_keys += 1
                nb = len(idx) // 40
                use = idx[: nb * 40]
                eb = e[use].reshape(nb, 40).mean(axis=1)
                lb = lp[use].reshape(nb, 40).mean(axis=1)
                for b in range(2, nb):
                    if eb[b - 2] <= 0:
                        edge += 1
                    # levelled: block b-1's error is less than 10% below b-2's
                    if eb[b - 1] > 0.9 * eb[b - 2]:
                        lev.append(lb[b])
                    else:
                        fal.append(lb[b])
        return (float(np.mean(lev)) if lev else NAN,
                float(np.mean(fal)) if fal else NAN, len(lev), len(fal), n_keys, edge)

    def report_p3(arm, label):
        res = [p3(runs[(arm, s)]) for s in SEEDS]
        lev = np.array([x[0] for x in res])
        fal = np.array([x[1] for x in res])
        nlev = sum(x[2] for x in res)
        nfal = sum(x[3] for x in res)
        nkeys = sum(x[4] for x in res)
        edge = sum(x[5] for x in res)
        d, ok = paired(lev, fal)
        rr = boot_mean_ci(d)
        ml, mf = float(lev[ok].mean()), float(fal[ok].mean())
        ratio_ok = ml < 0.5 * mf
        ci_ok = rr[2] < 0
        print(f"  {label}: keys with >=160 visits in a life {nkeys}; labelled blocks "
              f"levelled {nlev}, falling {nfal}; blocks with block i-2 error <= 0: {edge}")
        print(f"    seeds with both kinds: {int(ok.sum())}/32 (levelled defined "
              f"{int(np.isfinite(lev).sum())}, falling defined {int(np.isfinite(fal).sum())})")
        print(f"    mean progress per visit: levelled {ml:.5f}, falling {mf:.5f}, "
              f"ratio {ml / mf:.4f} (all defined seeds: levelled {nanmean(lev):.5f}, "
              f"falling {nanmean(fal):.5f})")
        print(f"    levelled - falling: {fmt_ci(rr, 5)}")
        print(f"    mean(levelled) < 0.5 x mean(falling) [{ratio_ok}], CI upper < 0 "
              f"[{ci_ok}] -> {pf(ratio_ok and ci_ok)}")
        return ratio_ok and ci_ok

    print("=" * 78)
    print("P3  Fade when learning levels off (V12-REAL)")
    print("=" * 78)
    print("Reading: per life, key = (situation, button); keys with >=160 visits; "
          "visits in time order cut into complete 40-visit blocks (a trailing partial "
          "block is dropped); block i>=2 is levelled if meanErr(i-1) > 0.9 x "
          "meanErr(i-2), else falling; seed value = mean lp_sig per visit over all "
          "its levelled (falling) blocks across keys and lives (all blocks are 40 "
          "visits, so per-visit mean = mean of block means); means and CI over seeds "
          "with both kinds.")
    p3_pass = report_p3("v12-real", "V12-REAL")
    print(f"  -> P3 {pf(p3_pass)}")
    print("  [beside] the same for V11-REAL:")
    report_p3("v11-real", "V11-REAL")
    print()

    # ------------------------------------------------------------------ P4
    print("=" * 78)
    print("P4  Nothing broken")
    print("=" * 78)
    prog = {a: per_seed(a, lambda r: r.lp_sum / r.total_steps) for a in ARMS}
    prog_alt = {a: per_seed(a, lambda r: float(np.mean([L["lp_mean"] for L in r.lives])))
                for a in ARMS}
    # a
    d4a, _ = paired(prog["v12-real"], prog["v12-sham"])
    r4a = boot_mean_ci(d4a)
    p4a = r4a[1] > 0
    print("a. reading: progress per step = run lp_sum / total_steps per seed.")
    print(f"   V12-REAL {nanmean(prog['v12-real']):.5f}, V12-SHAM "
          f"{nanmean(prog['v12-sham']):.5f}; REAL - SHAM {fmt_ci(r4a, 5)} -> "
          f"CI lower > 0: {pf(p4a)}")
    d4aa, _ = paired(prog_alt["v12-real"], prog_alt["v12-sham"])
    print(f"   [other reading: mean of per-life lp_mean] REAL - SHAM "
          f"{fmt_ci(boot_mean_ci(d4aa), 5)}")
    # b
    ratio_b = nanmean(prog["v12-sham"]) / nanmean(prog["v12-real"])
    p4b = nanmean(prog["v12-sham"]) <= 0.15 * nanmean(prog["v12-real"])
    ratio_b_alt = nanmean(prog_alt["v12-sham"]) / nanmean(prog_alt["v12-real"])
    print(f"b. mean SHAM / mean REAL progress per step (V12) = {ratio_b:.4f} "
          f"(<= 0.15?) -> {pf(p4b)}   [per-life lp_mean reading: {ratio_b_alt:.4f}]")
    # c
    spl = {a: per_seed(a, lambda r: r.life_end[-1]["splits"]) for a in ARMS}
    p4c = nanmean(spl["v12-sham"]) <= 1
    print(f"c. V12-SHAM mean splits per seed over its 5 lives = "
          f"{nanmean(spl['v12-sham']):.4f} (<= 1?) -> {pf(p4c)}   "
          f"[seeds with 0/1/2+ splits: {int((spl['v12-sham'] == 0).sum())}/"
          f"{int((spl['v12-sham'] == 1).sum())}/{int((spl['v12-sham'] >= 2).sum())}]")
    # d
    surv = {a: per_seed(a, lambda r: float(np.mean(r.steps == LIFE_LEN))) for a in ARMS}
    surv_flag = {a: per_seed(a, lambda r: float(np.mean([bool(L["survived"]) for L in r.lives])))
                 for a in ARMS}
    d4d, _ = paired(surv["v12-real"], surv["v11-real"])
    r4d = boot_mean_ci(d4d)
    p4d = r4d[1] > -0.05
    d4df, _ = paired(surv_flag["v12-real"], surv_flag["v11-real"])
    print(f"d. survival = share of a seed's 5 lives reaching 3000 steps. V12-REAL "
          f"{nanmean(surv['v12-real']):.4f}, V11-REAL {nanmean(surv['v11-real']):.4f}")
    print(f"   V12-REAL - V11-REAL: {fmt_ci(r4d)} -> CI lower > -0.05: {pf(p4d)}"
          f"   ['survived' flag gives {fmt_ci(boot_mean_ci(d4df))}]")
    # e
    meals = {a: per_seed(a, lambda r: float(np.mean([L["meals"] for L in r.lives]))) for a in ARMS}
    a12, a11 = meals["v12-real"], meals["v11-real"]
    ok = np.isfinite(a12) & np.isfinite(a11)
    a12, a11 = a12[ok], a11[ok]
    n = len(a12)
    rng = np.random.default_rng(0)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    rel_draws = (a12[idx] - a11[idx]).mean(axis=1) / a11[idx].mean(axis=1)
    rel_pt = float((a12 - a11).mean() / a11.mean())
    lo_e, hi_e = np.percentile(rel_draws, [2.5, 97.5])
    p4e = lo_e > -0.10
    r4e_fixed = boot_mean_ci((a12 - a11) / a11.mean())
    print(f"e. meals per life (mean over a seed's 5 lives). V12-REAL {a12.mean():.3f}, "
          f"V11-REAL {a11.mean():.3f}")
    print(f"   reading: (V12 - V11) / mean(V11) re-estimated in each bootstrap draw "
          f"(same resampled seeds for both): {rel_pt:.4f}  95% CI [{lo_e:.4f}, "
          f"{hi_e:.4f}]  n={n} -> CI lower > -0.10: {pf(p4e)}")
    print(f"   [other reading: per-seed differences divided by the fixed full-sample "
          f"mean(V11)] {fmt_ci(r4e_fixed)}; lower > -0.10 [{r4e_fixed[1] > -0.10}]")
    los = []
    for sd in range(1, 21):
        g = np.random.default_rng(sd)
        ix = g.integers(0, n, size=(N_BOOT, n))
        rd = (a12[ix] - a11[ix]).mean(axis=1) / a11[ix].mean(axis=1)
        los.append(float(np.percentile(rd, 2.5)))
    print(f"   [beside, Monte Carlo check only; the rule uses default_rng(0)] lower bound "
          f"with rng seeds 1..20: min {min(los):.4f}, median {np.median(los):.4f}, "
          f"max {max(los):.4f}; above -0.10 in {sum(x > -0.10 for x in los)}/20")
    p4_pass = p4a and p4b and p4c and p4d and p4e
    print(f"-> P4 a {pf(p4a)}, b {pf(p4b)}, c {pf(p4c)}, d {pf(p4d)}, e {pf(p4e)}: "
          f"P4 {pf(p4_pass)}")
    print()

    # ------------------------------------------------------------- verdict
    print("=" * 78)
    print("VERDICT")
    print("=" * 78)
    allp = p1_pass and p2_pass and p3_pass and p4_pass
    print(f"P1 {pf(p1_pass)} | P2 {pf(p2_pass)} (part 1 {pf(p2a_pass)}, part 2 "
          f"{pf(p2b_pass)}) | P3 {pf(p3_pass)} | P4 {pf(p4_pass)} (a {pf(p4a)}, "
          f"b {pf(p4b)}, c {pf(p4c)}, d {pf(p4d)}, e {pf(p4e)})")
    print("v1.2 ADOPTED into the default brain" if allp else
          "v1.2 NOT adopted: stays off (failed rules reported as they are)")
    print()

    # -------------------------------------------------------------- beside
    print("=" * 78)
    print("REPORTED BESIDE (no pass/fail)")
    print("=" * 78)
    print(f"{'arm':9s} {'splits/seed':>11s} {'situations@end':>14s} {'seeds hit 16':>12s} "
          f"{'survival':>8s} {'meals/life':>10s} {'prog/step':>9s} {'buttons tried':>13s}")
    for a in ARMS:
        sit_end = per_seed(a, lambda r: r.life_end[-1]["situations"])
        hit16 = int(sum(max(le["situations"] for le in runs[(a, s)].life_end) >= 16
                        for s in SEEDS))
        bt = per_seed(a, lambda r: float(np.mean([L["buttons_tried"] for L in r.lives])))
        print(f"{a:9s} {nanmean(spl[a]):11.3f} {nanmean(sit_end):14.3f} {hit16:12d} "
              f"{nanmean(surv[a]):8.4f} {nanmean(meals[a]):10.3f} "
              f"{nanmean(prog[a]):9.5f} {nanmean(bt):13.3f}")
    print("splits per life (mean over seeds, life 1..5), from cumulative life_end:")
    for a in ["v12-real", "v12-sham"]:
        inc = np.array([np.diff([0] + [le["splits"] for le in runs[(a, s)].life_end])
                        for s in SEEDS], float)
        print(f"  {a:9s}: " + ", ".join(f"{x:.3f}" for x in inc.mean(axis=0)))
    print("first split (first learning step, counted over the whole run, whose "
          "situation id is not 0; V12 starts with one situation, id 0):")
    for a in ["v12-real", "v12-sham"]:
        firsts = []
        for s in SEEDS:
            r = runs[(a, s)]
            nz = np.nonzero(r.sit != 0)[0]
            if len(nz):
                firsts.append(int(nz[0]) + 1)
        if firsts:
            print(f"  {a:9s}: seeds with a split {len(firsts)}/32; first-split step "
                  f"median {np.median(firsts):.0f}, min {min(firsts)}, max {max(firsts)}")
        else:
            print(f"  {a:9s}: no seed split")
    print("progress paid per step by button role (mean lp_sig over all rows of that role):")
    for a in ARMS:
        parts = []
        for ro in ["feeder", "switch", "noise", "nothing"]:
            num = sum(float(runs[(a, s)].lp[runs[(a, s)].role == ro].sum()) for s in SEEDS)
            den = sum(int((runs[(a, s)].role == ro).sum()) for s in SEEDS)
            parts.append(f"{ro} {num / den:.4f}" if den else f"{ro} -")
        print(f"  {a:9s}: " + ", ".join(parts))
    print("visits per situation (mean over seeds of rows / distinct situation ids used "
          "in the run):")
    for a in ARMS:
        v = per_seed(a, lambda r: r.n_rows / len(np.unique(r.sit)))
        print(f"  {a:9s}: {nanmean(v):.1f}")
    print("enabling-switch presses after step 1000, per seed (mean): lamp-on / lamp-off")
    for a in ARMS:
        on = per_seed(a, lambda r: ((r.en == 1) & (r.t > 1000) & (r.lamp == 1)).sum())
        off = per_seed(a, lambda r: ((r.en == 1) & (r.t > 1000) & (r.lamp == 0)).sum())
        print(f"  {a:9s}: {nanmean(on):.1f} / {nanmean(off):.1f}")
    print("separation vs fragmentation (code distances): not computable from the raw "
          "rows (no codes stored); not reported here.")


if __name__ == "__main__":
    main()
