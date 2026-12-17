import json, os, math, itertools
import numpy as np

B = r'D:/mindlab/brain_v2/V230b/output'
O = r'D:/mindlab/brain_v2/V230/output'
SEEDS = list(range(1, 17))
DEL = {'S': 14, 'L': 42}

def lt(path):
    with open(path) as f:
        return json.load(f)

def test_path(arm, d, s):
    if arm == 'BLAME':
        return f'{O}/test/BLAME-{d}_{s}.json'
    return f'{B}/test/{arm}-{d}_{s}.json'

print('=== DATA CHECKS ===')
for root, sub in [(B, 'test'), (B, 'adult'), (B, 'repro'), (O, 'test'), (O, 'adult')]:
    fs = os.listdir(f'{root}/{sub}')
    print(root[-12:], sub, len(fs))

T = {}
ref_lands = None
nan_found = 0
for arm in ['HAZ', 'BLAME', 'SURE', 'SRAND']:
    for d in 'SL':
        for s in SEEDS:
            t = lt(test_path(arm, d, s))
            assert t['seed'] == s and t['D'] == DEL[d], (arm, d, s)
            lives = t['lives']
            assert len(lives) == 50, (arm, d, s, len(lives))
            lands = [l['land'] for l in lives]
            if ref_lands is None:
                ref_lands = lands
            assert lands == ref_lands, (arm, d, s)
            for l in lives:
                for k, v in l.items():
                    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                        nan_found += 1
            T[(arm, d, s)] = t
print('all 4 arms x 2 delays x 16 seeds: 50 lives, same lands in same order:', ref_lands[0], '..', ref_lands[-1])
print('NaN/inf in life fields:', nan_found)
print('arms/D/felt/H/gamma:', sorted({(t['arm'], t['D'], t['felt'], t['H'], t['gamma']) for t in T.values()}))

# ---------- reuse check ----------
print('\n=== REUSE CHECK ===')
for d in 'SL':
    for s in (1, 2):
        a = np.load(f'{B}/repro/BLAME-{d}_{s}.npz'); b = np.load(f'{O}/adult/BLAME-{d}_{s}.npz')
        same_keys = sorted(a.files) == sorted(b.files)
        diffs = [k for k in a.files if not (a[k].dtype == b[k].dtype and a[k].shape == b[k].shape and a[k].tobytes() == b[k].tobytes())]
        ra = open(f'{B}/repro/BLAME-{d}_{s}.npz', 'rb').read(); rb = open(f'{O}/adult/BLAME-{d}_{s}.npz', 'rb').read()
        ta = lt(f'{B}/repro/trainlog_BLAME-{d}_{s}.json'); tb = lt(f'{O}/adult/trainlog_BLAME-{d}_{s}.json')
        def strip(x):
            x = json.loads(json.dumps(x))
            for e in x['log']:
                e.pop('seconds', None)
                if 'blame' in e:
                    for k in ('sick_later', 'blame_later'):
                        e['blame'].pop(k, None)
            x.pop('machine', None); x.pop('engine', None)
            return x
        tl_extra = set(ta['log'][-1]['blame']) - set(tb['log'][-1]['blame'])
        print(f'BLAME-{d}_{s}: keys same {same_keys}, arrays differing {diffs}, file bytes identical {ra == rb}, '
              f'trainlog equal (minus seconds/machine/new fields) {strip(ta) == strip(tb)}; new trainlog fields {sorted(tl_extra)}')

nf = 0; ndiff = 0; diffkeys = set(); newkeys = set(); top_diff = set()
for d in 'SL':
    for s in SEEDS:
        a = T[('HAZ', d, s)]; b = lt(f'{O}/test/HAZ-{d}_{s}.json')
        for k in set(a) | set(b):
            if k == 'lives':
                continue
            if a.get(k, '<missing>') != b.get(k, '<missing>'):
                top_diff.add(k)
        for la, lb in zip(a['lives'], b['lives']):
            for k in set(la) | set(lb):
                nf += 1
                if k not in la or k not in lb:
                    newkeys.add(k); continue
                if la[k] != lb[k]:
                    ndiff += 1; diffkeys.add(k)
print(f'HAZ re-tests vs V2-30 HAZ tests: {nf} life-field values compared, {ndiff} differ, keys differing {sorted(diffkeys)}, '
      f'keys only in one {sorted(newkeys)}; top-level fields differing {sorted(top_diff)}')

# ---------- per-brain measures ----------
def pooled(t, num, den, scale=1.0):
    n = sum(l[num] for l in t['lives']); m = sum(l[den] for l in t['lives'])
    return scale * n / m if m else float('nan')

MEAS = {
    'poison': lambda t: pooled(t, 'bites_p', 't', 1000),
    'safe': lambda t: pooled(t, 'bites_s', 't', 1000),
    'ord': lambda t: pooled(t, 'n_ord', 't', 1000),
    'meals': lambda t: pooled(t, 'meals', 't', 1000),
    'p_take': lambda t: pooled(t, 'took_p', 'opp_p'),
    's_take': lambda t: pooled(t, 'took_s', 'opp_s'),
    'surv': lambda t: float(np.mean([l['survived'] for l in t['lives']])),
    'sick': lambda t: pooled(t, 'sick', 't', 1000),
    'reflex_share': lambda t: 1 - pooled(t, 'bites_own', 'bites_all'),
    'home_surv': lambda t: t['home_survival'],
}
# alt: mean of per-life rates (sensitivity)
MEAS_ALT = {
    'poison': lambda t: float(np.mean([l['bites_p'] / l['t'] * 1000 for l in t['lives']])),
    'safe': lambda t: float(np.mean([l['bites_s'] / l['t'] * 1000 for l in t['lives']])),
    'ord': lambda t: float(np.mean([l['n_ord'] / l['t'] * 1000 for l in t['lives']])),
    'meals': lambda t: float(np.mean([l['meals'] / l['t'] * 1000 for l in t['lives']])),
}
# consistency checks of fields
bad = 0
for t in T.values():
    for l in t['lives']:
        if l['bites_p'] + l['bites_s'] + l['n_ord'] != l['meals'] or l['meals'] != l['bites_all']:
            bad += 1
        if abs(l['poison_per_1000'] - l['bites_p'] / l['t'] * 1000) > 1e-9:
            bad += 1
print('\nlives where poison+safe+ordinary != meals (= bites_all) or per-life rate mismatch:', bad)

V = {}
for arm in ['HAZ', 'BLAME', 'SURE', 'SRAND']:
    for d in 'SL':
        for m, f in MEAS.items():
            V[(arm, d, m)] = np.array([f(T[(arm, d, s)]) for s in SEEDS])
        for m, f in MEAS_ALT.items():
            V[(arm, d, m + '_alt')] = np.array([f(T[(arm, d, s)]) for s in SEEDS])

def boot(diff):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(diff), size=(10000, len(diff)))
    return diff[idx].mean(axis=1)

def signflip_lower(diff):
    n = len(diff)
    signs = np.array(list(itertools.product([1, -1], repeat=n)))
    means = (signs * np.abs(diff)).mean(axis=1)
    obs = diff.mean()
    return float(np.mean(means <= obs + 1e-12))

def cmp(a, b, d, m):
    x = V[(a, d, m)] - V[(b, d, m)]
    bm = boot(x)
    return dict(mean=x.mean(), lo5=np.percentile(bm, 5), hi95=np.percentile(bm, 95),
                lo25=np.percentile(bm, 2.5), hi975=np.percentile(bm, 97.5), wins=int((x < 0).sum()), ties=int((x == 0).sum()), x=x)

print('\n=== ARM MEANS (pooled rates over 50 lives, mean over 16 seeds) ===')
for d in 'SL':
    print(f'delay {DEL[d]}:')
    for m in MEAS:
        print('  %-13s' % m + '  '.join('%s %.4f' % (arm, V[(arm, d, m)].mean()) for arm in ['HAZ', 'BLAME', 'SURE', 'SRAND']))

print('\n=== PRIMARY: poison per 1,000, SURE - HAZ ===')
P = {}
for d in 'SL':
    c = cmp('SURE', 'HAZ', d, 'poison')
    p = signflip_lower(c['x'])
    P[d] = p
    print(f'delay {DEL[d]}: HAZ {V[("HAZ",d,"poison")].mean():.4f} SURE {V[("SURE",d,"poison")].mean():.4f} diff {c["mean"]:.4f} '
          f'({100*c["mean"]/V[("HAZ",d,"poison")].mean():.1f}%), 95% CI [{c["lo25"]:.4f}, {c["hi975"]:.4f}], one-sided upper {c["hi95"]:.4f}, '
          f'seeds lower {c["wins"]}/16, exact sign-flip p = {p:.6g}')
    ca = cmp('SURE', 'HAZ', d, 'poison_alt')
    print(f'   (alt mean-of-life-rates: diff {ca["mean"]:.4f}, CI [{ca["lo25"]:.4f},{ca["hi975"]:.4f}], p {signflip_lower(ca["x"]):.6g})')
ps = sorted(P.items(), key=lambda kv: kv[1])
holm = {}
for i, (d, p) in enumerate(ps):
    holm[d] = all(pp <= 0.05 / (2 - j) for j, (_, pp) in enumerate(ps[:i + 1]))
    print(f'Holm: delay {DEL[d]} p={p:.6g} threshold {0.05/(2-i):.3f} -> {"pass" if holm[d] else "fail"}')

print('\n=== GUARDS & VERDICT ===')
verdict = {}
for d in 'SL':
    hp = V[('HAZ', d, 'poison')].mean()
    prim = cmp('SURE', 'HAZ', d, 'poison')
    small = (-prim['mean']) >= 0.1 * hp
    print(f'delay {DEL[d]}: smallest effect: reduction {-prim["mean"]:.4f} vs 10% of HAZ {0.1*hp:.4f} -> {small}')
    g = {}
    for i, m in enumerate(['safe', 'ord', 'meals'], 1):
        c = cmp('SURE', 'HAZ', d, m); line = -0.2 * V[('HAZ', d, m)].mean()
        g[i] = c['lo5'] > line
        print(f'  G{i} {m} SURE-HAZ: diff {c["mean"]:.4f} ({100*c["mean"]/V[("HAZ",d,m)].mean():.1f}%), one-sided lower {c["lo5"]:.4f} vs line {line:.4f} -> {"pass" if g[i] else "FAIL"}')
    c = cmp('SURE', 'HAZ', d, 'p_take'); g[4] = c['hi95'] < 0
    print(f'  G4 poison taken/offered SURE-HAZ: diff {c["mean"]:.4f} (HAZ {V[("HAZ",d,"p_take")].mean():.4f}, SURE {V[("SURE",d,"p_take")].mean():.4f}), upper {c["hi95"]:.4f} -> {"pass" if g[4] else "FAIL"}')
    c = cmp('SURE', 'SRAND', d, 'poison'); g[5] = c['hi95'] < 0
    print(f'  G5 poison SURE-SRAND: diff {c["mean"]:.4f} (SRAND {V[("SRAND",d,"poison")].mean():.4f}), upper {c["hi95"]:.4f}, seeds lower {c["wins"]}/16 -> {"pass" if g[5] else "FAIL"}')
    c = cmp('SURE', 'HAZ', d, 'surv'); g[6] = c['lo5'] > -0.03; survmean = c['mean']
    print(f'  G6 survival SURE-HAZ: diff {c["mean"]:.4f} (HAZ {V[("HAZ",d,"surv")].mean():.4f}, SURE {V[("SURE",d,"surv")].mean():.4f}), lower {c["lo5"]:.4f} vs -0.03 -> {"pass" if g[6] else "FAIL"}')
    for m in ['safe', 'ord', 'meals']:
        c = cmp('SURE', 'HAZ', d, m + '_alt'); line = -0.2 * V[('HAZ', d, m + '_alt')].mean()
        print(f'     (alt {m}: diff {c["mean"]:.4f}, lower {c["lo5"]:.4f} vs {line:.4f})')
    # NOT TESTABLE from trainlogs
    sh, st, shl = [], [], []
    rows = []
    for s in SEEDS:
        tl = lt(f'{B}/adult/trainlog_SURE-{d}_{s}.json')
        bl = tl['log'][-1]['blame']
        assert tl['log'][-1]['step'] == 1000000
        # check cumulative
        seq = [e['blame']['sick_seen'] for e in tl['log']]
        assert all(np.diff(seq) >= 0)
        sh.append(bl['blame_steps'] / bl['sick_seen']); st.append(bl['blame_steps']); shl.append(bl['blame_later'] / bl['sick_later'])
        rows.append((s, int(bl['sick_seen']), round(sh[-1], 3), int(bl['blame_steps']), round(shl[-1], 3), int(bl['sick_later'])))
    nt = (np.mean(sh) < 0.2) or (np.mean(st) < 100)
    print(f'  NOT TESTABLE check: mean share blamed {np.mean(sh):.4f} (min {min(sh):.4f}), mean blame steps/brain {np.mean(st):.1f} (min {min(st)}), '
          f'mean share blamed among later sicknesses {np.mean(shl):.4f} -> {"NOT TESTABLE" if nt else "testable"}')
    print('   per seed (seed, sicknesses, share blamed, blame steps, share blamed among later, later sicknesses):')
    for r in rows:
        print('    ', r)
    passall = holm[d] and small and all(g.values())
    if nt:
        v = 'NOT TESTABLE'
    elif passall:
        v = 'YES'
    elif holm[d] and small and all(g[i] for i in range(1, 6)) and not g[6] and survmean >= 0:
        v = 'INCONCLUSIVE'
    else:
        v = 'NO'
    failed = [f'G{i}' for i in g if not g[i]]
    verdict[d] = v
    print(f'  VERDICT delay {DEL[d]}: {v} (primary Holm {holm[d]}, smallest effect {small}, failed guards {failed})')

print('\n=== KEY SECONDARIES (mean diff, 95% bootstrap CI) ===')
def rep(a, b, m, d):
    c = cmp(a, b, d, m)
    base = V[(b, d, m)].mean()
    return f'{a}-{b} {m:7s} d{DEL[d]}: {c["mean"]:+.4f} [{c["lo25"]:+.4f}, {c["hi975"]:+.4f}] ({100*c["mean"]/base:+.1f}% of {b}); {a}<{b} in {c["wins"]}/16'
for d in 'SL':
    for m in ['safe', 'meals', 'ord', 'poison', 'surv', 's_take', 'p_take']:
        print(rep('SURE', 'BLAME', m, d))
    for m in ['s_take']:
        print(rep('SURE', 'HAZ', m, d))
    for m in ['meals', 'safe', 'ord', 's_take']:
        print(rep('SURE', 'SRAND', m, d))
    print(rep('BLAME', 'HAZ', 'poison', d))
    print(f'  SURE keeps {100*(V[("HAZ",d,"poison")].mean()-V[("SURE",d,"poison")].mean())/(V[("HAZ",d,"poison")].mean()-V[("BLAME",d,"poison")].mean()):.1f}% of BLAME\'s poison reduction')
    print(f'  safe taken/offered means: HAZ {V[("HAZ",d,"s_take")].mean():.4f} BLAME {V[("BLAME",d,"s_take")].mean():.4f} SURE {V[("SURE",d,"s_take")].mean():.4f} SRAND {V[("SRAND",d,"s_take")].mean():.4f}')

print('\n=== OTHER SECONDARIES ===')
for d in 'SL':
    for m in ['poison', 'safe', 'ord', 'meals', 'p_take', 's_take', 'surv', 'sick', 'reflex_share', 'home_surv']:
        print(rep('SRAND', 'HAZ', m, d))
for d in 'SL':
    for arm in ['SURE', 'SRAND']:
        agg = {k: [] for k in ['sick_seen', 'blame_steps', 'candidates', 'weight_sum', 'clip_hits', 'grad_norm_sum', 'no_candidate', 'reward_not_negative', 'sick_later', 'blame_later']}
        for s in SEEDS:
            bl = lt(f'{B}/adult/trainlog_{arm}-{d}_{s}.json')['log'][-1]['blame']
            for k in agg:
                agg[k].append(bl[k])
        a = {k: np.array(v) for k, v in agg.items()}
        print(f'{arm} d{DEL[d]}: sicknesses/brain {a["sick_seen"].mean():.0f}, blame steps/brain {a["blame_steps"].mean():.0f}, '
              f'share blamed {np.mean(a["blame_steps"]/a["sick_seen"]):.3f}, candidates/step {np.mean(a["candidates"]/a["sick_seen"]):.2f} (per sickness), '
              f'weight sum/step {np.mean(a["weight_sum"]/a["blame_steps"]):.3f}, clip share {np.mean(a["clip_hits"]/a["blame_steps"]):.3f}, '
              f'grad norm/step {np.mean(a["grad_norm_sum"]/a["blame_steps"]):.2f}, reward_not_negative {a["reward_not_negative"].mean():.0f}, no_candidate {a["no_candidate"].mean():.0f}')
    # BLAME from V2-30 trainlogs for comparison
    agg = []
    for s in SEEDS:
        bl = lt(f'{O}/adult/trainlog_BLAME-{d}_{s}.json')['log'][-1]['blame']
        agg.append((bl['blame_steps'] / bl['sick_seen'], bl['blame_steps'], bl['clip_hits'] / bl['blame_steps'], bl['weight_sum'] / bl['blame_steps'], bl['candidates'] / bl['blame_steps']))
    a = np.array(agg)
    print(f'BLAME d{DEL[d]} (V2-30 trainlogs): share blamed {a[:,0].mean():.3f}, blame steps/brain {a[:,1].mean():.0f}, clip share {a[:,2].mean():.3f}, weight sum/step {a[:,3].mean():.3f}, candidates/step {a[:,4].mean():.2f}')

print('\n=== SMART OR RIGID: poison taken/offered by energy band (pooled over seeds and lives; took/opp) ===')
bands = ['ge150', '125_150', '100_125', '80_100', 'lt80']
for d in 'SL':
    print(f'delay {DEL[d]}:')
    for arm in ['HAZ', 'BLAME', 'SURE', 'SRAND']:
        parts = []
        for kind in ['own', 'rfx']:
            for b in bands:
                tk = sum(l[f'took_p_{kind}_{b}'] for s in SEEDS for l in T[(arm, d, s)]['lives'])
                op = sum(l[f'opp_p_{kind}_{b}'] for s in SEEDS for l in T[(arm, d, s)]['lives'])
                if op > 0 or kind == 'own':
                    parts.append(f'{kind}{b} {tk:.0f}/{op:.0f}={tk/op if op else float("nan"):.3f}')
        print(f'  {arm:5s} ' + '; '.join(parts))

print('\n=== HURT-CHANNEL WEIGHTS (mean |W| of hurt_w at first and last log, mean over seeds) ===')
for d in 'SL':
    for arm in ['SURE', 'SRAND']:
        first = []; last = []
        for s in SEEDS:
            lg = lt(f'{B}/adult/trainlog_{arm}-{d}_{s}.json')['log']
            first.append([np.mean(np.abs(lg[0]['hurt_w'][k])) for k in ['W0', 'Ws', 'Wf', 'Wc']])
            last.append([np.mean(np.abs(lg[-1]['hurt_w'][k])) for k in ['W0', 'Ws', 'Wf', 'Wc']])
        print(f'{arm} d{DEL[d]} W0,Ws,Wf,Wc first {np.round(np.mean(first,0),4)} last {np.round(np.mean(last,0),4)}')

print('\n=== LEARNING CURVE: training poison share of bites per 100k segment (mean over seeds) ===')
for d in 'SL':
    for arm in ['SURE', 'SRAND']:
        segs = []
        for s in SEEDS:
            lg = lt(f'{B}/adult/trainlog_{arm}-{d}_{s}.json')['log']
            bp = np.diff([0] + [e['bites_p'] for e in lg]); bs = np.diff([0] + [e['bites_s'] for e in lg]); st = np.diff([0] + [e['step'] for e in lg])
            segs.append(bp / st * 1000)
        print(f'{arm} d{DEL[d]} poison/1000 train steps by segment:', np.round(np.mean(segs, 0), 2))
print('\nverdicts:', {DEL[d]: v for d, v in verdict.items()})
