"""Blind recompute of the 'same thing' test, from the raw files and the locked plan only."""
import os, hashlib, collections
import numpy as np

D = 'D:/mindlab/portable/output/same_thing/'
ARMS = ['today', 'fades', 'decay', 'small', 'surgery', 'both', 'newborn', 'random']
SEEDS = list(range(4096, 4192)); N = len(SEEDS)
ROADS = ['same', 'turned']
EXN = ['home, grown up', 'there, first day', 'there, after 300', 'there, after 1000', 'home again']

# ---------------------------------------------------------------- load and check
print('=== 0. FILES ===')
Z = {}; bad = []
for a in ARMS:
    for s in SEEDS:
        p = f'{D}{a}_{s}.npz'
        if not os.path.exists(p): bad.append((a, s, 'missing')); continue
        with np.load(p) as z: Z[a, s] = {k: z[k] for k in z.files}
        for r in ROADS:
            if Z[a, s][r].shape != (1000, 5): bad.append((a, s, r, Z[a, s][r].shape))
            e = Z[a, s].get(r + '_exams')
            if a != 'random' and (e is None or e.shape != (5, 40, 2)): bad.append((a, s, r, 'exam', None if e is None else e.shape))
print('files read:', len(Z), 'of', len(ARMS) * N, '| wrong or missing:', bad or 'none')
print('random exam arrays (empty):', set(Z['random', s][r + '_exams'].shape for s in SEEDS for r in ROADS if r + '_exams' in Z['random', s]))
L = {(a, r): np.stack([Z[a, s][r] for s in SEEDS]) for a in ARMS for r in ROADS}
E = {(a, r): np.stack([Z[a, s][r + '_exams'] for s in SEEDS]) for a in ARMS if a != 'random' for r in ROADS}
bal = {k: 100 * ((v[..., 0] == 1).mean(2) - (v[..., 0] == 0).mean(2)) for k, v in E.items()}   # [bob, exam]

IDX = np.random.default_rng(0).integers(0, N, (10000, N))   # a fresh seed-0 generator for each number = these draws
def ci(x, f=np.mean, idx=None):
    x = np.asarray(x, float)
    if idx is None: idx = IDX if len(x) == N else np.random.default_rng(0).integers(0, len(x), (10000, len(x)))
    b = f(x[idx], axis=1)
    return f(x), np.percentile(b, 2.5), np.percentile(b, 97.5)
def show(x, f=np.mean, d=1): return '%+.*f [%+.*f, %+.*f]' % sum(((d, v) for v in ci(x, f)), ())
def hun(a, r, n): return 100 * L[a, r][:, :n, 0].mean(1)
def tot(a, r, n, c): return L[a, r][:, :n, c].sum(1)
yn = lambda b: 'YES' if b else 'NO'

# ---------------------------------------------------------------- rules
print('\n=== 1. THE FIVE RULES (mean over 96 Bobs, 95% bootstrap, 10,000 draws, seed 0) ===')
V = {}
b = bal['today', 'same']
m1, m2 = ci(b[:, 1]), ci(b[:, 0] - b[:, 1])
print('1a TODAY there, first day, balance      ', show(b[:, 1]), yn(m1[1] > 0))
print('1b TODAY home minus there               ', show(b[:, 0] - b[:, 1]), yn(m2[1] > 0))
V[1] = m1[1] > 0 and m2[1] > 0
d2 = hun('fades', 'same', 300) - hun('today', 'same', 300); m = ci(d2)
dd = tot('fades', 'same', 300, 1) - tot('today', 'same', 300, 1)
print('2  FADES-TODAY hunger, 300 steps, same  ', show(d2), '| interval below 0:', yn(m[2] < 0), '| mean <= -5:', yn(m[0] <= -5))
print('   deaths in 300 steps: fades %.2f today %.2f, difference' % (tot('fades', 'same', 300, 1).mean(), tot('today', 'same', 300, 1).mean()), show(dd, d=2), '| <= 0:', yn(dd.mean() <= 0))
V[2] = m[2] < 0 and m[0] <= -5 and dd.mean() <= 0
d3 = bal['fades', 'same'][:, 0] - b[:, 0]; m = ci(d3)
print('3  FADES-TODAY balance at home          ', show(d3), '| lower end above -6:', yn(m[1] > -6)); V[3] = m[1] > -6
ok = []
for o in ['decay', 'small']:
    x = hun('fades', 'same', 300) - hun(o, 'same', 300); m = ci(x); ok.append(m[2] < 0)
    xd = tot('fades', 'same', 300, 1) - tot(o, 'same', 300, 1)
    print(f'4  FADES-{o.upper():5s} hunger, 300 steps, same  ', show(x), '| interval below 0:', yn(m[2] < 0),
          '| (strict reading, also mean <= -5 and deaths <= 0: %s, deaths %+.2f)' % (yn(m[2] < 0 and m[0] <= -5 and xd.mean() <= 0), xd.mean()))
V[4] = all(ok)
d5 = hun('fades', 'turned', 1000) - hun('today', 'turned', 1000); m = ci(d5)
print('5  FADES-TODAY hunger, 1000 steps, turned', show(d5), '| upper end below +5:', yn(m[2] < 5), '| harm:', yn(m[1] > 0 and m[0] >= 5)); V[5] = m[2] < 5
for k, v in V.items(): print('   RULE', k, yn(v))
print('   TOOLBOX (2 to 5 all yes):', yn(all(V[k] for k in (2, 3, 4, 5))))

print('\n--- other readings of the wording ---')
print('"middle" as median, with bootstrap of the median:')
for n, x in [('1a', b[:, 1]), ('1b', b[:, 0] - b[:, 1]), ('2', d2), ('2 deaths', dd), ('3', d3),
             ('4 decay', hun('fades', 'same', 300) - hun('decay', 'same', 300)), ('4 small', hun('fades', 'same', 300) - hun('small', 'same', 300)), ('5', d5)]:
    print('   %-9s' % n, show(x, np.median))
print('one generator running through all comparisons, 200 other seeds: ends of the intervals (min..max)')
for n, x in [('1a', b[:, 1]), ('1b', b[:, 0] - b[:, 1]), ('2', d2), ('3', d3), ('4 decay', hun('fades', 'same', 300) - hun('decay', 'same', 300)),
             ('4 small', hun('fades', 'same', 300) - hun('small', 'same', 300)), ('5', d5)]:
    q = np.array([np.percentile(x[np.random.default_rng(s).integers(0, N, (2000, N))].mean(1), [2.5, 97.5]) for s in range(1, 201)])
    print('   %-9s lower %.1f..%.1f  upper %.1f..%.1f' % (n, q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()))
def bal2(v):
    g, k = (v[..., 0] == 1).sum(2), (v[..., 0] == 0).sum(2); return 100 * (g - k) / np.maximum(g + k, 1)
c1, c2 = bal2(E['today', 'same']), bal2(E['fades', 'same'])
print('balance over rooms WITH a bite only: 1a', show(c1[:, 1]), '1b', show(c1[:, 0] - c1[:, 1]), '3', show(c2[:, 0] - c1[:, 0]))

# ---------------------------------------------------------------- tables
print('\n=== 2. TABLES (no verdict) ===')
for r in ROADS:
    print(f'\n--- road: {r} --- hunger (0-100), mean [95%]')
    print('%-8s %-24s %-24s' % ('arm', 'first 300', 'first 1000'))
    for a in ARMS: print('%-8s %-24s %-24s' % (a, show(hun(a, r, 300)), show(hun(a, r, 1000))))
    print('%-8s | %-34s | %-34s' % ('per Bob', 'first 300: deaths good bad still%', 'first 1000: deaths good bad still%'))
    for a in ARMS:
        print('%-8s | ' % a + ' | '.join('%6.2f %6.1f %6.1f %6.1f' % (tot(a, r, n, 1).mean(), tot(a, r, n, 2).mean(), tot(a, r, n, 3).mean(), 100 * L[a, r][:, :n, 4].mean()) for n in (300, 1000)))
    print('exams, balance:  ' + ' | '.join(EXN))
    for a in ARMS[:-1]: print('%-8s ' % a + ' '.join('%-22s' % show(bal[a, r][:, k]) for k in range(5)))
    print('exams, rooms without a bite (%) and mean steps:')
    for a in ARMS[:-1]: print('%-8s ' % a + ' '.join('%5.1f%% %5.1f ' % (100 * (E[a, r][:, k, :, 0] == -1).mean(), E[a, r][:, k, :, 1].mean()) for k in range(5)))
    print('FADES minus other arm, hunger 300 / 1000 / deaths 300 / deaths 1000')
    for a in ARMS:
        if a == 'fades': continue
        print('%-8s ' % a + ' '.join('%-24s' % show(hun('fades', r, n) - hun(a, r, n)) for n in (300, 1000)) + ' '.join('%-24s' % show(tot('fades', r, n, 1) - tot(a, r, n, 1), d=2) for n in (300, 1000)))
print('\nTODAY minus RANDOM and NEWBORN, hunger 300 / 1000')
for r in ROADS:
    for a in ['random', 'newborn']: print('%-7s %-8s' % (r, a), show(hun('today', r, 300) - hun(a, r, 300)), ' ', show(hun('today', r, 1000) - hun(a, r, 1000)))
print('FADES minus TODAY by exam (same road):', ' | '.join(show(bal['fades', 'same'][:, k] - bal['today', 'same'][:, k]) for k in range(5)))
print('FADES minus TODAY by exam (turned)   :', ' | '.join(show(bal['fades', 'turned'][:, k] - bal['today', 'turned'][:, k]) for k in range(5)))
print('FADES minus TODAY same road: good/bad bites/still% in 300:', show(tot('fades', 'same', 300, 2) - tot('today', 'same', 300, 2)), show(tot('fades', 'same', 300, 3) - tot('today', 'same', 300, 3)), show((tot('fades', 'same', 300, 4) - tot('today', 'same', 300, 4)) / 3))
print('FADES minus TODAY same road: good/bad bites/still% in 1000:', show(tot('fades', 'same', 1000, 2) - tot('today', 'same', 1000, 2)), show(tot('fades', 'same', 1000, 3) - tot('today', 'same', 1000, 3)), show((tot('fades', 'same', 1000, 4) - tot('today', 'same', 1000, 4)) / 10))

# ---------------------------------------------------------------- checks
print('\n=== 3. CHECKS ===')
print('values: nan/inf', sum(int((~np.isfinite(v)).sum()) for v in L.values()), '| hunger min/max', min(v[..., 0].min() for v in L.values()), max(v[..., 0].max() for v in L.values()),
      '| columns 1-4 only 0/1:', all(np.isin(v[..., 1:], (0, 1)).all() for v in L.values()), '| good and bad on one step:', sum(int((v[..., 2] * v[..., 3]).sum()) for v in L.values()))
print('exam codes', sorted(set(np.concatenate([np.unique(v[..., 0]) for v in E.values()]).tolist())), 'steps min/max', min(v[..., 1].min() for v in E.values()), max(v[..., 1].max() for v in E.values()),
      '| no-bite rooms: steps used', dict(collections.Counter(np.concatenate([v[..., 1][v[..., 0] == -1] for v in E.values()]).tolist()).most_common(3)))
for a in ARMS[:-1]:
    e, f = E[a, 'same'], E[a, 'turned']
    mir = np.where(e[:, 1, :, 0] < 0, -1, 1 - e[:, 1, :, 0])
    print('%-8s exam 0 the same in both roads: %d of 96 | first day there, turned = exact mirror of same: %d of 96' % (a, sum((e[i, 0] == f[i, 0]).all() for i in range(N)), sum((mir[i] == f[i, 1, :, 0]).all() and (e[i, 1, :, 1] == f[i, 1, :, 1]).all() for i in range(N))))
for a in ['surgery', 'fades', 'decay', 'small', 'both', 'newborn']:
    print('exam 0 the same as today: %-8s %d of 96' % (a, sum((E[a, 'same'][i, 0] == E['today', 'same'][i, 0]).all() for i in range(N))))
print('hunger replayed from the events (start 0.30; +0.005 a step; bad +0.2; good -G, not below 0; at 1.0 death, then 0.30):')
best = None
for G in np.arange(0.05, 1.01, 0.05):
    w = 0
    for v in L.values():
        prev = np.concatenate([np.full((N, 1), .3), np.where(v[:, :-1, 1] == 1, .3, v[:, :-1, 0])], 1)
        w += (np.abs(np.clip(prev + .005 + .2 * v[..., 3] - G * v[..., 2], 0, 1) - v[..., 0]) > 1e-6).sum()
    if best is None or w < best[1]: best = (G, w)
print('   best G = %.2f, steps that do not fit: %d of %d' % (best[0], best[1], 16 * N * 1000))
pd = sum(int(((v[..., 0] >= 1 - 1e-9) != (v[..., 1] == 1)).sum()) for v in L.values())
print('   steps where "hunger = 1" and "died" disagree:', pd)
print('   share of deaths that fall on a bad bite: ' + ', '.join('%s %s %.0f%%' % (a, r, 100 * (L[a, r][..., 1] * L[a, r][..., 3]).sum() / max(L[a, r][..., 1].sum(), 1)) for r in ROADS for a in ['today', 'fades', 'random']))
h = collections.defaultdict(list)
for (a, s), z in Z.items():
    for r in ROADS: h[hashlib.md5(z[r].tobytes()).hexdigest()].append((a, s, r))
print('lives that are exact copies of each other:', [v for v in h.values() if len(v) > 1] or 'none')
h = collections.defaultdict(list)
for (a, s), z in Z.items():
    if a != 'random':
        for r in ROADS: h[hashlib.md5(z[r + '_exams'].tobytes()).hexdigest()].append((a, s, r))
print('exam sheets that are exact copies:', [v for v in h.values() if len(v) > 1] or 'none')
for a in ARMS:
    x, y = L[a, 'same'], L[a, 'turned']; k = 0; first = []
    for i in range(N):
        q = np.nonzero(x[i, :, 2] + x[i, :, 3] + y[i, :, 2] + y[i, :, 3])[0]; f = q[0] if len(q) else 1000
        k += bool((x[i, :f] == y[i, :f]).all() and (f == 1000 or (x[i, f, 2] == y[i, f, 3] and x[i, f, 3] == y[i, f, 2]))); first.append(f)
    print('%-8s same and turned road equal up to the first bite, then mirrored: %d of 96 | Bobs without any bite in 300 steps: same %d turned %d, in 1000: %d %d | still > 90%% of first 300: %d %d' % (
        a, k, *(int((tot(a, r, n, 2) + tot(a, r, n, 3) == 0).sum()) for n in (300, 1000) for r in ROADS), *(int((tot(a, r, 300, 4) > 270).sum()) for r in ROADS)))
print('still and bite on one step:', sum(int((v[..., 4] * (v[..., 2] + v[..., 3])).sum()) for v in L.values()))

print('\n=== 4. DO A FEW BOBS CARRY RULES 2 AND 5? ===')
for n, x in [('rule 2', d2), ('rule 5', d5)]:
    o = np.argsort(np.abs(x - np.median(x))); s = np.sort(x)
    print(n, 'mean', show(x), '| median', show(x, np.median))
    print('   without the 5 Bobs farthest from the median:', show(x[o[:-5]]), '| 5 best for FADES out:', show(s[5:]), '| 5 worst for FADES out:', show(s[:-5]), '| 2 lowest and 3 highest out:', show(s[2:-3]))
    loo = (x.sum() - x) / (N - 1); print('   leave one out: mean between %.1f and %.1f | FADES lower in %d, higher in %d, equal %d | sd %.1f, min %.1f, max %.1f' % (loo.min(), loo.max(), (x < 0).sum(), (x > 0).sum(), (x == 0).sum(), x.std(ddof=1), x.min(), x.max()))
    print('   first 48 Bobs', show(x[:48]), '| last 48', show(x[48:]), '| farthest:', [(SEEDS[i], round(x[i], 1)) for i in o[-5:]])
print('\nhunger if the dead do not start again at 30 (100 from the first death on), FADES minus TODAY:')
def h100(a, r, n):
    v = L[a, r][:, :n]; return 100 * np.where(np.cumsum(v[..., 1], 1) > 0, 1.0, v[..., 0]).mean(1)
for r in ROADS:
    for n in (300, 1000): print('   %-6s %4d steps: fades %.1f today %.1f difference %s' % (r, n, h100('fades', r, n).mean(), h100('today', r, n).mean(), show(h100('fades', r, n) - h100('today', r, n))))
print('hunger per 100 steps, FADES minus TODAY:')
for r in ROADS: print('   %-6s' % r, ' '.join('%+.1f' % (100 * (L['fades', r][:, i:i+100, 0] - L['today', r][:, i:i+100, 0]).mean()) for i in range(0, 1000, 100)))
for r in ROADS:
    for n in (300, 1000): print('Bobs who died at least once, %s, %d: ' % (r, n) + ', '.join('%s %d' % (a, (tot(a, r, n, 1) > 0).sum()) for a in ARMS))

print('\n=== 5. RESTARTS THAT ARE NOT DEATHS (the plan does not mention them) ===')
at = collections.Counter(); fit = 0; per = {}
for (a, r), v in L.items():
    prev = np.concatenate([np.full((N, 1), .3), np.where(v[:, :-1, 1] == 1, .3, v[:, :-1, 0])], 1)
    ev = .005 + .2 * v[..., 3] - .35 * v[..., 2]
    odd = np.abs(np.clip(prev + ev, 0, 1) - v[..., 0]) > 1e-6
    fit += int((np.abs(np.clip(.3 + ev, 0, 1) - v[..., 0])[odd] < 1e-6).sum())
    for i in np.nonzero(odd)[1]: at[int(i) + 1] += 1
    per[a, r] = odd.sum(1).mean()
print('steps that do not fit the replay: %d, of these a fresh start at hunger 30: %d' % (sum(at.values()), fit))
print('they happen at step (counted from 1):', at.most_common(4), '| before step 301:', sum(v for k, v in at.items() if k < 301))
print('visible restarts per Bob:', ', '.join('%s %s %.2f' % (a, r, per[a, r]) for r in ROADS for a in ['today', 'fades']))
def replay(a, r, n):   # same bites, hunger carried on, new start at 30 only after a death
    v = L[a, r]; h = np.full(N, .3); out = np.zeros((N, n)); de = np.zeros(N)
    for t in range(n):
        h = np.clip(h + .005 + .2 * v[:, t, 3] - .35 * v[:, t, 2], 0, 1); out[:, t] = h
        dead = h >= 1 - 1e-9; de += dead; h = np.where(dead, .3, h)
    return 100 * out.mean(1), de
for r in ROADS:
    (f, fd), (t, td) = replay('fades', r, 1000), replay('today', r, 1000)
    print('rough replay without them, 1000 steps, %-6s: fades %.1f today %.1f, FADES-TODAY %s, deaths %s' % (r, f.mean(), t.mean(), show(f - t), show(fd - td, d=2)))
x = 100 * (L['fades', 'turned'][:, 300:, 0] - L['today', 'turned'][:, 300:, 0]).mean(1)
print('turned, FADES-TODAY hunger: steps 1-300', show(hun('fades', 'turned', 300) - hun('today', 'turned', 300)), '| steps 301-1000', show(x))
print('\nclose calls with two decimals: rule 2', show(d2, d=2), '| rule 2 median', show(d2, np.median, 2), '| rule 2 without 5 farthest', show(d2[np.argsort(np.abs(d2 - np.median(d2)))[:-5]], d=2),
      '| rule 5', show(d5, d=2), '| rule 5 median', show(d5, np.median, 2), '| rule 5 without 5 farthest', show(d5[np.argsort(np.abs(d5 - np.median(d5)))[:-5]], d=2))
t2 = d2[np.argsort(np.abs(d2 - np.median(d2)))[:-5]]
(f, _), (t, _) = replay('fades', 'turned', 1000), replay('today', 'turned', 1000)
print('on the line: rule 2 without 5 farthest, mean %.4f | rule 5 rough replay, upper end %.4f' % (t2.mean(), ci(f - t)[2]))
