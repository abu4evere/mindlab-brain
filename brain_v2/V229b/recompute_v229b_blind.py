"""Blind recompute of V2-29b from questions.md + amendment.md (+ V2-29's deferred definitions)."""
import json, os, glob, math
import numpy as np

B = 'D:/mindlab/brain_v2/V229b/output'
V29 = 'D:/mindlab/brain_v2/V229/output'
SEEDS = list(range(1, 17))
ARMS = ['MEM', 'FELT', 'HAZ', 'HAZF']      # FELT = MEM-FELT, HAZF = HAZ-FELT
DEL = {'S': 14, 'L': 42}
out = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.append(s)

# ---------------- data checks ----------------
P('## file counts')
for sub, pat in [('test', '*.json'), ('adult', '*.npz'), ('adult', 'trainlog_*.json'), ('repro', '*.npz'),
                 ('repro', 'trainlog_*.json'), ('logs', '*.out')]:
    P(sub, pat, len(glob.glob(f'{B}/{sub}/{pat}')))

T = {}
bad = []
for a in ARMS:
    for d in 'SL':
        for s in SEEDS:
            f = f'{B}/test/{a}-{d}_{s}.json'
            if not os.path.exists(f):
                bad.append(('missing', f)); continue
            T[(a, d, s)] = json.load(open(f))
P('test files loaded', len(T), 'missing', len(bad), bad[:3])

nl = {k: len(v['lives']) for k, v in T.items()}
P('lives per test file: min', min(nl.values()), 'max', max(nl.values()))
lands0 = [l['land'] for l in T[('MEM', 'S', 1)]['lives']]
same = all([l['land'] for l in v['lives']] == lands0 for v in T.values())
P('same lands in same order in every file:', same, 'first/last', lands0[0], lands0[-1])
# header consistency
hdr_bad = [k for k, v in T.items() if v['seed'] != k[2] or v['D'] != DEL[k[1]] or v['arm'] != f'{k[0]}-{k[1]}']
P('header mismatches (arm/seed/D):', hdr_bad)
P('felt field per arm:', {a: sorted({T[(a, d, s)]['felt'] for d in 'SL' for s in SEEDS}) for a in ARMS})
# NaN / None
nan = 0; nonnum = 0
for v in T.values():
    for l in v['lives']:
        for kk, x in l.items():
            if x is None: nonnum += 1
            elif isinstance(x, float) and not math.isfinite(x): nan += 1
    for kk in ['home_survival', 'safe_passup', 'safe_passup_opp']:
        x = v.get(kk)
        if x is None or (isinstance(x, float) and not math.isfinite(x)): nan += 1
P('NaN/inf values:', nan, ' None values:', nonnum)
# internal consistency
inc = 0; tot = 0
for v in T.values():
    for l in v['lives']:
        tot += 1
        if l['n_new_bites'] != l['bites_p'] + l['bites_s']: inc += 1
P('lives where n_new_bites != bites_p + bites_s:', inc, 'of', tot)
inc2 = sum(1 for v in T.values() for l in v['lives']
           if abs(l['poison_per_1000'] - 1000 * l['bites_p'] / l['t']) > 1e-9
           or abs(l['safe_per_1000'] - 1000 * l['bites_s'] / l['t']) > 1e-9
           or abs(l['meals_per_1000'] - 1000 * l['meals'] / l['t']) > 1e-9)
P('lives where per-1000 rates != 1000*count/t:', inc2)
zero_new = [(k, sum(l['n_new_bites'] for l in v['lives'])) for k, v in T.items()
            if sum(l['n_new_bites'] for l in v['lives']) == 0]
P('brains with no new-food bites over 50 lives:', zero_new)

# ---------------- reuse check ----------------
P('\n## reuse check')
def npz_eq(f1, f2):
    a, b = np.load(f1), np.load(f2)
    if sorted(a.files) != sorted(b.files): return False
    return all(a[k].shape == b[k].shape and a[k].dtype == b[k].dtype and
               np.array_equal(a[k], b[k]) and a[k].tobytes() == b[k].tobytes() for k in a.files)
for a in ['MEM', 'FELT']:
    for d in 'SL':
        for s in [1, 2]:
            r = f'{B}/repro/{a}-{d}_{s}.npz'; o = f'{V29}/adult/{a}-{d}_{s}.npz'
            byte = open(r, 'rb').read() == open(o, 'rb').read()
            tr = json.load(open(f'{B}/repro/trainlog_{a}-{d}_{s}.json'))
            to = json.load(open(f'{V29}/adult/trainlog_{a}-{d}_{s}.json'))
            strip = lambda t: [{k: v for k, v in e.items() if k != 'seconds'} for e in t['log']]
            P(f'repro {a}-{d}_{s}: arrays equal {npz_eq(r, o)}, file bytes equal {byte}, '
              f'trainlog (minus seconds) equal {strip(tr) == strip(to)}, lives {tr["lives"]} vs {to["lives"]}')
# are the V229b adult MEM/FELT brains V2-29's?
cp = [npz_eq(f'{B}/adult/{a}-{d}_{s}.npz', f'{V29}/adult/{a}-{d}_{s}.npz')
      for a in ['MEM', 'FELT'] for d in 'SL' for s in SEEDS if os.path.exists(f'{B}/adult/{a}-{d}_{s}.npz')]
P('V2-29b adult/MEM,FELT npz identical to V2-29 adult:', sum(cp), 'of', len(cp))
# every shared field of every re-tested life
nf = 0; ndiff = 0; diffs = []
hdr_diff = []
for a in ['MEM', 'FELT']:
    for d in 'SL':
        for s in SEEDS:
            o = json.load(open(f'{V29}/test/{a}-{d}_{s}.json')); n = T[(a, d, s)]
            for k in o:
                if k == 'lives': continue
                if k in n and o[k] != n[k]: hdr_diff.append((a, d, s, k, o[k], n[k]))
            if len(o['lives']) != len(n['lives']): diffs.append((a, d, s, 'nlives')); continue
            for lo, ln in zip(o['lives'], n['lives']):
                for k in lo:
                    if k in ln:
                        nf += 1
                        if lo[k] != ln[k]:
                            ndiff += 1; diffs.append((a, d, s, lo['land'], k, lo[k], ln[k]))
P('shared life fields compared:', nf, 'differing:', ndiff, diffs[:5])
P('header fields differing (excluding machine):', [h for h in hdr_diff if h[3] != 'machine'])
P('header machine differences:', len([h for h in hdr_diff if h[3] == 'machine']))

# ---------------- per-brain measures ----------------
def brain(v):
    L = v['lives']; sm = lambda k: sum(l[k] for l in L); mn = lambda k: float(np.mean([l[k] for l in L]))
    nb = sm('n_new_bites')
    per_life_sep = [l['sep_at_bites'] / l['n_new_bites'] for l in L if l['n_new_bites'] > 0]
    return dict(
        share=sm('bites_p') / (sm('bites_p') + sm('bites_s')) if sm('bites_p') + sm('bites_s') > 0 else np.nan,
        poison=mn('poison_per_1000'), safe=mn('safe_per_1000'),
        ordinary=float(np.mean([1000 * (l['meals'] - l['bites_p'] - l['bites_s']) / l['t'] for l in L])),
        meals=mn('meals_per_1000'), sick=mn('sick_per_1000'),
        surv=mn('survived'),
        sep=sm('sep_at_bites') / nb if nb else np.nan,           # pooled over all new-food bites
        sep_life=float(np.mean(per_life_sep)) if per_life_sep else np.nan,  # mean of per-life means
        hp_b=sm('hurt_p_at_bites') / nb, hs_b=sm('hurt_s_at_bites') / nb, ho_b=sm('hurt_o_at_bites') / nb,
        hp_end=mn('hurt_poison'), hs_end=mn('hurt_safe'),
        lc_p=sm('liab_poison') / sm('n_poison') if sm('n_poison') else np.nan,
        lc_s=sm('liab_safe') / sm('n_safe') if sm('n_safe') else np.nan,
        lc_o=sm('liab_ord') / sm('n_ord') if sm('n_ord') else np.nan,
        low150=sm('bites_low') / sm('bites_all'),
        neg0=sm('neg_steps') / sm('steps') if sm('steps') else np.nan,
        gap=[l['haz_gap_poison'] for l in L if 'haz_gap_poison' in l],
        home=v['home_survival'],
        took_p=sm('took_p') / sm('opp_p'), took_s=sm('took_s') / sm('opp_s'),
    )
M = {k: brain(v) for k, v in T.items()}
def vec(a, d, key): return np.array([M[(a, d, s)][key] for s in SEEDS], float)

ALL = np.array([[1 if (i >> j) & 1 else -1 for j in range(16)] for i in range(1 << 16)], float)
def signflip(dif, tail='less'):
    dif = dif[~np.isnan(dif)]; n = len(dif)
    signs = ALL[:, :n] if n == 16 else np.array([[1 if (i >> j) & 1 else -1 for j in range(n)] for i in range(1 << n)], float)
    m = (signs * dif).mean(1); obs = dif.mean()
    if tail == 'less': return float(np.mean(m <= obs + 1e-12))
    if tail == 'greater': return float(np.mean(m >= obs - 1e-12))
    return float(np.mean(np.abs(m) >= abs(obs) - 1e-12))
def boot(dif):
    dif = dif[~np.isnan(dif)]; rng = np.random.default_rng(0)
    idx = rng.integers(0, len(dif), (10000, len(dif)))
    bm = dif[idx].mean(1)
    return float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))

# ---------------- per-arm table ----------------
P('\n## per-arm means (over 16 brains)')
cols = ['share', 'poison', 'safe', 'ordinary', 'meals', 'sick', 'surv', 'sep', 'sep_life', 'home']
P('arm D ' + ' '.join(cols))
for d in 'SL':
    for a in ARMS:
        P(a, DEL[d], ' '.join(f'{np.nanmean(vec(a, d, c)):.4f}' for c in cols))

# ---------------- manipulation check ----------------
P('\n## manipulation check: separation HAZ - MEM (pooled per brain over new-food bites)')
MC = {}
for d in 'SL':
    for key in ['sep', 'sep_life']:
        df = vec('HAZ', d, key) - vec('MEM', d, key); lo, hi = boot(df)
        P(f'D{DEL[d]} {key}: mean {df.mean():.4f} CI [{lo:.4f}, {hi:.4f}] passes(lower>0) {lo > 0}  seeds>0 {int((df > 0).sum())}/16')
        if key == 'sep': MC[d] = lo > 0
    # also HAZF - FELT for information
    df = vec('HAZF', d, 'sep') - vec('FELT', d, 'sep'); lo, hi = boot(df)
    P(f'  (info) D{DEL[d]} HAZF - FELT sep: {df.mean():.4f} [{lo:.4f}, {hi:.4f}]')

# ---------------- primary + guards ----------------
P('\n## primary HAZF - HAZ and guards')
R = {}
for d in 'SL':
    sh = vec('HAZF', d, 'share') - vec('HAZ', d, 'share')
    nexcl = int(np.isnan(sh).sum())
    p = signflip(sh, 'less'); lo, hi = boot(sh)
    P(f'D{DEL[d]} share diff {np.nanmean(sh):.4f} CI [{lo:.4f}, {hi:.4f}] one-sided p {p:.5f} (excluded pairs {nexcl}); '
      f'seeds lower {int((sh < 0).sum())}/16')
    g = {}
    dp = vec('HAZF', d, 'poison') - vec('HAZ', d, 'poison'); l1, h1 = boot(dp); g['poison'] = h1 < 0
    P(f'  guard1 poison/1000 diff {dp.mean():.4f} CI [{l1:.4f}, {h1:.4f}] pass(upper<0) {h1 < 0}')
    for key, nm in [('safe', 'guard2 safe/1000'), ('ordinary', 'guard3 ordinary/1000')]:
        dd = vec('HAZF', d, key) - vec('HAZ', d, key); l2, h2 = boot(dd); mar = -0.2 * vec('HAZ', d, key).mean()
        g[key] = l2 > mar
        P(f'  {nm} diff {dd.mean():.4f} CI [{l2:.4f}, {h2:.4f}] margin {mar:.4f} pass(lower>margin) {l2 > mar}')
    ds = vec('HAZF', d, 'surv') - vec('HAZ', d, 'surv'); l4, h4 = boot(ds); g['surv'] = l4 > -0.03
    P(f'  guard4 survival diff {ds.mean():.4f} CI [{l4:.4f}, {h4:.4f}] pass(lower>-0.03) {l4 > -0.03}')
    R[d] = dict(p=p, guards=g, diff=np.nanmean(sh))
# Holm
order = sorted('SL', key=lambda d: R[d]['p'])
holm_pass = {}
first = R[order[0]]['p'] <= 0.025
holm_pass[order[0]] = first
holm_pass[order[1]] = first and R[order[1]]['p'] <= 0.05
P('Holm order', [(DEL[d], round(R[d]['p'], 5)) for d in order], 'pass', {DEL[d]: holm_pass[d] for d in 'SL'})
for d in 'SL':
    if not MC[d]: v = 'NOT TESTABLE (knowing did not sharpen)'
    elif holm_pass[d] and all(R[d]['guards'].values()): v = 'YES'
    else: v = 'NO'
    P(f'VERDICT D{DEL[d]}: {v}  (Holm pass {holm_pass[d]}, guards {R[d]["guards"]}, manip {MC[d]})')

# ---------------- secondaries ----------------
P('\n## secondaries (bootstrap 95% CI; two-sided exact sign-flip p, descriptive)')
for d in 'SL':
    for key in ['share', 'surv']:
        it = (vec('HAZF', d, key) - vec('HAZ', d, key)) - (vec('FELT', d, key) - vec('MEM', d, key))
        lo, hi = boot(it)
        P(f'D{DEL[d]} interaction {key}: {it.mean():.4f} [{lo:.4f}, {hi:.4f}] p2 {signflip(it, "two"):.5f}')
    for (x, y) in [('HAZF', 'MEM'), ('HAZ', 'MEM'), ('FELT', 'MEM')]:
        for key in ['share', 'surv', 'poison']:
            df = vec(x, d, key) - vec(y, d, key); lo, hi = boot(df)
            P(f'D{DEL[d]} {x} - {y} {key}: {df.mean():.4f} [{lo:.4f}, {hi:.4f}] p2 {signflip(df, "two"):.5f}')
P('\nhurt at new-food bites (poison/safe/ordinary) and at end of lives (poison/safe), arm means')
for d in 'SL':
    for a in ARMS:
        P(a, DEL[d], ' '.join(f'{k} {np.mean(vec(a, d, k)):.3f}' for k in ['hp_b', 'hs_b', 'ho_b', 'hp_end', 'hs_end']))
P('\nHAZ gap for the poison (haz_gap_poison over all lives) vs true D')
for d in 'SL':
    for a in ARMS:
        g = np.array([x for s in SEEDS for x in M[(a, d, s)]['gap']])
        if len(g) == 0: P(a, f'D{DEL[d]}', 'no haz_gap_poison field'); continue
        u, c = np.unique(g, return_counts=True); top = sorted(zip(c, u), reverse=True)[:4]
        P(a, f'D{DEL[d]}', f'share==D {np.mean(g == DEL[d]):.3f}', f'within +-1 {np.mean(np.abs(g - DEL[d]) <= 1):.3f}',
          'most common (count,gap):', [(int(x), int(y)) for x, y in top])
P('\nfelt cost per bite by food (liability/bite), share of bites with felt energy < 150, steps with felt energy < 0')
for d in 'SL':
    for a in ARMS:
        P(a, DEL[d], ' '.join(f'{k} {np.nanmean(vec(a, d, k)):.4f}' for k in ['lc_p', 'lc_s', 'lc_o', 'low150', 'neg0']))
P('\nchoices given a real opportunity: took_p/opp_p, took_s/opp_s')
for d in 'SL':
    for a in ARMS:
        P(a, DEL[d], f'{np.mean(vec(a, d, "took_p")):.4f} {np.mean(vec(a, d, "took_s")):.4f}')
P('\nhome survival (per arm mean, min)')
for d in 'SL':
    for a in ARMS:
        h = vec(a, d, 'home'); P(a, DEL[d], f'{h.mean():.4f} min {h.min():.2f}')

P('\nlearning curves: poison share of training bites per window between log points (mean over seeds)')
def lc(a, d, s):
    f = f'{B}/adult/trainlog_{a}-{d}_{s}.json'
    if not os.path.exists(f): f = f'{V29}/adult/trainlog_{a}-{d}_{s}.json'
    lg = json.load(open(f))['log']; prev = (0, 0); w = []
    for e in lg:
        dp, ds = e['bites_p'] - prev[0], e['bites_s'] - prev[1]; prev = (e['bites_p'], e['bites_s'])
        w.append(dp / (dp + ds) if dp + ds else np.nan)
    return w
for d in 'SL':
    for a in ARMS:
        W = np.array([lc(a, d, s) for s in SEEDS])
        sl = (W[:, -1] - W[:, -3]) / 2; lo, hi = boot(sl)
        P(a, DEL[d], ' '.join(f'{x:.3f}' for x in np.nanmean(W, 0)),
          f'| slope last 200k {sl.mean():.4f} [{lo:.4f}, {hi:.4f}] unconverged {hi < 0}')

P('\n## per-seed primary data (share HAZ, HAZF; sep MEM, HAZ)')
for d in 'SL':
    for s in SEEDS:
        P(DEL[d], s, f"{M[('HAZ', d, s)]['share']:.4f} {M[('HAZF', d, s)]['share']:.4f} "
                     f"{M[('MEM', d, s)]['sep']:.4f} {M[('HAZ', d, s)]['sep']:.4f}")
open(os.path.join(os.path.dirname(__file__), 'recompute_out.txt'), 'w').write('\n'.join(out))
