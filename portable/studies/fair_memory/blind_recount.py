"""Independent recount from the raw files, written only from blind_brief.md.
No other script or result was read. Steps in the files start at 0 and a part p holds
steps ends[p-1] <= step < ends[p]; the part written beside each entry is used for counting."""
import json, os, sys, csv
import numpy as np

RAW = 'D:/mindlab/portable/output/fair_memory'
OUT = 'D:/mindlab/portable/output/fair_memory_blind'
WORLDS = ['hidden_two', 'hidden_four', 'visual_two', 'snake', 'buttons', 'snake_hands']
ARMS = ['today', 'today_more', 'forgets', 'no_keep', 'copies', 'bank', 'shared', 'told']
BOBS = list(range(71000000, 71000024))
DRAWS, SEED = 100000, 920417
MEALWORLDS = ('snake', 'snake_hands', 'buttons')
MEAS = ['survive', 'back', 'new', 'food', 'food_all', 'food500']
odd = []
info = {}

def check(w, a, b, d):
    t = f'{w}/{a}/{b}'
    def say(x): odd.append(f'{t}: {x}')
    if d['world'] != w or d['arm'] != a or d['bob'] != b: say('name inside file differs')
    plan, ends = d['plan'], d['ends']
    n = len(plan)
    if len(ends) != n: say(f'plan {n} letters, ends {len(ends)}')
    if any(y <= x for x, y in zip([0] + ends, ends)): say('ends not increasing')
    for name, rows, width in (('bites', d['bites'], 3), ('deaths', d['deaths'], 4)):
        if any(len(r) != width for r in rows): say(f'{name}: wrong width')
        st = [r[0] for r in rows]
        k = sum(y <= x for x, y in zip(st, st[1:]))
        if k: say(f'{name}: {k} steps not increasing')
        if any(not isinstance(v, int) for r in rows for v in r): say(f'{name}: non-integer value')
        k = sum(not 0 <= r[1] < n for r in rows)
        if k: say(f'{name}: {k} parts outside the plan')
        k = sum(not ((ends[r[1]-1] if r[1] else 0) <= r[0] < ends[r[1]]) for r in rows if 0 <= r[1] < n)
        if k: say(f'{name}: {k} entries whose step is not inside their part')
        k = sum(r[-1] not in (0, 1) for r in rows)
        if k: say(f'{name}: {k} last values not 0/1')
    if w in MEALWORLDS and any(r[2] != 1 for r in d['bites']): say('meal world with a bad bite')
    prev = -1
    k = 0
    for s, p, L, q in d['deaths']:
        if s - prev != L: k += 1
        prev = s
    if k: say(f'deaths: {k} lives whose length is not the gap between deaths')
    if sum(r[3] for r in d['deaths']) > len(d['deaths']): say('more starved than deaths')
    i = info.setdefault(w, {'plans': {}, 'ends': set(), 'maxlife': set(), 'maxstarved': 0})
    i['plans'][b] = i['plans'].get(b, plan)
    if i['plans'][b] != plan: say('plan differs from the other arms of this Bob')
    i['ends'].add(tuple(ends))
    i['maxlife'] |= {r[2] for r in d['deaths'] if r[3] == 0}
    i['maxstarved'] = max([i['maxstarved']] + [r[2] for r in d['deaths'] if r[3] == 1])

def measure(w, d, extra):
    plan, ends = d['plan'], d['ends']
    n = len(plan)
    de = [r for r in d['deaths'] if r[1] >= 1]
    sv = 100.0 if not de else 100.0 * (1 - sum(r[3] for r in de) / len(de))
    per = [[] for _ in range(n)]
    for s, p, g in d['bites']:
        per[p].append(g)
    back, new = [], []
    for p in range(1, n):
        f = per[p][:20]
        sc = (sum(1 for g in f if g == 1) - sum(1 for g in f if g == 0)) / 20 * 100
        if len(f) < 20: extra['short'] += 1
        if len(f) == 0: extra['empty'] += 1
        (back if plan[p] in plan[:p] else new).append(sc)
    steps = ends[-1] - ends[0]
    good = sum(sum(per[p]) for p in range(1, n))
    alln = sum(len(per[p]) for p in range(1, n))
    extra['nodeath'] += not de
    f5 = float('nan')
    if w == 'snake_hands':
        f5 = float(np.mean([2 * sum(1 for s, q, g in d['bites'] if q == p and ends[p-1] <= s < ends[p-1] + 500)
                            for p in (2, 3, 4, 5)]))
    return [sv, float(np.mean(back)) if back else 0.0, float(np.mean(new)) if new else 0.0,
            1000 * good / steps, 1000 * alln / steps, f5]

V, EX = {}, {}
part0 = {}
for w in WORLDS:
    for a in ARMS:
        folder = f'{RAW}/{w}/{a}'
        if not os.path.isdir(folder):
            odd.append(f'{w}/{a}: folder absent'); continue
        names = sorted(os.listdir(folder))
        want = [f'{b}.json' for b in BOBS]
        if names != want:
            odd.append(f'{w}/{a}: missing {sorted(set(want)-set(names))} extra {sorted(set(names)-set(want))}')
        ex = {'short': 0, 'empty': 0, 'nodeath': 0}
        rows = []
        for b in BOBS:
            with open(f'{folder}/{b}.json') as f: d = json.load(f)
            check(w, a, b, d)
            rows.append(measure(w, d, ex))
            key = hash(json.dumps([[r for r in d['bites'] if r[1] == 0], [r for r in d['deaths'] if r[1] == 0]]))
            part0.setdefault((w, b), {})[a] = key
            del d
        V[w, a] = np.array(rows); EX[w, a] = ex

rng = np.random.default_rng(SEED)
IDX = rng.integers(0, 24, size=(DRAWS, 24), dtype=np.int8)

def diff(w, a, b, m, level, share=False):
    j = MEAS.index(m)
    x, y = V[w, a][:, j], V[w, b][:, j]
    dd = x - y
    bs = dd[IDX].mean(1)
    q = [(100 - level) / 2, 100 - (100 - level) / 2]
    out = [dd.mean(), *np.percentile(bs, q)]
    if share:
        out += [100 * v / y.mean() for v in out[:3]]                       # today's mean held fixed
        out += list(np.percentile(100 * bs / y[IDX].mean(1), q))           # today's mean drawn again with the Bobs
    return out

L = []
L.append('TABLE 1. Means over 24 Bobs')
L.append(f"{'world':12s}{'arm':12s}" + ''.join(f'{m:>10s}' for m in MEAS) + '   parts<20 bites, parts with 0 bites, Bobs with no death')
for w in WORLDS:
    for a in ARMS:
        if (w, a) in V:
            m = V[w, a].mean(0); e = EX[w, a]
            L.append(f'{w:12s}{a:12s}' + ''.join(f"{'-' if np.isnan(v) else format(v, '.3f'):>10s}" for v in m) + f"   {e['short']}, {e['empty']}, {e['nodeath']}")
L.append('food = good bites per 1000 steps (in the meal worlds every entry is good); food_all = all entries per 1000 steps')
three = ['hidden_two', 'hidden_four', 'visual_two']
L.append('')
L.append(f'TABLE 2. Differences, {DRAWS} draws over the 24 Bobs, seed {SEED}, percentile intervals')
def line(tag, w, a, b, m, lev):
    r = diff(w, a, b, m, lev)
    L.append(f'{tag} {w:12s}{a+" - "+b:22s}{m:9s}{r[0]:+9.3f}  {lev}% [{r[1]:+.3f}, {r[2]:+.3f}]')
for o in ('today', 'today_more', 'forgets'):
    for m in ('survive', 'back'):
        for w in three: line('A', w, 'bank', o, m, 99)
for w in three: line('B', w, 'bank', 'no_keep', 'back', 99)
for m in ('survive', 'back'):
    for w in three: line('C', w, 'shared', 'today_more', m, 99)
for w in three: line('C', w, 'shared', 'bank', 'survive', 90)
for a in ('bank', 'shared'):
    for w in ('snake', 'buttons'):
        r = diff(w, a, 'today', 'food', 90, True)
        L.append(f'D {w:12s}{a+" - today":22s}food     {r[0]:+9.3f}  90% [{r[1]:+.3f}, {r[2]:+.3f}]  share of today: {r[3]:+.2f}% [{r[4]:+.2f}, {r[5]:+.2f}]  (today redrawn too: [{r[6]:+.2f}, {r[7]:+.2f}])')
line('E', 'snake_hands', 'bank', 'today_more', 'food500', 99)
for w in three: line('F', w, 'bank', 'copies', 'back', 99)
L.append('')
L.append('RAW FILE CHECK')
L.append(f'files read: {len(V) * 24}; oddities: {len(odd)}')
L += odd[:200]
for w in WORLDS:
    i = info[w]
    c = {}
    for p in i['plans'].values(): c[p] = c.get(p, 0) + 1
    L.append(f"{w}: plans {c}; different ends lists {len(i['ends'])}; length of lives that did not starve {sorted(i['maxlife'])[:12]}{' ...' if len(i['maxlife']) > 12 else ''}; longest starved life {i['maxstarved']}")
for w in WORLDS:
    bad = [b for b in BOBS if len(set(part0[w, b].values())) > 1]
    groups = {}
    for b in BOBS:
        g = {}
        for a, k in part0[w, b].items(): g.setdefault(k, []).append(a)
        groups.setdefault(' | '.join(','.join(x) for x in g.values()), []).append(b)
    L.append(f'{w}: part 0 (bites and deaths) the same in every arm for {24 - len(bad)} of 24 Bobs; groups: ' + '; '.join(f'{k} ({len(v)})' for k, v in list(groups.items())[:6]))
txt = '\n'.join(L)
open(f'{OUT}/table.txt', 'w', encoding='utf-8', newline='\n').write(txt + '\n')
with open(f'{OUT}/per_bob.csv', 'w', newline='') as f:
    c = csv.writer(f); c.writerow(['world', 'arm', 'bob'] + MEAS)
    for (w, a), v in V.items():
        for b, r in zip(BOBS, v): c.writerow([w, a, b] + [repr(float(x)) for x in r])
print(txt)
