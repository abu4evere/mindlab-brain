# Blind recompute of V2-30c from the frozen plan and raw data only.
import json, os, itertools, math
import numpy as np

C = 'D:/mindlab/brain_v2/V230c/output'
B = 'D:/mindlab/brain_v2/V230b/output'
SEEDS = range(1, 17)
DEL = {'S': 14, 'L': 42}
NB = 10000

def P(*a):
    print(*a)

# ---------------- data checks ----------------
P('=== DATA CHECKS ===')
def count(d, pre, ext):
    return len([f for f in os.listdir(d) if f.startswith(pre) and f.endswith(ext)])
for d, pre, ext in [(C+'/test', 'MEAN-S_', '.json'), (C+'/test', 'MEAN-L_', '.json'),
                    (C+'/adult', 'MEAN-S_', '.npz'), (C+'/adult', 'MEAN-L_', '.npz'),
                    (C+'/adult', 'trainlog_MEAN-S_', '.json'), (C+'/adult', 'trainlog_MEAN-L_', '.json'),
                    (B+'/test', 'HAZ-S_', '.json'), (B+'/test', 'HAZ-L_', '.json'),
                    (B+'/test', 'SURE-S_', '.json'), (B+'/test', 'SURE-L_', '.json'),
                    (B+'/adult', 'SURE-S_', '.npz'), (B+'/adult', 'SURE-L_', '.npz'),
                    (C+'/repro', 'SURE-', '.npz'), (C+'/repro', 'trainlog_SURE-', '.json')]:
    P(f'{d[-12:]:>12} {pre:<18}{ext:<6} n={count(d, pre, ext)}')

T = {}  # (arm, delay) -> list over seeds of test dicts
src = {'MEAN': C + '/test', 'HAZ': B + '/test', 'SURE': B + '/test'}
lands_ref = None
nan_found = 0
for arm in ['HAZ', 'SURE', 'MEAN']:
    for dl in 'SL':
        lst = []
        for s in SEEDS:
            d = json.load(open(f'{src[arm]}/{arm}-{dl}_{s}.json'))
            assert d['seed'] == s and d['arm'] == f'{arm}-{dl}', (arm, dl, s, d['arm'], d['seed'])
            assert d['D'] == DEL[dl], (arm, dl, s, d['D'])
            assert len(d['lives']) == 50, (arm, dl, s, len(d['lives']))
            lands = [l['land'] for l in d['lives']]
            if lands_ref is None:
                lands_ref = lands
            assert lands == lands_ref, (arm, dl, s)
            for l in d['lives']:
                for k, v in l.items():
                    if isinstance(v, float) and not math.isfinite(v):
                        nan_found += 1
                # internal consistency
                assert l['meals'] == l['bites_p'] + l['bites_s'] + round(l['n_ord']), (arm, dl, s)
                assert l['took_p'] == l['bites_p'] or True
            lst.append(d)
        T[(arm, dl)] = lst
P('all 96 test files: arm/seed/D fields match names; 50 lives each; lands identical and in same order:', lands_ref[0], '...', lands_ref[-1])
P('non-finite floats in lives:', nan_found)
# check took_p vs bites_p, took_s vs bites_s
mm_p = mm_s = 0
for k, lst in T.items():
    for d in lst:
        for l in d['lives']:
            mm_p += l['took_p'] != l['bites_p']; mm_s += l['took_s'] != l['bites_s']
P('lives where took_p != bites_p:', mm_p, '; took_s != bites_s:', mm_s, '(of', 96 * 50, ')')
P('MEAN test machines:', sorted({d['machine'] for dl in 'SL' for d in T[('MEAN', dl)]}),
  'felt:', sorted({d['felt'] for k in T for d in T[k]}), 'gamma:', sorted({d['gamma'] for k in T for d in T[k]}),
  'H:', sorted({d['H'] for k in T for d in T[k]}))

# ---------------- reuse check ----------------
P('\n=== REUSE CHECK (SURE seeds 1-2 rerun vs V2-30b) ===')
for dl in 'SL':
    for s in (1, 2):
        a = np.load(f'{C}/repro/SURE-{dl}_{s}.npz'); b = np.load(f'{B}/adult/SURE-{dl}_{s}.npz')
        same_keys = sorted(a.files) == sorted(b.files)
        bit = same_keys and all(a[k].dtype == b[k].dtype and a[k].shape == b[k].shape and a[k].tobytes() == b[k].tobytes() for k in a.files)
        ta = json.load(open(f'{C}/repro/trainlog_SURE-{dl}_{s}.json')); tb = json.load(open(f'{B}/adult/trainlog_SURE-{dl}_{s}.json'))
        def strip(t):
            t = json.loads(json.dumps(t)); t.pop('machine', None); t.pop('engine', None)
            for e in t['log']:
                e.pop('seconds', None)
            return t
        tl_same = strip(ta) == strip(tb)
        P(f'SURE-{dl} seed {s}: npz {len(a.files)} arrays bit-identical={bit}; trainlog identical (except seconds/machine)={tl_same}; '
          f'blame={ta.get("blame")}/{tb.get("blame")}, lives {ta["lives"]}/{tb["lives"]}')

# ---------------- per-brain measures ----------------
def life_rates(l):
    t = l['t']
    return dict(poison=1000 * l['bites_p'] / t, safe=1000 * l['bites_s'] / t, ordin=1000 * l['n_ord'] / t,
                meals=1000 * l['meals'] / t)

def brain(d, reading):
    L = d['lives']
    out = {}
    if reading == 'mean':
        for k in ['poison', 'safe', 'ordin', 'meals']:
            out[k] = np.mean([life_rates(l)[k] for l in L])
        # taken/offered as mean of per-life ratios (lives with opp>0)
        out['p_to'] = np.mean([l['took_p'] / l['opp_p'] for l in L if l['opp_p'] > 0])
        out['s_to'] = np.mean([l['took_s'] / l['opp_s'] for l in L if l['opp_s'] > 0])
    else:
        tt = sum(l['t'] for l in L)
        out['poison'] = 1000 * sum(l['bites_p'] for l in L) / tt
        out['safe'] = 1000 * sum(l['bites_s'] for l in L) / tt
        out['ordin'] = 1000 * sum(l['n_ord'] for l in L) / tt
        out['meals'] = 1000 * sum(l['meals'] for l in L) / tt
        out['p_to'] = sum(l['took_p'] for l in L) / sum(l['opp_p'] for l in L)
        out['s_to'] = sum(l['took_s'] for l in L) / sum(l['opp_s'] for l in L)
    out['surv'] = np.mean([l['survived'] for l in L])
    return out

def arr(arm, dl, k, reading):
    return np.array([brain(d, reading)[k] for d in T[(arm, dl)]])

def boot(diff):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(diff), size=(NB, len(diff)))
    m = diff[idx].mean(axis=1)
    return m

def ci(diff):
    m = boot(diff)
    return dict(mean=diff.mean(), lo1=np.percentile(m, 5), hi1=np.percentile(m, 95),
                lo2=np.percentile(m, 2.5), hi2=np.percentile(m, 97.5))

SIGNS = np.array(list(itertools.product([1, -1], repeat=16)), dtype=float)
def signflip_lower(diff):
    obs = diff.mean()
    null = (SIGNS * diff).mean(axis=1)
    return np.mean(null <= obs + 1e-12)

# NOT TESTABLE from trainlogs
P('\n=== NOT TESTABLE (MEAN blame dose, pooled over each brain\'s training; last log point) ===')
NT = {}
for dl in 'SL':
    shares, steps, sicks = [], [], []
    for s in SEEDS:
        tl = json.load(open(f'{C}/adult/trainlog_MEAN-{dl}_{s}.json'))
        assert tl['blame'] == 'MEAN' and tl['D'] == DEL[dl]
        b = tl['log'][-1]['blame']; assert tl['log'][-1]['step'] == 1000000
        shares.append(b['blame_steps'] / b['sick_seen']); steps.append(b['blame_steps']); sicks.append(b['sick_seen'])
    shares, steps = np.array(shares), np.array(steps)
    nt = shares.mean() < 0.20 or steps.mean() < 100
    NT[dl] = nt
    P(f'D={DEL[dl]}: share blamed mean {shares.mean():.3f} (min {shares.min():.3f}, max {shares.max():.3f}); '
      f'blame steps per brain mean {steps.mean():.0f} (min {steps.min():.0f}); sicknesses mean {np.mean(sicks):.0f} -> NOT TESTABLE={nt}')

for reading in ['mean', 'pooled']:
    P(f'\n\n################ READING: {reading} ################')
    pvals = {}; R = {}
    for dl in 'SL':
        H = {k: arr('HAZ', dl, k, reading) for k in ['poison', 'safe', 'ordin', 'meals', 'p_to', 's_to', 'surv']}
        S = {k: arr('SURE', dl, k, reading) for k in H}
        M = {k: arr('MEAN', dl, k, reading) for k in H}
        R[dl] = (H, S, M)
        d = M['poison'] - H['poison']
        pvals[dl] = signflip_lower(d)
    # Holm
    order = sorted('SL', key=lambda x: pvals[x])
    holm = {}
    alive = True
    for i, dl in enumerate(order):
        thr = 0.05 / (2 - i)
        ok = alive and pvals[dl] <= thr
        holm[dl] = ok; alive = ok
    for dl in 'SL':
        H, S, M = R[dl]
        P(f'\n--- delay {DEL[dl]} ---')
        P('arm means: ' + '; '.join(f'{k}: HAZ {H[k].mean():.4f} SURE {S[k].mean():.4f} MEAN {M[k].mean():.4f}' for k in H))
        d = M['poison'] - H['poison']; c = ci(d)
        red = -c['mean'] / H['poison'].mean()
        smallest = -c['mean'] >= 0.10 * H['poison'].mean()
        n_lower = int((d < 0).sum())
        P(f'PRIMARY poison/1000 MEAN-HAZ: diff {c["mean"]:.4f} (rel {-red*100:+.1f}%), 95% two-sided [{c["lo2"]:.4f},{c["hi2"]:.4f}], '
          f'one-sided upper {c["hi1"]:.4f}; seeds lower {n_lower}/16; exact sign-flip p={pvals[dl]:.6g}; Holm pass={holm[dl]}; '
          f'>=10% of HAZ ({0.1*H["poison"].mean():.4f}): {smallest}')
        guards = {}
        for gi, k in [(1, 'safe'), (2, 'ordin'), (3, 'meals')]:
            c = ci(M[k] - H[k]); thr = -0.20 * H[k].mean()
            guards[gi] = c['lo1'] > thr
            P(f'G{gi} {k}/1000 MEAN-HAZ: diff {c["mean"]:.4f}, lower95 {c["lo1"]:.4f} vs {thr:.4f} -> {guards[gi]}')
        c = ci(M['p_to'] - H['p_to']); guards[4] = c['hi1'] < 0
        P(f'G4 poison taken/offered MEAN-HAZ: diff {c["mean"]:.4f}, upper95 {c["hi1"]:.4f} -> {guards[4]}')
        c = ci(M['s_to'] - S['s_to']); guards[5] = c['lo1'] > 0
        P(f'G5 safe taken/offered MEAN-SURE: diff {c["mean"]:.4f}, lower95 {c["lo1"]:.4f} -> {guards[5]}')
        hm, sm, mm = H['poison'].mean(), S['poison'].mean(), M['poison'].mean()
        guards[6] = (hm - mm) >= 0.5 * (hm - sm)
        P(f'G6 HAZ-MEAN {hm-mm:.4f} vs 0.5*(HAZ-SURE) {0.5*(hm-sm):.4f} (kept {100*(hm-mm)/(hm-sm):.1f}% of SURE reduction) -> {guards[6]}')
        c = ci(M['surv'] - H['surv']); guards[7] = c['lo1'] > -0.03; survd = c['mean']
        P(f'G7 survival MEAN-HAZ: diff {c["mean"]:.4f}, lower95 {c["lo1"]:.4f} vs -0.03 -> {guards[7]}')
        prim = holm[dl] and smallest
        failed = [g for g in guards if not guards[g]]
        if NT[dl]:
            v = 'NOT TESTABLE'
        elif prim and not failed:
            v = 'YES'
        elif prim and failed == [7] and survd >= 0:
            v = 'INCONCLUSIVE'
        else:
            v = 'NO'
        P(f'VERDICT delay {DEL[dl]}: {v}  (primary+smallest={prim}; failed guards={failed})')
        P('secondaries (two-sided 95% bootstrap; one-sided bounds in brackets):')
        for lab, a, b, k in [('safe/1000 MEAN-SURE', M, S, 'safe'), ('all meals/1000 MEAN-SURE', M, S, 'meals'),
                             ('ordinary/1000 MEAN-SURE', M, S, 'ordin'),
                             ('poison/1000 MEAN-SURE', M, S, 'poison'), ('poison t/o MEAN-SURE', M, S, 'p_to'),
                             ('safe t/o MEAN-SURE', M, S, 's_to'),
                             ('survival MEAN-SURE', M, S, 'surv'), ('safe t/o MEAN-HAZ', M, H, 's_to'),
                             ('poison t/o MEAN-HAZ', M, H, 'p_to'), ('survival MEAN-HAZ', M, H, 'surv'),
                             ('safe/1000 MEAN-HAZ', M, H, 'safe'), ('meals/1000 MEAN-HAZ', M, H, 'meals'),
                             ('poison/1000 SURE-HAZ', S, H, 'poison'), ('safe t/o SURE-HAZ', S, H, 's_to')]:
            dd = a[k] - b[k]; c = ci(dd)
            P(f'  {lab:<26} {c["mean"]:+.4f} [{c["lo2"]:+.4f},{c["hi2"]:+.4f}] (lo1 {c["lo1"]:+.4f}, hi1 {c["hi1"]:+.4f}); '
              f'MEAN-side higher in {int((dd>0).sum())}/16, rel to ref mean {100*c["mean"]/b[k].mean():+.1f}%')

# ---------------- smart vs rigid ----------------
P('\n\n=== SMART vs RIGID: poison taken/offered by energy band (pooled over seeds and lives; took/opp) ===')
bands = ['ge150', '125_150', '100_125', '80_100', 'lt80']
for dl in 'SL':
    P(f'--- delay {DEL[dl]} ---')
    for kind in ['own', 'rfx']:
        for arm in ['HAZ', 'SURE', 'MEAN']:
            row = []
            for bd in bands:
                o = sum(l[f'opp_p_{kind}_{bd}'] for d in T[(arm, dl)] for l in d['lives'])
                t = sum(l[f'took_p_{kind}_{bd}'] for d in T[(arm, dl)] for l in d['lives'])
                row.append(f'{bd}: {t:.0f}/{o:.0f}={t/o:.3f}' if o else f'{bd}: {t:.0f}/0')
            P(f'  {kind} {arm:<4} ' + ' | '.join(row))
    # per-brain mean of pooled band rates, own choices, MEAN-HAZ gap
    for arm in ['SURE', 'MEAN']:
        gaps = []
        for bd in bands[:4]:
            def br(a):
                v = []
                for d in T[(a, dl)]:
                    o = sum(l[f'opp_p_own_{bd}'] for l in d['lives']); t = sum(l[f'took_p_own_{bd}'] for l in d['lives'])
                    v.append(t / o if o else np.nan)
                return np.array(v)
            x = br(arm) - br('HAZ'); gaps.append(f'{bd}: {np.nanmean(x):+.3f} (n={int(np.sum(~np.isnan(x)))})')
        P(f'  own, per-brain gap {arm}-HAZ: ' + ' | '.join(gaps))
    hs = {a: np.mean([d['home_survival'] for d in T[(a, dl)]]) for a in ['HAZ', 'SURE', 'MEAN']}
    P(f'  home survival means: {hs}')

# ---------------- why the two readings differ: short lives ----------------
P('\n=== LIFE LENGTH vs POISON RATE (why mean-of-lives and pooled differ) ===')
for dl in 'SL':
    for arm in ['HAZ', 'SURE', 'MEAN']:
        L = [l for d in T[(arm, dl)] for l in d['lives']]
        died = [l for l in L if l['survived'] < 1]; lived = [l for l in L if l['survived'] >= 1]
        tt = np.array([l['t'] for l in died]) if died else np.array([0])
        pr_d = np.mean([1000 * l['bites_p'] / l['t'] for l in died]) if died else float('nan')
        pr_l = np.mean([1000 * l['bites_p'] / l['t'] for l in lived])
        sick_d = np.mean([l['sick'] for l in died]) if died else float('nan')
        P(f'D={DEL[dl]} {arm:<4}: deaths {len(died)}/800, died-life t median {np.median(tt):.0f} (min {tt.min()}, max {tt.max()}); '
          f'poison/1000 in died lives {pr_d:.2f} vs survived {pr_l:.2f}; poison bites per died life {np.mean([l["bites_p"] for l in died]) if died else 0:.2f}; '
          f'survived-life t values {sorted({l["t"] for l in lived})}')
