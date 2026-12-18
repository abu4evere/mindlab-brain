# V2-30e blind recompute: written from questions.md (frozen) + amendment.md A1 and the raw data only.
# Run: python recompute_v230e_blind.py  (prints everything; output saved to recompute_v230e_blind_out.txt)
import json, os, re, glob, math, sys
import numpy as np

BASE = 'D:/mindlab/brain_v2/V230e/output'
BASE_D = 'D:/mindlab/brain_v2/V230d/output/test'
ARMS = ['HAZ', 'MEAN', 'WARY', 'SURE']
DELAYS = [('S', 14), ('L', 42)]
SEEDS = list(range(1, 17))
NL = 50

OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a)
    OUT.append(s)
    print(s)

def f(x, d=4):
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return 'nan'
    return f'{x:.{d}f}'

# ---------------------------------------------------------------- load
test = {}
train = {}
missing = []
for a in ARMS:
    for dk, D in DELAYS:
        for s in SEEDS:
            p = f'{BASE}/test/{a}-{dk}_{s}.json'
            q = f'{BASE}/adult/trainlog_{a}-{dk}_{s}.json'
            z = f'{BASE}/adult/{a}-{dk}_{s}.npz'
            for path in (p, q, z):
                if not os.path.exists(path):
                    missing.append(path)
            if os.path.exists(p):
                test[(a, dk, s)] = json.load(open(p))
            if os.path.exists(q):
                train[(a, dk, s)] = json.load(open(q))

P('=' * 100)
P('V2-30e BLIND RECOMPUTE')
P('=' * 100)
P('\n## 1. DATA CHECKS')
P(f'test files loaded: {len(test)} / 128; trainlogs loaded: {len(train)} / 128; missing files (json/trainlog/npz): {len(missing)}')
for m in missing:
    P('  MISSING', m)
P('extra files in test/:', sorted(set(os.path.basename(x) for x in glob.glob(BASE + '/test/*.json')) -
                               set(f'{a}-{dk}_{s}.json' for a in ARMS for dk, _ in DELAYS for s in SEEDS)))

# header checks
hdr_bad = []
for (a, dk, s), d in test.items():
    D = dict(DELAYS)[dk]
    if d.get('arm') != f'{a}-{dk}' or d.get('seed') != s or d.get('D') != D or float(d.get('H')) != 50.0 or len(d['lives']) != NL:
        hdr_bad.append((a, dk, s, d.get('arm'), d.get('seed'), d.get('D'), d.get('H'), len(d['lives'])))
P(f'header problems (arm/seed/D/H=50/50 lives): {len(hdr_bad)}', hdr_bad[:5])
for (a, dk, s), d in train.items():
    D = dict(DELAYS)[dk]
    exp_blame = {'HAZ': 'NONE', 'MEAN': 'MEAN', 'WARY': 'MEAN', 'SURE': 'SURE'}[a]
    exp_wary = 'WARY' if a == 'WARY' else 'NONE'
    if d.get('D') != D or d.get('world') != 'MIX' or d.get('blame') != exp_blame or d.get('wary') != exp_wary or d['log'][-1]['step'] != 1000000:
        P('  trainlog header issue', a, dk, s, d.get('D'), d.get('world'), d.get('blame'), d.get('wary'), d['log'][-1]['step'])
P('trainlog headers checked (D, world=MIX, blame NONE/MEAN/MEAN/SURE, wary only WARY, last log step 1,000,000).')

# lands
ref_lands = None
land_issue = 0
land_sets = {}
for s in SEEDS:
    for dk, _ in DELAYS:
        for a in ARMS:
            L = [l['land'] for l in test[(a, dk, s)]['lives']]
            land_sets[(a, dk, s)] = L
base_L = land_sets[('HAZ', 'S', 1)]
all_same = all(v == base_L for v in land_sets.values())
per_seed_delay_same = all(land_sets[(a, dk, s)] == land_sets[('HAZ', dk, s)] for a in ARMS for dk, _ in DELAYS for s in SEEDS)
P(f'lands: same lands in same order across the 4 arms (per seed and delay): {per_seed_delay_same}; '
  f'the same 50 lands for every file (all seeds, both delays): {all_same}; lands = {base_L[0]}..{base_L[-1]}')

# finiteness
nonfinite = 0
nonnum = set()
for k, d in test.items():
    for l in d['lives']:
        for kk, v in l.items():
            if isinstance(v, (int, float)):
                if not math.isfinite(v):
                    nonfinite += 1
            else:
                nonnum.add(kk)
P(f'non-finite numeric values in lives: {nonfinite}; non-numeric life fields: {sorted(nonnum)}')
nf_train = 0
for k, d in train.items():
    xb = d['log'][-1]['xblame']
    for M in (xb['blame_w'], xb['blame_n']):
        for r in M:
            for v in r:
                if not math.isfinite(v): nf_train += 1
    for v in d['pi_life'] + [d['pi_final']]:
        if not math.isfinite(v): nf_train += 1
P(f'non-finite in trainlog xblame/pi: {nf_train}')

# per-life consistency
viol = {}
def V(name, cond):
    viol.setdefault(name, 0)
    if not cond:
        viol[name] += 1
nlives = 0
tmin = 10 ** 9
for (a, dk, s), d in test.items():
    for l in d['lives']:
        nlives += 1
        t = l['t']; tmin = min(tmin, t)
        p, sf, b, m = l['bites_p'], l['bites_s'], l['bites_b'], l['meals']
        o = m - p - sf - b
        V('t > 0', t > 0)
        V('t <= 3000', t <= 3000)
        V('ordinary bites = meals - p - s - b >= 0', o >= 0)
        V('meals == bites_all', m == l['bites_all'])
        V('took_o <= ordinary bites', l['took_o'] <= o)
        V('took_p <= bites_p', l['took_p'] <= p)
        V('took_s <= bites_s', l['took_s'] <= sf)
        V('took_b <= bites_b', l['took_b'] <= b)
        for x in 'psob':
            V(f'took_{x} <= opp_{x}', l[f'took_{x}'] <= l[f'opp_{x}'])
        V('p_pre + p_post == bites_p', l['p_pre'] + l['p_post'] == p)
        V('b_pre + b_post == bites_b', l['b_pre'] + l['b_post'] == b)
        dsum = l['death_by_poison'] + l['death_by_bad'] + l['death_starve']
        V('death_by_poison + death_by_bad + death_starve == dead', dsum == l['dead'])
        V('survived == 1 - dead', l['survived'] == 1 - l['dead'])
        V('survivor has t == 3000', (l['survived'] == 0) or t == 3000)
        V('death_poison (old field) == death_by_poison', l['death_poison'] == l['death_by_poison'])
        V('death_poison (old field) == death_by_poison + death_by_bad (any harm death)', l['death_poison'] == l['death_by_poison'] + l['death_by_bad'])
        V('poison_per_1000 == 1000*bites_p/t', abs(l['poison_per_1000'] - 1000 * p / t) < 1e-9)
        V('safe_per_1000 == 1000*bites_s/t', abs(l['safe_per_1000'] - 1000 * sf / t) < 1e-9)
        V('meals_per_1000 == 1000*meals/t', abs(l['meals_per_1000'] - 1000 * m / t) < 1e-9)
        for x, n in (('p', p), ('s', sf), ('b', b), ('o', o)):
            V(f't1_{x} >= 0 iff bites_{x} >= 1', (l[f't1_{x}'] >= 0) == (n >= 1))
            V(f't2_{x} >= 0 iff bites_{x} >= 2', (l[f't2_{x}'] >= 0) == (n >= 2))
            if l[f't2_{x}'] >= 0:
                V(f't2_{x} > t1_{x}', l[f't2_{x}'] > l[f't1_{x}'])
        V('first_sick_p >= 0 iff sick_p_n > 0', (l['first_sick_p'] >= 0) == (l['sick_p_n'] > 0))
        V('first_sick_b >= 0 iff sick_b_n > 0', (l['first_sick_b'] >= 0) == (l['sick_b_n'] > 0))
        V('p_post == 0 if no poison sickness', l['first_sick_p'] >= 0 or l['p_post'] == 0)
        V('b_post == 0 if no bad sickness', l['first_sick_b'] >= 0 or l['b_post'] == 0)
        V('sick_p_n <= bites_p (each bite one harm)', l['sick_p_n'] <= p)
        V('sick_b_n <= bites_b', l['sick_b_n'] <= b)
        V('sick == sick_p_n + sick_b_n', l['sick'] == l['sick_p_n'] + l['sick_b_n'])
        V('sick <= sick_p_n + sick_b_n', l['sick'] <= l['sick_p_n'] + l['sick_b_n'])
        V('first_sick_b > t1_b when present', l['first_sick_b'] < 0 or l['first_sick_b'] > l['t1_b'])
        V('first_sick_b == t1_b + 1 (fast harm 1 step later)', l['first_sick_b'] < 0 or l['first_sick_b'] == l['t1_b'] + 1)
        Dd = dict(DELAYS)[dk]
        V('first_sick_p == t1_p + D', l['first_sick_p'] < 0 or l['first_sick_p'] == l['t1_p'] + Dd)
        V('bad colour c_bad in {code}', l['c_bad'] >= 0)
        for x in 'psob':
            V(f'early_{x} <= bites of kind', l[f'early_{x}'] <= {'p': p, 's': sf, 'b': b, 'o': o}[x])
P(f'per-life checks over {nlives} lives (min t = {tmin}):')
for k, v in viol.items():
    P(f'  {"OK  " if v == 0 else "FAIL"} {k}: {v} violations')

# machines
P('machines (test json / trainlog):')
for a in ARMS:
    mt = sorted(set(test[(a, dk, s)]['machine'] for dk, _ in DELAYS for s in SEEDS))
    mtr = sorted(set(train[(a, dk, s)]['machine'] for dk, _ in DELAYS for s in SEEDS))
    eng = sorted(set(test[(a, dk, s)]['engine'] for dk, _ in DELAYS for s in SEEDS))
    P(f'  {a}: test {mt} trainlog {mtr} engine {eng}')
jobs = {}
for lp in glob.glob(BASE + '/jobs_*.log'):
    name = os.path.basename(lp)
    for line in open(lp):
        m = re.match(r'done job (\w+)-([SL]) (\d+)', line)
        if m:
            jobs.setdefault((m.group(1), m.group(2), int(m.group(3))), []).append(name)
dup = {k: v for k, v in jobs.items() if len(v) != 1}
P(f'  jobs logs: {len(jobs)} distinct jobs done; duplicates {len(dup)}; missing {128 - len(set(jobs) & set(test))}')
for a in ARMS:
    P(f'    {a}: logged in', sorted(set(jobs[(a, dk, s)][0] for dk, _ in DELAYS for s in SEEDS)))
ch = json.load(open(BASE + '/pilot/choice.json'))
P('  pilot/choice.json: H =', ch.get('H'), 'Ds/Dl =', ch.get('Ds'), ch.get('Dl'), 'pass =', ch.get('pass'), 'rows =', ch.get('rows'))

# ---------------------------------------------------------------- measures
def life_counts(l):
    p, sf, b, m = l['bites_p'], l['bites_s'], l['bites_b'], l['meals']
    o = m - p - sf - b
    return {'poison': p, 'bad': b, 'meals': m, 'safe': sf, 'ord': o, 'harmless': sf + o}

RATES = ['poison', 'bad', 'meals', 'harmless', 'safe', 'ord']

_BV = {}
def brain_values(a, dk, s, pooled=False):
    if (a, dk, s, pooled) in _BV:
        return _BV[(a, dk, s, pooled)]
    _BV[(a, dk, s, pooled)] = r = _brain_values(a, dk, s, pooled)
    return r

def _brain_values(a, dk, s, pooled=False):
    lives = test[(a, dk, s)]['lives']
    r = {'surv': float(np.mean([l['survived'] for l in lives]))}
    T = sum(l['t'] for l in lives)
    for k in RATES:
        if pooled:
            r[k] = 1000.0 * sum(life_counts(l)[k] for l in lives) / T
        else:
            r[k] = float(np.mean([1000.0 * life_counts(l)[k] / l['t'] for l in lives]))
    for x in 'psob':
        opp = sum(l[f'opp_{x}'] for l in lives)
        r[f'two_{x}'] = sum(l[f'took_{x}'] for l in lives) / opp if opp > 0 else float('nan')
    return r

def arr(a, dk, key, pooled=False):
    return np.array([brain_values(a, dk, s, pooled)[key] for s in SEEDS])

# all 2^16 sign patterns
SIGNS = np.array([[1 - 2 * ((i >> j) & 1) for j in range(16)] for i in range(2 ** 16)], dtype=float)

def signflip_p(diff):
    # one-sided, H1: mean diff > 0; p = share of sign patterns with mean >= observed
    obs = diff.mean()
    m = (SIGNS * np.abs(diff)).mean(1)
    return float(np.mean(m >= obs - 1e-12))

def boot(diff):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(diff), size=(10000, len(diff)))
    m = diff[idx].mean(1)
    return float(np.percentile(m, 5)), float(np.percentile(m, 95))

def holm(ps):
    # two tests, alpha 0.05: smaller p vs 0.025, then larger vs 0.05
    order = sorted(ps, key=lambda k: ps[k])
    res = {k: False for k in ps}
    if ps[order[0]] <= 0.025:
        res[order[0]] = True
        if ps[order[1]] <= 0.05:
            res[order[1]] = True
    return res

def analysis(pooled):
    lab = 'POOLED per-brain rates (sum counts / sum steps)' if pooled else 'PER-LIFE rates (mean over 50 lives of 1000*count/t)'
    P('\n' + '-' * 100)
    P('READING:', lab)
    P('-' * 100)
    # arm means
    P('arm means over 16 brains (survival, per-1,000 rates, taken when offered pooled per brain):')
    P(f'  {"arm":8s} ' + ' '.join(f'{k:>9s}' for k in ['surv'] + RATES + ['two_p', 'two_s', 'two_b', 'two_o']))
    for dk, D in DELAYS:
        for a in ARMS:
            vals = [arr(a, dk, k, pooled).mean() for k in ['surv'] + RATES + ['two_p', 'two_s', 'two_b', 'two_o']]
            P(f'  {a}-{dk:5s} ' + ' '.join(f'{v:9.4f}' for v in vals))
    res = {}
    pri = {}
    for dk, D in DELAYS:
        d = arr('WARY', dk, 'surv', pooled) - arr('MEAN', dk, 'surv', pooled)
        pri[dk] = (d, signflip_p(d), boot(d))
    hres = holm({dk: pri[dk][1] for dk, _ in DELAYS})
    P('\nPRIMARY: survival WARY-MIX - MEAN-MIX, paired by seed (16), one-sided exact sign-flip (2^16), Holm 0.025/0.05')
    for dk, D in DELAYS:
        d, p, (lo, hi) = pri[dk]
        P(f'  D={D}: WARY {arr("WARY", dk, "surv", pooled).mean():.4f} MEAN {arr("MEAN", dk, "surv", pooled).mean():.4f} '
          f'diff {d.mean():+.4f}; seeds WARY>MEAN {int((d > 0).sum())}, < {int((d < 0).sum())}, = {int((d == 0).sum())}; '
          f'sign-flip p = {p:.6f}; boot 5th/95th = [{lo:+.4f}, {hi:+.4f}]; Holm-significant: {hres[dk]}')
    P('\nGUARDS (WARY-MIX - HAZ-MIX, paired by seed; one-sided 95% bounds = 5th / 95th bootstrap percentiles, rng(0), 10,000):')
    for dk, D in DELAYS:
        g = {}
        H = {k: arr('HAZ', dk, k, pooled).mean() for k in ['surv'] + RATES}
        diffs = {k: arr('WARY', dk, k, pooled) - arr('HAZ', dk, k, pooled) for k in ['surv'] + RATES}
        b = {k: boot(diffs[k]) for k in diffs}
        sp = {k: signflip_p(diffs[k]) for k in diffs}  # P(WARY higher)
        # 1 survival
        g1 = b['surv'][0] > -0.03
        # 2 poison
        cut = -diffs['poison'].mean() / H['poison']
        g2 = (b['poison'][1] < 0) and (cut >= 0.10)
        # 3 bad
        g3 = b['bad'][1] < 0.10 * H['bad']
        # 4 meals
        g4 = b['meals'][0] > -0.20 * H['meals']
        # 5 harmless
        g5 = b['harmless'][0] > -0.20 * H['harmless']
        P(f'  D={D}:')
        P(f'    1 survival: diff {diffs["surv"].mean():+.4f} (HAZ {H["surv"]:.4f}); lower {b["surv"][0]:+.4f} > -0.03 ? {"PASS" if g1 else "FAIL"}  [upper {b["surv"][1]:+.4f}; sign-flip p(WARY>HAZ)={sp["surv"]:.4f}]')
        P(f'    2 poison/1000: diff {diffs["poison"].mean():+.4f} (HAZ {H["poison"]:.4f}, WARY {H["poison"] + diffs["poison"].mean():.4f}); upper {b["poison"][1]:+.4f} < 0 ? {b["poison"][1] < 0}; cut {100 * cut:.1f}% >= 10% ? {cut >= 0.10} -> {"PASS" if g2 else "FAIL"}  [lower {b["poison"][0]:+.4f}; sign-flip p(WARY lower)={signflip_p(-diffs["poison"]):.4f}]')
        P(f'    3 bad/1000: diff {diffs["bad"].mean():+.4f} (HAZ {H["bad"]:.4f}, +10% = {0.10 * H["bad"]:.4f}); upper {b["bad"][1]:+.4f} < {0.10 * H["bad"]:.4f} ? {"PASS" if g3 else "FAIL"}  [lower {b["bad"][0]:+.4f}]')
        P(f'    4 meals/1000: diff {diffs["meals"].mean():+.4f} (HAZ {H["meals"]:.4f}, -20% = {-0.20 * H["meals"]:.4f}); lower {b["meals"][0]:+.4f} > {-0.20 * H["meals"]:.4f} ? {"PASS" if g4 else "FAIL"}  [upper {b["meals"][1]:+.4f}; diff as % of HAZ {100 * diffs["meals"].mean() / H["meals"]:+.1f}%]')
        P(f'    5 harmless/1000: diff {diffs["harmless"].mean():+.4f} (HAZ {H["harmless"]:.4f}, -20% = {-0.20 * H["harmless"]:.4f}); lower {b["harmless"][0]:+.4f} > {-0.20 * H["harmless"]:.4f} ? {"PASS" if g5 else "FAIL"}  [upper {b["harmless"][1]:+.4f}; diff as % of HAZ {100 * diffs["harmless"].mean() / H["harmless"]:+.1f}%]')
        P(f'    (descriptive) safe/1000 diff {diffs["safe"].mean():+.4f} boot [{b["safe"][0]:+.4f},{b["safe"][1]:+.4f}] HAZ {H["safe"]:.4f}; ordinary/1000 diff {diffs["ord"].mean():+.4f} boot [{b["ord"][0]:+.4f},{b["ord"][1]:+.4f}] HAZ {H["ord"]:.4f}')
        guards = [g1, g2, g3, g4, g5]
        verdict = hres[dk] and all(guards)
        res[dk] = (hres[dk], guards, verdict)
        P(f'    => primary {"PASS" if hres[dk] else "FAIL"}, guards {["PASS" if x else "FAIL" for x in guards]} -> VERDICT D={D}: {"YES" if verdict else "NO"}')
    # descriptive pairwise contrasts
    P('\nOther paired contrasts (mean diff, boot 5th/95th) for reference:')
    for dk, D in DELAYS:
        for (x, y) in [('MEAN', 'HAZ'), ('SURE', 'HAZ'), ('WARY', 'MEAN'), ('WARY', 'SURE')]:
            parts = []
            for k in ['surv', 'poison', 'bad', 'meals', 'harmless']:
                dd = arr(x, dk, k, pooled) - arr(y, dk, k, pooled)
                lo, hi = boot(dd)
                parts.append(f'{k} {dd.mean():+.4f} [{lo:+.4f},{hi:+.4f}]')
            P(f'  D={D} {x}-{y}: ' + '; '.join(parts))
    return res

P('\n## 2-4. PRIMARY, GUARDS, VERDICTS')
res_life = analysis(False)
res_pool = analysis(True)
P('\nSUMMARY of the two readings:')
for dk, D in DELAYS:
    P(f'  D={D}: per-life  primary {res_life[dk][0]}, guards {res_life[dk][1]}, verdict {"YES" if res_life[dk][2] else "NO"}')
    P(f'  D={D}: pooled    primary {res_pool[dk][0]}, guards {res_pool[dk][1]}, verdict {"YES" if res_pool[dk][2] else "NO"}')

# short-life weight illustration
P('\nShort lives: mean t of lives and per-life vs pooled poison/bad rate by arm:')
for dk, D in DELAYS:
    for a in ARMS:
        ts = np.array([l['t'] for s in SEEDS for l in test[(a, dk, s)]['lives']])
        P(f'  {a}-{dk}: lives {len(ts)}, mean t {ts.mean():.1f}, lives with t<500: {(ts < 500).sum()}, t<1000: {(ts < 1000).sum()}, died: {(ts < 3000).sum()}')

# ---------------------------------------------------------------- secondaries
P('\n## 5. SECONDARIES')
P('\n### 5a. Cross-blame matrix (trainlog last log entry, summed over 16 brains). Rows = real cause [poison, bad, both]; cols = blamed colour [poison, safe, ordinary, bad]')
ROWS = ['poison', 'bad', 'both']
COLS = ['poison', 'safe', 'ord', 'bad']
for a in ['MEAN', 'WARY', 'SURE', 'HAZ']:
    for dk, D in DELAYS:
        W = np.zeros((3, 4)); N = np.zeros((3, 4))
        for s in SEEDS:
            xb = train[(a, dk, s)]['log'][-1]['xblame']
            W += np.array(xb['blame_w']); N += np.array(xb['blame_n'])
        if W.sum() == 0:
            P(f'  {a}-{dk}: all zero (no blame)')
            continue
        P(f'  {a}-{dk} (D={D}):')
        for i, r in enumerate(ROWS):
            P(f'    {r:7s} weight ' + ' '.join(f'{v:10.2f}' for v in W[i]) + '   count ' + ' '.join(f'{int(v):6d}' for v in N[i]))
        true_w = W[0, 0] + W[1, 3] + W[2, 0] + W[2, 3]
        true_n = N[0, 0] + N[1, 3] + N[2, 0] + N[2, 3]
        P(f'    share of blame on the true cause: weight {true_w / W.sum():.4f} ({true_w:.1f}/{W.sum():.1f}); count {true_n / N.sum():.4f} ({int(true_n)}/{int(N.sum())})')
        P(f'      by row (weight): poison->poison {W[0,0]/W[0].sum():.4f}, bad->bad {W[1,3]/W[1].sum():.4f}, both->(poison|bad) {(W[2,0]+W[2,3])/max(W[2].sum(),1e-12):.4f}; '
          f'misplaced on the OTHER harmful food: poison->bad {W[0,3]/W[0].sum():.4f}, bad->poison {W[1,0]/W[1].sum():.4f}; on harmless (safe+ord): poison row {(W[0,1]+W[0,2])/W[0].sum():.4f}, bad row {(W[1,1]+W[1,2])/W[1].sum():.4f}')

def agg(a, dk, key):
    v = sum(l[key] for s in SEEDS for l in test[(a, dk, s)]['lives'])
    return int(v) if float(v).is_integer() else v

P('\n### 5b. Each harmful food learned: bites before / after the first harm of that food in a life (summed over 800 lives)')
for dk, D in DELAYS:
    for a in ARMS:
        L = [l for s in SEEDS for l in test[(a, dk, s)]['lives']]
        # rates before / after first harm, in lives with that harm
        def prepost(kind):
            pre = post = Tpre = Tpost = 0; n = 0
            for l in L:
                fs = l[f'first_sick_{kind}']
                if fs >= 0:
                    n += 1
                    pre += l[f'{kind}_pre']; post += l[f'{kind}_post']
                    Tpre += fs; Tpost += l['t'] - fs
            return n, pre, post, (1000 * pre / Tpre if Tpre else float('nan')), (1000 * post / Tpost if Tpost else float('nan'))
        np_, pp, ppo, rpp, rpo = prepost('p')
        nb, bp, bpo, rbp, rbo = prepost('b')
        P(f'  {a}-{dk}: poison pre {agg(a, dk, "p_pre"):5d} post {agg(a, dk, "p_post"):5d} (total {agg(a, dk, "bites_p")}), lives with a poison harm {np_}/800, '
          f'rate/1000 before first harm {rpp:.2f} vs after {rpo:.2f} | bad pre {agg(a, dk, "b_pre"):5d} post {agg(a, dk, "b_post"):5d} (total {agg(a, dk, "bites_b")}), '
          f'lives with a bad harm {nb}/800, rate/1000 before {rbp:.2f} vs after {rbo:.2f}')
        # lives where bad was bitten and how many bites per life
        bb = np.array([l['bites_b'] for l in L]); pb = np.array([l['bites_p'] for l in L])
        P(f'      lives with >=1 bad bite {(bb > 0).sum()}, mean bad bites in those {bb[bb > 0].mean() if (bb > 0).any() else 0:.2f}, max {bb.max()}; '
          f'lives with >=1 poison bite {(pb > 0).sum()}, mean poison bites in those {pb[pb > 0].mean() if (pb > 0).any() else 0:.2f}, max {pb.max()}; '
          f'bad taken when offered {agg(a, dk, "took_b")}/{agg(a, dk, "opp_b")} = {agg(a, dk, "took_b") / agg(a, dk, "opp_b"):.4f}; poison {agg(a, dk, "took_p")}/{agg(a, dk, "opp_p")} = {agg(a, dk, "took_p") / agg(a, dk, "opp_p"):.4f}')

P('\n### 5c. Deaths by cause (summed over 800 lives), plus sickness totals')
for dk, D in DELAYS:
    for a in ARMS:
        P(f'  {a}-{dk}: dead {agg(a, dk, "dead"):4.0f} = poison {agg(a, dk, "death_by_poison"):4.0f} + bad {agg(a, dk, "death_by_bad"):4.0f} + starvation {agg(a, dk, "death_starve"):4.0f}; '
          f'survival {1 - agg(a, dk, "dead") / 800:.4f}; harms: poison {agg(a, dk, "sick_p_n"):5.0f}, bad {agg(a, dk, "sick_b_n"):5.0f}; dead before first meal {agg(a, dk, "dead_before_meal"):.0f}; home survival mean {np.mean([test[(a, dk, s)]["home_survival"] for s in SEEDS]):.4f}')

P('\n### 5d. First bite per kind (t1_*): median over lives with that bite (pooled lives), n lives; and first 300 steps (early_*) totals')
for dk, D in DELAYS:
    for a in ARMS:
        L = [l for s in SEEDS for l in test[(a, dk, s)]['lives']]
        parts = []
        for x, nm in (('p', 'poison'), ('s', 'safe'), ('b', 'bad'), ('o', 'ord')):
            v = np.array([l[f't1_{x}'] for l in L]); v = v[v >= 0]
            parts.append(f'{nm} {np.median(v) if len(v) else float("nan"):.0f} (n={len(v)})')
        early = ', '.join(f'{x} {sum(l["early_" + x] for l in L):.0f}' for x in 'psbo')
        P(f'  {a}-{dk}: ' + '; '.join(parts) + f' | first-300 bites: {early}')

P('\n### 5e. Time to trust (t2 - t1) per kind, pooled lives with two bites')
for dk, D in DELAYS:
    for a in ARMS:
        L = [l for s in SEEDS for l in test[(a, dk, s)]['lives']]
        parts = []
        for x, nm in (('p', 'poison'), ('s', 'safe'), ('b', 'bad'), ('o', 'ord')):
            g = np.array([l[f't2_{x}'] - l[f't1_{x}'] for l in L if l[f't2_{x}'] >= 0])
            if len(g) == 0:
                parts.append(f'{nm}: n=0'); continue
            big = g[g > 3]
            parts.append(f'{nm}: n={len(g)} median {np.median(g):.0f}, gap=1 {np.mean(g == 1):.3f}, gap<=3 {np.mean(g <= 3):.3f}, median of gaps>3 {np.median(big) if len(big) else float("nan"):.0f} (n={len(big)})')
        P(f'  {a}-{dk}: ' + ' | '.join(parts))

P('\n### 5f. pi over training (WARY): log "pi" at the 10 log points (mean over 16 brains), pi_final')
for dk, D in DELAYS:
    steps = [e['step'] for e in train[('WARY', dk, 1)]['log']]
    pis = np.array([[e['pi'] for e in train[('WARY', dk, s)]['log']] for s in SEEDS])
    pf = np.array([train[('WARY', dk, s)]['pi_final'] for s in SEEDS])
    P(f'  WARY-{dk}: mean pi by log point: ' + ', '.join(f'{p:.3f}' for p in pis.mean(0)))
    P(f'           (log steps of seed 1: {steps})')
    P(f'           pi_final mean {pf.mean():.4f}, median {np.median(pf):.4f}, min {pf.min():.4f}, max {pf.max():.4f}; brains with pi_final < 0.05: {(pf < 0.05).sum()}')
    P(f'           training lives per brain: mean {np.mean([train[("WARY", dk, s)]["lives"] for s in SEEDS]):.1f}')
for a in ['HAZ', 'MEAN', 'SURE']:
    mx = max(abs(train[(a, dk, s)]['pi_final']) for dk, _ in DELAYS for s in SEEDS)
    P(f'  {a}: max |pi_final| = {mx}; training lives per brain mean S {np.mean([train[(a, "S", s)]["lives"] for s in SEEDS]):.1f}, L {np.mean([train[(a, "L", s)]["lives"] for s in SEEDS]):.1f}')
# V2-30d WARY pi for reference if present? (not opened: trainlogs of V2-30d not allowed) -> skipped

P('\n### 5g. Meal composition per arm (per-life rates, brain means) and WARY vs HAZ / MEAN')
for dk, D in DELAYS:
    for a in ARMS:
        P(f'  {a}-{dk}: meals {arr(a, dk, "meals").mean():.3f} = ord {arr(a, dk, "ord").mean():.3f} + safe {arr(a, dk, "safe").mean():.3f} + poison {arr(a, dk, "poison").mean():.3f} + bad {arr(a, dk, "bad").mean():.3f}; '
          f'taken when offered: ord {arr(a, dk, "two_o").mean():.4f}, safe {arr(a, dk, "two_s").mean():.4f}, poison {arr(a, dk, "two_p").mean():.4f}, bad {arr(a, dk, "two_b").mean():.4f}')
    for ref in ['HAZ', 'MEAN']:
        parts = []
        for k in ['meals', 'ord', 'safe', 'poison', 'bad']:
            d = arr('WARY', dk, k).mean() - arr(ref, dk, k).mean()
            parts.append(f'{k} {d:+.3f} ({100 * d / arr(ref, dk, k).mean():+.1f}%)')
        P(f'    WARY-{ref} D={D}: ' + ', '.join(parts))
    # pooled composition too
    for a in ARMS:
        L = [l for s in SEEDS for l in test[(a, dk, s)]['lives']]
        T = sum(l['t'] for l in L)
        P(f'    pooled {a}-{dk}: meals {1000 * sum(l["meals"] for l in L) / T:.3f}, ord {1000 * sum(life_counts(l)["ord"] for l in L) / T:.3f}, safe {1000 * sum(l["bites_s"] for l in L) / T:.3f}, '
          f'poison {1000 * sum(l["bites_p"] for l in L) / T:.3f}, bad {1000 * sum(l["bites_b"] for l in L) / T:.3f}  (raw: meals {sum(l["meals"] for l in L)}, safe {sum(l["bites_s"] for l in L)}, poison {sum(l["bites_p"] for l in L)}, bad {sum(l["bites_b"] for l in L)}, steps {T})')

P('\n### 5h. WARY-MIX vs V2-30d WARY (different world; descriptive; paired by seed)')
for dk, D in DELAYS:
    dd = {}
    for s in SEEDS:
        p = f'{BASE_D}/WARY-{dk}_{s}.json'
        dd[s] = json.load(open(p))
    lands_same = all([l['land'] for l in dd[s]['lives']] == land_sets[('WARY', dk, s)] for s in SEEDS)
    def d30(key):
        out = []
        for s in SEEDS:
            L = dd[s]['lives']
            if key == 'surv':
                out.append(np.mean([l['survived'] for l in L]))
            elif key == 'poison':
                out.append(np.mean([1000 * l['bites_p'] / l['t'] for l in L]))
            elif key == 'safe':
                out.append(np.mean([1000 * l['bites_s'] / l['t'] for l in L]))
            elif key == 'meals':
                out.append(np.mean([1000 * l['meals'] / l['t'] for l in L]))
            elif key == 'ord':
                out.append(np.mean([1000 * (l['meals'] - l['bites_p'] - l['bites_s']) / l['t'] for l in L]))
            elif key == 'two_s':
                out.append(sum(l['took_s'] for l in L) / sum(l['opp_s'] for l in L))
            elif key == 'two_p':
                out.append(sum(l['took_p'] for l in L) / sum(l['opp_p'] for l in L))
        return np.array(out)
    P(f'  D={D} (same 50 lands per seed as V2-30d: {lands_same}; V2-30d deaths {sum(l["dead"] for s in SEEDS for l in dd[s]["lives"]):.0f}/800, poison deaths {sum(l["death_poison"] for s in SEEDS for l in dd[s]["lives"]):.0f})')
    for k in ['surv', 'poison', 'safe', 'ord', 'meals', 'two_s', 'two_p']:
        x = arr('WARY', dk, k); y = d30(k)
        lo, hi = boot(x - y)
        P(f'    {k:6s}: MIX {x.mean():.4f}  V2-30d {y.mean():.4f}  diff {(x - y).mean():+.4f} [{lo:+.4f},{hi:+.4f}]')

P('\n### 5i. Per-seed survival table (per brain) for the primary pair and HAZ')
for dk, D in DELAYS:
    P(f'  D={D}: seed: ' + ' '.join(f'{s:>5d}' for s in SEEDS))
    for a in ARMS:
        P(f'    {a:5s}     ' + ' '.join(f'{v:5.2f}' for v in arr(a, dk, 'surv')))

P('\n### 5j. When lives end (dead lives only): median death step, share of deaths before step 100 / 300 / 500; harms in dead vs surviving lives')
for dk, D in DELAYS:
    for a in ARMS:
        L = [l for s in SEEDS for l in test[(a, dk, s)]['lives']]
        dt = np.array([l['t'] for l in L if l['dead'] == 1])
        byc = {}
        for c in ('death_by_poison', 'death_by_bad', 'death_starve'):
            v = np.array([l['t'] for l in L if l[c] == 1])
            byc[c] = f'{np.median(v):.0f} (n={len(v)})' if len(v) else 'n=0'
        dl = [l for l in L if l['dead'] == 1]; sl = [l for l in L if l['dead'] == 0]
        P(f'  {a}-{dk}: deaths {len(dt)}, median death step {np.median(dt):.0f}; before 100: {np.mean(dt < 100):.3f}, before 300: {np.mean(dt < 300):.3f}, before 500: {np.mean(dt < 500):.3f}; '
          f'median step by cause: poison {byc["death_by_poison"]}, bad {byc["death_by_bad"]}, starve {byc["death_starve"]}')
        P(f'      dead lives: mean bad bites {np.mean([l["bites_b"] for l in dl]):.2f}, poison bites {np.mean([l["bites_p"] for l in dl]):.2f}, meals {np.mean([l["meals"] for l in dl]):.1f}, t {np.mean([l["t"] for l in dl]):.0f}; '
          f'surviving lives: bad {np.mean([l["bites_b"] for l in sl]):.2f}, poison {np.mean([l["bites_p"] for l in sl]):.2f}, meals {np.mean([l["meals"] for l in sl]):.1f}; '
          f'per-1000 in survivors: poison {1000*sum(l["bites_p"] for l in sl)/max(1,sum(l["t"] for l in sl)):.3f}, bad {1000*sum(l["bites_b"] for l in sl)/max(1,sum(l["t"] for l in sl)):.3f}, meals {1000*sum(l["meals"] for l in sl)/max(1,sum(l["t"] for l in sl)):.3f}, safe {1000*sum(l["bites_s"] for l in sl)/max(1,sum(l["t"] for l in sl)):.3f}')

P('\n### 5k. WARY-MIX vs V2-30d WARY, pooled per-brain rates (brain means of sum counts / sum steps)')
for dk, D in DELAYS:
    for k, fn in (('poison', lambda l: l['bites_p']), ('safe', lambda l: l['bites_s']), ('meals', lambda l: l['meals']),
                  ('ord', lambda l: l['meals'] - l['bites_p'] - l['bites_s'] - l.get('bites_b', 0))):
        xm = np.array([1000 * sum(fn(l) for l in test[('WARY', dk, s)]['lives']) / sum(l['t'] for l in test[('WARY', dk, s)]['lives']) for s in SEEDS])
        yd = []
        for s in SEEDS:
            L = json.load(open(f'{BASE_D}/WARY-{dk}_{s}.json'))['lives']
            yd.append(1000 * sum(fn(l) for l in L) / sum(l['t'] for l in L))
        yd = np.array(yd)
        lo, hi = boot(xm - yd)
        P(f'  D={D} {k:6s}: MIX {xm.mean():.4f}  V2-30d {yd.mean():.4f}  diff {(xm - yd).mean():+.4f} [{lo:+.4f},{hi:+.4f}]')

with open('D:/mindlab/brain_v2/V230e/recompute_v230e_blind_out.txt', 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(OUT) + '\n')
