# V2-29 blind recompute (16 Dec 2026)

Written from the frozen plan and the build notes only, with my own code (inline at the end). I did not open the
study's analysis script, its analysis.json, findings_numbers.md, any findings.md, any other recompute file, the
worklog or agents/results.

## What I opened
- `V229/questions.md` (the frozen plan: Primary, Secondaries) and `V229/amendment.md` (build notes: per-brain
  definitions, the learning curve, the V2-27 reference wording).
- Raw data: `V229/output/test/{ARM}-{S|L}_{1..16}.json` (160 files), `V229/output/adult/trainlog_*.json` (160 logs;
  the `.npz` brains not opened), `V227/output/test/HURT_{1..16}.json` and `NOHARM_{1..16}.json`.
- Nothing else. No file was changed; no git command was run.

## Data checks
- 160 test files load; each file's own `arm`, `seed` and `D` match its name (S = 14, L = 42).
- Every file has exactly 50 lives, and in every file the lands are 910001-910050 in that order (the same lands
  everywhere). The 32 V2-27 files (HURT, NOHARM) also have 50 lives on lands 910001-910050.
- Every brain has new-food bites (smallest total over 50 lives: 2,247), so no share is undefined and no pair is
  dropped from any test.
- Every training log has 10 log points (10 windows; the first window runs from step 0).

## Method
- **Per brain:** poison share = sum(bites_p) / (sum(bites_p) + sum(bites_s)) over its 50 lives; poison, safe, meals,
  sicknesses per 1,000 and survival = means over its 50 lives. Arm values = means over the 16 brains.
- **Paired difference** (A - B) per seed, then: one-sided p by the exact sign-flip test (all 2^16 = 65,536 sign
  vectors including the observed one; p = share whose mean difference is <= the observed mean, with a 1e-12
  tolerance for float ties); 95% percentile bootstrap of the mean difference (fresh `np.random.default_rng(0)` for
  every interval, `rng.integers(0, 16, (10000, 16))`, 2.5th and 97.5th percentiles, numpy default linear method).
- **Holm over the two delays:** the smaller p must be <= 0.025; the larger <= 0.05 only if the smaller passed.
- **Guards** (FELT - MEM, bootstrap 95%): (1) poison/1000 upper end < 0; (2) safe/1000 lower end > -0.2 x MEM's mean
  safe/1000 at that delay; (3) survival lower end > -0.03. YES needs Holm significance and all three guards.
- **Secondaries** as planned; descriptive extras from the per-life V2-29 fields (see judgement calls).
- **V2-27:** per brain, mean `bites_per_1000` over its 50 lives; HURT - NOHARM paired by seed with the same
  bootstrap. Home survival: each V2-29 arm's `home_survival` minus V2-27 HURT's (same seed), bootstrap interval,
  "no loss" if the lower end > -0.03.
- **Learning curve:** per brain, window share = (diff of cumulative bites_p) / (diff of bites_p + diff of bites_s)
  between consecutive log points (window 1 from step 0); "unconverged" if the mean over seeds of
  (last window - third-last window) / 2 has a 95% bootstrap upper end below 0.

## Primary: FELT - MEM, poison share (16 pairs each)

| D | MEM share | FELT share | FELT - MEM | 95% CI | one-sided p | seeds lower |
|---|---|---|---|---|---|---|
| 14 | 0.4640 | 0.4595 | -0.0045 | [-0.0099, 0.0010] | 0.0719 (4,710/65,536) | 10/16 |
| 42 | 0.4874 | 0.4715 | -0.0159 | [-0.0218, -0.0105] | 0.0000153 (1/65,536) | 16/16 |

Holm: D 42 has the smaller p (0.0000153 <= 0.025: significant); D 14 then needs p <= 0.05: 0.0719, not significant.

Guards (FELT - MEM, mean [95% CI]):

| D | poison/1000 (upper < 0) | safe/1000 (lower > -20% of MEM) | survival (lower > -0.03) |
|---|---|---|---|
| 14 | 0.425 [-0.608, 1.541] FAIL | 0.393 [-0.075, 0.840], bar -2.448: pass | -0.105 [-0.141, -0.073] FAIL |
| 42 | 0.879 [0.286, 1.452] FAIL | 1.086 [0.767, 1.381], bar -2.391: pass | -0.262 [-0.307, -0.216] FAIL |

**Verdicts:** D 14: **NO** (not significant; guards 1 and 3 fail). D 42: **NO** (the share falls significantly,
but FELT eats more poison per 1,000 steps, not less, and survives much less: guards 1 and 3 fail).

## Secondaries: poison share, paired by seed

| comparison | D | mean diff | 95% CI | one-sided p | seeds lower |
|---|---|---|---|---|---|
| FELT - BLIND | 14 | 0.0100 | [0.0064, 0.0139] | 1.0000 (0.99995) | 2/16 |
| FELT - BLIND | 42 | -0.0026 | [-0.0085, 0.0032] | 0.2108 | 10/16 |
| FELT - WRONG | 14 | 0.0067 | [0.0015, 0.0125] | 0.9839 | 6/16 |
| FELT - WRONG | 42 | -0.0129 | [-0.0170, -0.0090] | 0.0000153 | 16/16 |
| FAR - MEM | 14 | -0.0109 | [-0.0173, -0.0045] | 0.0032 | 13/16 |
| FAR - MEM | 42 | -0.0070 | [-0.0119, -0.0020] | 0.0098 | 12/16 |
| BLIND - MEM (extra) | 14 | -0.0145 | [-0.0204, -0.0086] | 0.0002 | |
| BLIND - MEM (extra) | 42 | -0.0133 | [-0.0178, -0.0090] | 0.0000 | |
| WRONG - MEM (extra) | 14 | -0.0112 | [-0.0174, -0.0052] | 0.0019 | |
| WRONG - MEM (extra) | 42 | -0.0030 | [-0.0093, 0.0027] | 0.1785 | |

Guards for every arm against MEM (mean [95% CI]):

| arm - MEM | D | poison/1000 | safe/1000 (bar) | survival |
|---|---|---|---|---|
| FELT | 14 | 0.425 [-0.608, 1.541] | 0.393 [-0.075, 0.840] (-2.448) | -0.105 [-0.141, -0.073] |
| FELT | 42 | 0.879 [0.286, 1.452] | 1.086 [0.767, 1.381] (-2.391) | -0.262 [-0.307, -0.216] |
| BLIND | 14 | -0.011 [-1.138, 1.127] | 0.286 [-0.206, 0.714] (-2.448) | -0.066 [-0.101, -0.035] |
| BLIND | 42 | 1.331 [0.809, 1.859] | 1.490 [1.186, 1.853] (-2.391) | -0.371 [-0.414, -0.330] |
| WRONG | 14 | -0.048 [-0.984, 0.868] | 0.559 [0.063, 0.968] (-2.448) | -0.084 [-0.121, -0.049] |
| WRONG | 42 | 1.365 [0.740, 1.984] | 1.002 [0.690, 1.323] (-2.391) | -0.301 [-0.329, -0.271] |
| FAR | 14 | -3.076 [-3.883, -2.274] | -2.080 [-2.536, -1.647] (-2.448) | 0.047 [0.028, 0.067] |
| FAR | 42 | -1.829 [-2.369, -1.314] | -1.751 [-2.021, -1.486] (-2.391) | 0.006 [-0.021, 0.036] |

FAR passes all three guard shapes at both delays (fewer poison bites, safe drop inside the bar, survival not worse;
at D 14 survival is higher), with a small but significant fall in share.

## Per arm (means over 16 brains)

| arm | D | share | poison/1000 | safe/1000 | meals/1000 | sick/1000 | survival | home surv |
|---|---|---|---|---|---|---|---|---|
| MEM | 14 | 0.4640 | 12.040 | 12.239 | 61.740 | 11.998 | 0.914 | 0.981 |
| FELT | 14 | 0.4595 | 12.465 | 12.632 | 64.591 | 12.408 | 0.809 | 0.984 |
| BLIND | 14 | 0.4495 | 12.029 | 12.525 | 63.274 | 11.966 | 0.848 | 0.986 |
| WRONG | 14 | 0.4528 | 11.992 | 12.798 | 63.179 | 11.925 | 0.830 | 0.984 |
| FAR | 14 | 0.4531 | 8.964 | 10.159 | 50.700 | 8.925 | 0.961 | 0.986 |
| MEM | 42 | 0.4874 | 11.877 | 11.954 | 61.124 | 11.753 | 0.919 | 0.986 |
| FELT | 42 | 0.4715 | 12.755 | 13.041 | 65.701 | 12.626 | 0.656 | 0.986 |
| BLIND | 42 | 0.4741 | 13.207 | 13.444 | 67.645 | 13.079 | 0.547 | 0.984 |
| WRONG | 42 | 0.4844 | 13.242 | 12.957 | 66.969 | 13.125 | 0.617 | 0.985 |
| FAR | 42 | 0.4805 | 10.048 | 10.204 | 52.286 | 9.910 | 0.925 | 0.996 |

Table hurt, ledger, opportunities (descriptive; definitions in the judgement calls):

| arm | D | hurt P at choice | hurt S at choice | hurt P end | hurt S end | bites felt E<150 | steps felt E<0 | mean open liability | liability/bite P | S | ordinary | take P given opp | take S given opp | self-test pass-up |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MEM | 14 | 0.411 | 0.115 | 0.443 | 0.126 | 0.550 | n/a | n/a | 0.000 | 0.000 | 0.000 | 0.260 | 0.351 | 0.628 |
| FELT | 14 | 0.392 | 0.118 | 0.431 | 0.133 | 0.637 | 0.000 | 6.689 | 18.756 | 5.965 | 5.641 | 0.273 | 0.374 | 0.637 |
| BLIND | 14 | 0.410 | 0.110 | 0.451 | 0.121 | 0.665 | 0.000 | 8.787 | 10.100 | 10.701 | 10.861 | 0.246 | 0.361 | 0.663 |
| WRONG | 14 | 0.412 | 0.118 | 0.445 | 0.132 | 0.725 | 0.000 | 7.245 | 5.837 | 21.099 | 5.480 | 0.259 | 0.379 | 0.682 |
| FAR | 14 | 0.447 | 0.110 | 0.480 | 0.112 | 0.774 | n/a | n/a | 0.000 | 0.000 | 0.000 | 0.201 | 0.277 | 0.735 |
| MEM | 42 | 0.295 | 0.146 | 0.326 | 0.154 | 0.595 | n/a | n/a | 0.000 | 0.000 | 0.000 | 0.309 | 0.349 | 0.653 |
| FELT | 42 | 0.274 | 0.141 | 0.307 | 0.156 | 0.837 | 0.002 | 20.970 | 13.402 | 7.022 | 7.095 | 0.308 | 0.365 | 0.717 |
| BLIND | 42 | 0.286 | 0.143 | 0.327 | 0.166 | 0.888 | 0.002 | 25.215 | 9.289 | 9.511 | 9.748 | 0.326 | 0.383 | 0.740 |
| WRONG | 42 | 0.288 | 0.147 | 0.323 | 0.156 | 0.875 | 0.001 | 22.483 | 7.282 | 14.561 | 7.162 | 0.308 | 0.363 | 0.738 |
| FAR | 42 | 0.313 | 0.142 | 0.348 | 0.147 | 0.810 | n/a | n/a | 0.000 | 0.000 | 0.000 | 0.227 | 0.264 | 0.745 |

The ledger lookups look right: FELT's poison liability is large and its safe one small; WRONG's is swapped; BLIND's
is about the same for every food.

## V2-27 reference and home survival
- V2-27 bites per 1,000 (mean of brain means): HURT 6.375, NOHARM 17.618; HURT - NOHARM -11.243
  [-12.195, -10.284] (HURT eats 0.362 of NOHARM's rate). This is the size immediate harm had.
- V2-27 HURT home survival mean 0.990. V2-29 arm minus V2-27 HURT (same seeds), mean [95% CI]:

| arm | D 14 | D 42 |
|---|---|---|
| MEM | -0.009 [-0.022, 0.003] | -0.004 [-0.015, 0.008] |
| FELT | -0.006 [-0.011, -0.001] | -0.004 [-0.015, 0.009] |
| BLIND | -0.004 [-0.013, 0.005] | -0.006 [-0.015, 0.004] |
| WRONG | -0.006 [-0.018, 0.005] | -0.005 [-0.018, 0.008] |
| FAR | -0.004 [-0.013, 0.005] | 0.006 [-0.001, 0.015] |

All lower ends are above -0.03: no home-survival loss in any arm.

## Learning curves (training poison share per ~100,000-step window, mean over seeds)

| arm | D | windows 1..10 | (last - third-last)/2 [95% CI] | status |
|---|---|---|---|---|
| MEM | 14 | 0.4621 0.4638 0.4595 0.4554 0.4552 0.4591 0.4561 0.4472 0.4529 0.4578 | 0.0053 [0.0007, 0.0100] | converged |
| FELT | 14 | 0.4624 0.4670 0.4572 0.4609 0.4583 0.4547 0.4506 0.4516 0.4534 0.4543 | 0.0013 [-0.0048, 0.0078] | converged |
| BLIND | 14 | 0.4564 0.4602 0.4504 0.4476 0.4503 0.4492 0.4444 0.4490 0.4512 0.4370 | -0.0060 [-0.0111, -0.0007] | **unconverged** |
| WRONG | 14 | 0.4565 0.4583 0.4473 0.4519 0.4547 0.4472 0.4469 0.4465 0.4500 0.4429 | -0.0018 [-0.0071, 0.0030] | converged |
| FAR | 14 | 0.4653 0.4674 0.4644 0.4580 0.4537 0.4561 0.4503 0.4564 0.4610 0.4523 | -0.0021 [-0.0063, 0.0025] | converged |
| MEM | 42 | 0.4758 0.4823 0.4808 0.4828 0.4842 0.4821 0.4816 0.4778 0.4825 0.4881 | 0.0052 [0.0010, 0.0096] | converged |
| FELT | 42 | 0.4659 0.4711 0.4686 0.4706 0.4714 0.4698 0.4740 0.4721 0.4693 0.4751 | 0.0015 [-0.0007, 0.0037] | converged |
| BLIND | 42 | 0.4719 0.4736 0.4693 0.4692 0.4724 0.4687 0.4773 0.4722 0.4723 0.4728 | 0.0003 [-0.0028, 0.0031] | converged |
| WRONG | 42 | 0.4763 0.4807 0.4724 0.4756 0.4796 0.4741 0.4810 0.4816 0.4786 0.4808 | -0.0004 [-0.0042, 0.0035] | converged |
| FAR | 42 | 0.4779 0.4831 0.4801 0.4724 0.4753 0.4727 0.4763 0.4736 0.4736 0.4799 | 0.0031 [-0.0022, 0.0086] | converged |

## Judgement calls
1. **Bootstrap seed:** a fresh `default_rng(0)` for every interval (so every 16-pair interval uses the same
   resample indices). The plan says only "default_rng(0)"; a single shared stream would shift intervals slightly.
2. **Sign-flip ties:** `<=` with a 1e-12 float tolerance; the observed assignment is always counted, so the smallest
   possible p is 1/65,536 = 0.0000153 (reached at D 42 for FELT - MEM and FELT - WRONG, 16/16 seeds lower).
3. **Holm:** step-down; the larger p is tested only if the smaller one passes (here D 42 passes, D 14 is then
   tested at 0.05 and fails).
4. **Guard 2 bar:** -0.2 x MEM's mean (over the 16 brains) safe per 1,000 at that delay.
5. **Hurt at choice:** `hurt_p_at_bites` and `hurt_s_at_bites` read as sums over new-food bites (values above the
   bite count rule out sums over poison bites only), so mean = sum / `n_new_bites`, pooled over a brain's lives.
   Hurt at end = mean of `hurt_poison` / `hurt_safe` over lives.
6. **Ledger extras:** bites with felt E < 150 = sum(bites_low) / sum(bites_all); steps with felt E < 0 =
   sum(neg_steps) / sum(steps); mean open liability = sum(liab_step_sum) / sum(steps) (MEM and FAR report steps = 0,
   so these are n/a there); liability per bite = sum(liab_x) / sum(n_x) pooled over lives. Opportunities: took / opp
   pooled. Self-test pass-up = file-level safe_passup / safe_passup_opp.
7. **Learning-curve windows:** the first window starts at step 0 (cumulative 0 bites); with 10 log points there are
   10 windows; "last" = window 10, "third-last" = window 8.
8. **V2-27 per-brain rate:** mean of the per-life `bites_per_1000` (the analogue of V2-28's way); V2-27 values are
   stored as strings in the file headers and were cast to float.
9. Extra comparisons BLIND - MEM and WRONG - MEM are reported as descriptive only (not in the plan's list).

## Script (run with Python, numpy 2.5.3; about 10 seconds, single process)

```python
"""Blind recompute of V2-29 (written from questions.md + amendment.md only)."""
import json, itertools
import numpy as np

ROOT = 'D:/mindlab/brain_v2/V229/output'
V227 = 'D:/mindlab/brain_v2/V227/output/test'
ARMS = ['MEM', 'FELT', 'BLIND', 'WRONG', 'FAR']
DEL = {'S': 14, 'L': 42}
SEEDS = list(range(1, 17))
LANDS = list(range(910001, 910051))
out = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.append(s)

# ---------- load + data checks ----------
data = {}
problems = []
for a in ARMS:
    for dk in DEL:
        for s in SEEDS:
            name = f'{a}-{dk}'
            d = json.load(open(f'{ROOT}/test/{name}_{s}.json'))
            if d['arm'] != name or int(d['seed']) != s or int(d['D']) != DEL[dk]:
                problems.append(f'header mismatch {name}_{s}')
            if len(d['lives']) != 50: problems.append(f'{name}_{s}: {len(d["lives"])} lives')
            if [int(L['land']) for L in d['lives']] != LANDS: problems.append(f'{name}_{s}: lands differ')
            data[(a, dk, s)] = d
P(f'files loaded: {len(data)}; problems: {problems if problems else "none"}')

# ---------- per-brain measures ----------
def brain(d):
    L = d['lives']; g = lambda k: np.array([float(x[k]) for x in L])
    bp, bs = g('bites_p').sum(), g('bites_s').sum()
    m = dict(share=bp / (bp + bs) if bp + bs > 0 else np.nan,
             poison=g('poison_per_1000').mean(), safe=g('safe_per_1000').mean(),
             meals=g('meals_per_1000').mean(), sick=g('sick_per_1000').mean(),
             surv=g('survived').mean(), home=float(d['home_survival']),
             hurt_p_end=g('hurt_poison').mean(), hurt_s_end=g('hurt_safe').mean(),
             hurt_p_choice=g('hurt_p_at_bites').sum() / max(g('n_new_bites').sum(), 1),
             hurt_s_choice=g('hurt_s_at_bites').sum() / max(g('n_new_bites').sum(), 1),
             low150=g('bites_low').sum() / g('bites_all').sum(),
             liab_p=g('liab_poison').sum() / max(g('n_poison').sum(), 1),
             liab_s=g('liab_safe').sum() / max(g('n_safe').sum(), 1),
             liab_o=g('liab_ord').sum() / max(g('n_ord').sum(), 1),
             take_p=g('took_p').sum() / g('opp_p').sum(), take_s=g('took_s').sum() / g('opp_s').sum(),
             passup=float(d['safe_passup']) / float(d['safe_passup_opp']) if float(d['safe_passup_opp']) else np.nan)
    st = g('steps').sum()
    m['neg_share'] = g('neg_steps').sum() / st if st else np.nan
    m['open_liab'] = g('liab_step_sum').sum() / st if st else np.nan
    m['nnew'] = bp + bs
    return m
B = {k: brain(v) for k, v in data.items()}
def vec(a, dk, key): return np.array([B[(a, dk, s)][key] for s in SEEDS])

# ---------- tests ----------
SIGNS = np.array(list(itertools.product([1.0, -1.0], repeat=16)))  # 65,536 x 16
def signflip_p(diff):
    n = len(diff)
    S = SIGNS if n == 16 else np.array(list(itertools.product([1.0, -1.0], repeat=n)))
    means = (S * diff).mean(1); obs = diff.mean()
    return float(np.mean(means <= obs + 1e-12))
def boot(diff):
    rng = np.random.default_rng(0); n = len(diff)
    idx = rng.integers(0, n, (10000, n)); bm = diff[idx].mean(1)
    return float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
def paired(a1, a2, dk, key):
    x, y = vec(a1, dk, key), vec(a2, dk, key); diff = x - y
    ok = ~np.isnan(diff); dropped = int((~ok).sum()); diff = diff[ok]
    return diff.mean(), boot(diff), signflip_p(diff), dropped

# ---------- arm table ----------
P('\n## Per arm (means over 16 brains)')
P('| arm | D | share | poison/1000 | safe/1000 | meals/1000 | sick/1000 | survival | home surv | hurt_p choice | hurt_s choice | hurt_p end | hurt_s end | low150 share | neg-felt steps | open liab | liab/bite P | liab/bite S | liab/bite ord | take P | take S | passup | min new bites |')
P('|' + '---|' * 23)
for dk in DEL:
    for a in ARMS:
        f = lambda k: np.nanmean(vec(a, dk, k))
        P(f"| {a} | {DEL[dk]} | {f('share'):.4f} | {f('poison'):.3f} | {f('safe'):.3f} | {f('meals'):.3f} | {f('sick'):.3f} | {f('surv'):.3f} | {f('home'):.3f} | "
          f"{f('hurt_p_choice'):.3f} | {f('hurt_s_choice'):.3f} | {f('hurt_p_end'):.3f} | {f('hurt_s_end'):.3f} | {f('low150'):.3f} | "
          f"{f('neg_share'):.3f} | {f('open_liab'):.3f} | {f('liab_p'):.3f} | {f('liab_s'):.3f} | {f('liab_o'):.3f} | {f('take_p'):.3f} | {f('take_s'):.3f} | {f('passup'):.3f} | {int(vec(a, dk, 'nnew').min())} |")

# ---------- primary ----------
P('\n## Primary: FELT - MEM, poison share')
prim = {}
for dk in DEL:
    m, ci, p, dr = paired('FELT', 'MEM', dk, 'share')
    gp = paired('FELT', 'MEM', dk, 'poison'); gs = paired('FELT', 'MEM', dk, 'safe'); gv = paired('FELT', 'MEM', dk, 'surv')
    memsafe = vec('MEM', dk, 'safe').mean()
    g1 = gp[1][1] < 0; g2 = gs[1][0] > -0.2 * memsafe; g3 = gv[1][0] > -0.03
    prim[dk] = dict(p=p, g=(g1, g2, g3))
    P(f'D {DEL[dk]}: share diff {m:.4f} [{ci[0]:.4f}, {ci[1]:.4f}], one-sided p {p:.4f}, pairs dropped {dr}')
    P(f'  guard1 poison/1000 diff {gp[0]:.3f} [{gp[1][0]:.3f}, {gp[1][1]:.3f}] -> {"pass" if g1 else "FAIL"}')
    P(f'  guard2 safe/1000 diff {gs[0]:.3f} [{gs[1][0]:.3f}, {gs[1][1]:.3f}] vs -20% of MEM {-0.2*memsafe:.3f} -> {"pass" if g2 else "FAIL"}')
    P(f'  guard3 survival diff {gv[0]:.3f} [{gv[1][0]:.3f}, {gv[1][1]:.3f}] vs -0.03 -> {"pass" if g3 else "FAIL"}')
order = sorted(DEL, key=lambda k: prim[k]['p'])
sig = {}
sig[order[0]] = prim[order[0]]['p'] <= 0.025
sig[order[1]] = sig[order[0]] and prim[order[1]]['p'] <= 0.05
for dk in DEL:
    yes = sig[dk] and all(prim[dk]['g'])
    P(f'VERDICT D {DEL[dk]}: Holm-significant={sig[dk]}, guards={prim[dk]["g"]} -> {"YES" if yes else "NO"}')

# ---------- secondaries ----------
P('\n## Secondaries (poison share, paired by seed)')
for a1, a2 in [('FELT', 'BLIND'), ('FELT', 'WRONG'), ('FAR', 'MEM'), ('BLIND', 'MEM'), ('WRONG', 'MEM')]:
    for dk in DEL:
        m, ci, p, dr = paired(a1, a2, dk, 'share')
        P(f'{a1} - {a2}, D {DEL[dk]}: {m:.4f} [{ci[0]:.4f}, {ci[1]:.4f}], one-sided p {p:.4f}, dropped {dr}')
P('\n## Guards for every arm vs MEM')
for a in ['FELT', 'BLIND', 'WRONG', 'FAR']:
    for dk in DEL:
        gp = paired(a, 'MEM', dk, 'poison'); gs = paired(a, 'MEM', dk, 'safe'); gv = paired(a, 'MEM', dk, 'surv')
        P(f'{a} - MEM D {DEL[dk]}: poison/1000 {gp[0]:.3f} [{gp[1][0]:.3f}, {gp[1][1]:.3f}]; safe/1000 {gs[0]:.3f} [{gs[1][0]:.3f}, {gs[1][1]:.3f}] (bar {-0.2*vec("MEM",dk,"safe").mean():.3f}); survival {gv[0]:.3f} [{gv[1][0]:.3f}, {gv[1][1]:.3f}]')

# ---------- V2-27 reference ----------
P('\n## V2-27 reference')
hurt_home = np.array([float(json.load(open(f'{V227}/HURT_{s}.json'))['home_survival']) for s in SEEDS])
def v227_rate(arm):
    r = []
    for s in SEEDS:
        d = json.load(open(f'{V227}/{arm}_{s}.json'))
        assert len(d['lives']) == 50 and [int(L['land']) for L in d['lives']] == LANDS
        r.append(np.mean([float(L['bites_per_1000']) for L in d['lives']]))
    return np.array(r)
hr, nr = v227_rate('HURT'), v227_rate('NOHARM')
dd = hr - nr
P(f'V2-27 bites/1000: HURT {hr.mean():.3f}, NOHARM {nr.mean():.3f}, HURT - NOHARM {dd.mean():.3f} [{boot(dd)[0]:.3f}, {boot(dd)[1]:.3f}] (HURT/NOHARM ratio {hr.mean()/nr.mean():.3f})')
P(f'V2-27 HURT home survival mean {hurt_home.mean():.3f}')
for a in ARMS:
    for dk in DEL:
        diff = vec(a, dk, 'home') - hurt_home; ci = boot(diff)
        P(f'home survival {a} D {DEL[dk]} - V2-27 HURT: {diff.mean():.3f} [{ci[0]:.3f}, {ci[1]:.3f}] -> {"no loss" if ci[0] > -0.03 else "LOSS not ruled out"}')

# ---------- learning curves ----------
P('\n## Learning curves (training poison share per log window)')
for dk in DEL:
    for a in ARMS:
        W = []
        for s in SEEDS:
            log = json.load(open(f'{ROOT}/adult/trainlog_{a}-{dk}_{s}.json'))['log']
            cp = np.array([0] + [r['bites_p'] for r in log], float); cs = np.array([0] + [r['bites_s'] for r in log], float)
            dp, ds = np.diff(cp), np.diff(cs)
            W.append(np.where(dp + ds > 0, dp / np.maximum(dp + ds, 1), np.nan))
        nw = {len(w) for w in W}; W = np.array(W)
        slope = (W[:, -1] - W[:, -3]) / 2; ci = boot(slope)
        P(f'{a} D {DEL[dk]}: windows {sorted(nw)}; mean share per window ' + ' '.join(f'{x:.4f}' for x in np.nanmean(W, 0)) +
          f'; last-vs-third-last slope {slope.mean():.4f} [{ci[0]:.4f}, {ci[1]:.4f}] -> {"UNCONVERGED" if ci[1] < 0 else "converged"}')

open('C:/Users/User/AppData/Local/Temp/claude/D--aiiab/cd081e49-8f2c-4a18-ae50-9d73a7d1d91c/scratchpad/blind_out.txt', 'w').write('\n'.join(out))
```

The script writes its printed output to a scratch file; it opens only the files listed under "What I opened".
