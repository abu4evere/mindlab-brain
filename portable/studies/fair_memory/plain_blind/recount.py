"""Blind second count of the plain learner, written from blind_brief_plain.md and the raw files only."""
import json, os, hashlib
from collections import Counter, defaultdict
import numpy as np

ROOT = 'D:/mindlab/portable/output/plain_learner'
HERE = os.path.dirname(os.path.abspath(__file__))
LEVELS = ['none', 'quarter', 'half', 'three', 'all']
X = np.array([0, .25, .5, .75, 1.0])
ARMS = ['single', 'wide', 'wide_store', 'bank', 'told']
BOBS = list(range(71000240, 71000288))
SEED, DRAWS, CHUNK = 20270101, 100000, 5000
KINDS = ['good under both', 'one rule, while good', 'one rule, while not', 'under no rule']
nL, nA, nB = len(LEVELS), len(ARMS), len(BOBS)

survive = np.full((nL, nA, nB), np.nan); back = survive.copy(); brains = survive.copy()
back_sets = survive.copy(); back_n = survive.copy()
bite4 = np.full((nL, nA, nB, 4), np.nan)
sw_all = np.full((nL, nB), np.nan); sw_late = sw_all.copy(); sw_near = sw_all.copy(); sw_near_in = sw_all.copy()
deaths_late = np.zeros((nL, nA), int); starved_late = np.zeros((nL, nA), int)
odd, count, facts = [], Counter(), defaultdict(Counter)
worlds, hashes = defaultdict(set), defaultdict(list)
gaps, few, nobody, lag = [], [], [], Counter()
sw_other = Counter()
first_part = defaultdict(set)

for i, lev in enumerate(LEVELS):
    for j, arm in enumerate(ARMS):
        folder = f'{ROOT}/{lev}/{arm}'
        extra = sorted(set(os.listdir(folder)) - {f'{b}.json' for b in BOBS})
        if extra:
            odd.append(f'{lev}/{arm}: files not in the brief: {extra}')
        for k, bob in enumerate(BOBS):
            name = f'{lev}/{arm}/{bob}'
            path = f'{folder}/{bob}.json'
            if not os.path.exists(path):
                odd.append(f'missing {name}'); continue
            with open(path, encoding='utf-8') as f:
                d = json.load(f)
            count['files'] += 1
            plan, ends, bites, which, deaths, sw = (d[q] for q in ('plan', 'ends', 'bites', 'which', 'deaths', 'switched'))
            r0, r1 = set(d['rules'][0]), set(d['rules'][1])
            rules = [r0, r1]
            # ---- is the file what it says it is
            if (d['world'], d['arm'], d['bob']) != (lev, arm, bob):
                odd.append(f'{name}: names inside the file are different')
            facts['plan'][str(plan)] += 1
            facts['size kinds each seen'][str((d['size'], d['kinds'], d['each'], d['seen']))] += 1
            facts['foods shared by the two rules, ' + lev][len(r0 & r1)] += 1
            facts['foods under no rule, ' + lev][d['kinds'] - len(r0 | r1)] += 1
            worlds[bob].add(json.dumps([plan, ends]))
            hashes[hashlib.md5(json.dumps([bites, which, deaths]).encode()).hexdigest()].append(name)
            first_part[(arm, bob)].add(hashlib.md5(json.dumps([[b for b in bites if b[1] == 0], which[:sum(b[1] == 0 for b in bites)]]).encode()).hexdigest())
            if len(which) != len(bites):
                odd.append(f'{name}: {len(which)} foods for {len(bites)} bites')
            if len(ends) != len(plan):
                odd.append(f'{name}: ends and plan have different lengths')
            lengths = np.diff([0] + ends)
            facts['part lengths']['min %d' % lengths.min()] += 0
            count['shortest part'] = min(count['shortest part'] or 10**9, int(lengths.min()))
            count['longest part'] = max(count['longest part'], int(lengths.max()))
            part_of = lambda s: int(np.searchsorted(ends, s, side='right'))
            last = -1
            for (s, p, g), w in zip(bites, which):
                if s <= last: count['bites not in order of steps'] += 1
                if p != part_of(s): count['bites whose part does not fit ends'] += 1
                if g != int(w in rules[plan[p]]): count['bites whose good mark does not fit the rule'] += 1
                if not 0 <= w < d['kinds']: count['bites of an unknown food'] += 1
                last = s
            prev = -1
            for s, p, L, st in deaths:
                if p != part_of(s): count['deaths whose part does not fit ends'] += 1
                if s - prev != L: count['deaths whose length does not fit the last death'] += 1
                if st not in (0, 1): count['deaths with a strange mark'] += 1
                if not st: facts['length of lives not ended by starving'][L] += 1
                if st and L == 600: count['starved at exactly 600'] += 1
                if st: facts['longest starved life']['max'] = max(facts['longest starved life']['max'], L)
                prev = s
            steps_b = [0] + [b[0] for b in bites] + [ends[-1]]
            g = np.diff(steps_b); gi = int(g.argmax())
            gaps.append((int(g[gi]), steps_b[gi], name))
            # ---- survive
            dl = [x for x in deaths if x[1] >= 1]
            starv = sum(x[3] for x in dl)
            deaths_late[i, j] += len(dl); starved_late[i, j] += starv
            if not dl: nobody.append(name)
            survive[i, j, k] = 100 * (1 - starv / len(dl)) if dl else 100.0
            # ---- back
            sc, sc_sets = [], []
            for p in range(1, len(plan)):
                f20 = [b[2] for b in bites if b[1] == p][:20]
                v = 100 * (sum(f20) - (len(f20) - sum(f20))) / 20
                if plan[p] in plan[:p]:
                    sc.append(v)
                    if len(f20) < 20: few.append((len(f20), f'{name} part {p}'))
                if any(rules[plan[p]] == rules[q] for q in plan[:p]): sc_sets.append(v)
            back[i, j, k] = np.mean(sc); back_n[i, j, k] = len(sc); back_sets[i, j, k] = np.mean(sc_sets)
            # ---- bites for 1,000 steps
            c = [0] * 4
            for (s, p, g), w in zip(bites, which):
                if p < 1: continue
                n = (w in r0) + (w in r1)
                c[0 if n == 2 else 3 if n == 0 else 1 if g else 2] += 1
            bite4[i, j, k] = 1000 * np.array(c) / (ends[-1] - ends[0])
            # ---- networks
            brains[i, j, k] = d['brains']
            facts[f'brains, {arm}'][d['brains']] += 1
            if arm == 'bank':
                ch = ends[:-1]
                sw_all[i, k] = len(sw)
                sw_late[i, k] = sum(s >= ends[0] for s in sw)
                sw_near[i, k] = sum(any(0 <= s - e <= 300 for e in ch) for s in sw)
                sw_near_in[i, k] = sum(any(0 <= s - e < 300 for e in ch) for s in sw)
                for s in sw:
                    before = [s - e for e in ch if s >= e]
                    lag['first part' if not before else '0-100' if before[-1] <= 100 else '101-300' if before[-1] <= 300 else '301-1000' if before[-1] <= 1000 else 'over 1000'] += 1
                if sw != sorted(sw): odd.append(f'{name}: switches not in order')
                if d['brains'] > len(sw) + 1: count['bank files with more brains than switches + 1'] += 1
            elif sw:
                sw_other[arm] += 1

assert not np.isnan(survive).any() and not np.isnan(bite4).any()


def boot(v):
    rng = np.random.default_rng(SEED)
    m = np.concatenate([v[rng.integers(0, len(v), (CHUNK, len(v)))].mean(1) for _ in range(DRAWS // CHUNK)])
    lo, hi = np.percentile(m, [0.5, 99.5])
    return v.mean(), lo, hi


def slope(a):  # a: level x bob -> one least-squares slope for each bob
    xc = X - X.mean()
    return (xc[:, None] * (a - a.mean(0))).sum(0) / (xc ** 2).sum()


out = []
P = out.append
S, W, WS, B, T = range(5)
P('# Blind second count of the plain learner'); P('')
P(f'Every number below was printed by `recount.py` from the raw files. Files read: {count["files"]} of {nL*nA*nB}. Bootstrap: percentile, over the {nB} bobs, {DRAWS:,} draws, numpy default_rng, seed {SEED} (started again for every line, so all lines use the same draws); 99 percent interval = the 0.5 and 99.5 percentiles.'); P('')
P('## Survive, back, brains (mean over 48 bobs)'); P('')
P('| level | arm | survive | back | brains |'); P('|---|---|---|---|---|')
for i, lev in enumerate(LEVELS):
    for j, arm in enumerate(ARMS):
        P(f'| {lev} | {arm} | {survive[i,j].mean():.2f} | {back[i,j].mean():.2f} | {brains[i,j].mean():.2f} |')
P(''); P('The same with 99 percent intervals:'); P('')
P('| level | arm | survive | back |'); P('|---|---|---|---|')
for i, lev in enumerate(LEVELS):
    for j, arm in enumerate(ARMS):
        P('| %s | %s | %.2f [%.2f, %.2f] | %.2f [%.2f, %.2f] |' % ((lev, arm) + boot(survive[i, j]) + boot(back[i, j])))
P(''); P('## Bites for 1,000 steps (parts 1 and later)'); P('')
P('| level | arm | ' + ' | '.join(KINDS) + ' | all |'); P('|---' * 7 + '|')
for i, lev in enumerate(LEVELS):
    for j, arm in enumerate(ARMS):
        m = bite4[i, j].mean(0)
        P(f'| {lev} | {arm} | ' + ' | '.join(f'{x:.2f}' for x in m) + f' | {m.sum():.2f} |')
P(''); P('## The lines'); P('')
P('| line | mean | 99 percent interval | above 0? |'); P('|---|---|---|---|')


def line(name, v, mark=True):
    m, lo, hi = boot(v)
    ans = ('yes' if lo > 0 else 'no') + (' (whole interval below 0)' if hi < 0 else '')
    P(f'| {name} | {m:.2f} | [{lo:.2f}, {hi:.2f}] | {ans} |')


D = survive[:, B] - survive[:, W]
for i, lev in enumerate(LEVELS):
    line(f'D({lev}) = survive, bank minus wide', D[i])
line('slope of D over the levels', slope(D))
line('D(all) minus D(quarter)', D[4] - D[1])
line('slope of (told minus wide), survive', slope(survive[:, T] - survive[:, W]))
line('slope of (bank minus wide_store), survive', slope(survive[:, B] - survive[:, WS]))
P(''); P('Not asked, for reading the slopes: the same differences at each level.'); P('')
P('| line | mean | 99 percent interval | above 0? |'); P('|---|---|---|---|')
for i, lev in enumerate(LEVELS): line(f'told minus wide, {lev}', survive[i, T] - survive[i, W])
for i, lev in enumerate(LEVELS): line(f'bank minus wide_store, {lev}', survive[i, B] - survive[i, WS])
P(''); P('## Switches of the bank'); P('')
P('| level | switches a life, all parts | of them in parts 1 and later | within 300 steps after a change | share of all | total switches | total within 300 |'); P('|---' * 7 + '|')
for i, lev in enumerate(LEVELS):
    a, n = sw_all[i].sum(), sw_near[i].sum()
    P(f'| {lev} | {sw_all[i].mean():.2f} | {sw_late[i].mean():.2f} | {sw_near[i].mean():.2f} | {100*n/a if a else 0:.1f}% | {a:.0f} | {n:.0f} |')
P(''); P(f'Counting 300 itself in or out changes {int((sw_near - sw_near_in).sum())} switches. Steps from the last change to a switch, all levels: {dict(lag)}.')
P(''); P('## Checks'); P('')
P(f'- Missing or wrongly named files, wrong lengths: {odd if odd else "none"}.')
for q in ['bites not in order of steps', 'bites whose part does not fit ends', 'bites whose good mark does not fit the rule', 'bites of an unknown food', 'deaths whose part does not fit ends', 'deaths whose length does not fit the last death', 'deaths with a strange mark', 'bank files with more brains than switches + 1']:
    P(f'- {q}: {count[q]}')
P(f'- Same plan and ends for one bob in all 25 files: {all(len(v) == 1 for v in worlds.values())}; different worlds among the 48 bobs: {len(set(next(iter(v)) for v in worlds.values()))}.')
P(f'- Shortest part {count["shortest part"]} steps, longest {count["longest part"]}.')
for q, v in facts.items():
    if q != 'part lengths': P(f'- {q}: {dict(v)}')
same = [v for v in hashes.values() if len(v) > 1]
pat = Counter(' = '.join(sorted({x.rsplit('/', 1)[0] for x in v})) for v in same)
P(f'- Groups of files with the very same bites and deaths: {len(same)}. By folders: {dict(pat)}.')
P(f'- First part (bites) the same at all 5 levels, number of bobs of 48: {({a: sum(len(first_part[(a, b)]) == 1 for b in BOBS) for a in ARMS})}.')
P(f'- Switches written in arms other than bank: {dict(sw_other) if sw_other else "none"}.')
P(f'- Files where nobody died in parts 1 and later: {len(nobody)}.')
P(f'- Returning parts with fewer than 20 bites: {len(few)}; by folder {dict(Counter(x[1].rsplit("/", 1)[0] for x in few))}; the fewest: {sorted(few)[:5]}.')
gaps.sort(reverse=True)
P(f'- Longest stretch without a bite (steps, from step, file): {gaps[:8]}. Files with a stretch over 500 steps: {sum(x[0] > 500 for x in gaps)}, by arm {dict(Counter(x[2].split("/")[1] for x in gaps if x[0] > 500))}; over 1,000: {sum(x[0] > 1000 for x in gaps)}.')
P('- Starved deaths / all deaths in parts 1 and later, summed over bobs: ' + '; '.join(f'{lev} ' + ', '.join(f'{arm} {starved_late[i,j]}/{deaths_late[i,j]}' for j, arm in enumerate(ARMS)) for i, lev in enumerate(LEVELS)) + '.')
P(f'- Parts that enter "back" in one file: {dict(Counter(back_n.ravel().tolist()))}.')
P('- If at level none part 1 is also taken as a rule that was there before (the two rules have the same foods), back at none is: ' + ', '.join(f'{arm} {back_sets[0,j].mean():.2f}' for j, arm in enumerate(ARMS)) + f'. Other levels change by at most {np.abs(back_sets[1:] - back[1:]).max():.2f}.')
P(f'- Lives marked as starved at exactly 600 steps, the full length: {count["starved at exactly 600"]} (counted as starved).')
pf = np.polyfit(X, D, 1)[0]
b2 = np.random.default_rng(SEED + 1).integers(0, nB, (DRAWS // 2, nB))
P(f'- Slope of D worked out a second way (numpy polyfit): largest difference for one bob {np.abs(pf - slope(D)).max():.1e}. Its interval with another seed ({SEED + 1}, {DRAWS // 2:,} draws): [{np.percentile(pf[b2].mean(1), .5):.2f}, {np.percentile(pf[b2].mean(1), 99.5):.2f}].')
P(''); P('## How unclear points in the brief were read'); P('')
P('- A death belongs to the part written in the file, which is the part where the life ended, even if the life began in the part before. The life still going at the end of the file is not a death and is not counted.')
P('- "The rule was there in an earlier part" is read by the number of the rule in `plan`, so parts 2 to 5 count, at every level. At none the two rules are the same foods; the other reading is given under Checks.')
P('- Back is always divided by 20. No returning part had fewer than 20 bites, so this changed nothing.')
P('- Bites for 1,000 steps: divided by the steps of parts 1 and later (last of `ends` minus first of `ends`), for each bob, then the mean over bobs.')
P('- The slope is survive points for a full step of the level from 0 to 1.')
P('- Switches a life are given for the whole file and for parts 1 and later. "Within 300 steps after a change" means 0 to 300 steps after one of `ends` without the last, both counted.')
P('- "Above 0: yes" means the lower end of the 99 percent interval is above 0. No correction for the number of lines.')
txt = '\n'.join(out) + '\n'
with open(f'{HERE}/recompute_plain.md', 'w', encoding='utf-8', newline='\n') as f:
    f.write(txt)
print(txt)
