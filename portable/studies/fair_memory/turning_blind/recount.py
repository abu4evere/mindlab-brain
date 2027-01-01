import json, os, collections
import numpy as np
R='../turning_rules'; L=['none','half','all']; A=['today','big','bank','mended','told']; B=range(71000096,71000120)
V={}; issues=collections.Counter(); ex={}; info=collections.defaultdict(set)
def bad(k,where):
    issues[k]+=1; ex.setdefault(k,where)
for l in L:
  for a in A:
    for b in B:
        f=f'{R}/{l}/{a}/{b}.json'; w=f'{l}/{a}/{b}'
        if not os.path.exists(f): bad('missing file',w); continue
        d=json.load(open(f))
        plan,ends,bites,deaths=d['plan'],d['ends'],d['bites'],d['deaths']
        if d.get('bob')!=b or d.get('arm')!=a or d.get('world')!=d.get('world'): bad('bob/arm field differs from path',w)
        info['world/'+l].add(str(d.get('world'))); info['nparts/'+l].add(len(plan)); info['brains/'+l+'/'+a].add(d['brains'])
        info['keys'].add(tuple(d.keys()))
        if len(plan)!=len(ends): bad('plan/ends length differ',w)
        if ends!=sorted(set(ends)): bad('ends not increasing',w)
        def partof(s):  return sum(s>=e for e in ends)
        def check(step,p,name):
            if not 0<=p<len(plan): bad(name+' part out of range',w); return
            lo=ends[p-1] if p else 0
            if not lo<=step<=ends[p]: bad(name+' step outside its part',w)
        for s,p,g in bites:
            check(s,p,'bite')
            if g not in(0,1): bad('bite good not 0/1',w)
        if [x[0] for x in bites]!=sorted(x[0] for x in bites): bad('bites not in step order',w)
        prev=0
        for s,p,n,st in deaths:
            check(s,p,'death')
            if st not in(0,1): bad('starved not 0/1',w)
            if n<=0: bad('life length <=0',w)
            if s-prev!=n: bad('life length differs from gap since previous death (first: step+1)' if prev==0 and n==s+1 else 'life length differs from gap since previous death',w)
            prev=s
        info['maxlife'].add(max([x[2] for x in deaths],default=0))
        D=[x for x in deaths if x[1]>=1]
        surv=100*(1-sum(x[3] for x in D)/len(D)) if D else 100.0
        if not D: bad('no deaths in parts>=1 (survive=100)',w)
        vals=[]
        for i in range(1,len(plan)):
            if plan[i] in plan[:i]:
                first=[x[2] for x in bites if x[1]==i][:20]
                if len(first)<20: bad('returning part with under 20 bites',w)
                vals.append(100*(sum(first)-(len(first)-sum(first)))/20)
        if not vals: bad('no returning part (back undefined) level '+l,w)
        V[l,a,b]=dict(survive=surv,back=np.mean(vals) if vals else np.nan,brains=d['brains'],plan=plan,ends=ends,nback=len(vals))
        info['plans/'+l].add(str(plan))
for l in L:
    for b in B:
        if len({str((V[l,a,b]['plan'],V[l,a,b]['ends'])) for a in A if (l,a,b) in V})>1: bad('plan/ends differ across arms',f'{l}/{b}')
rng=np.random.default_rng(20270101)
idx=rng.integers(0,24,(200000,24))
def vec(l,a,m): return np.array([V[l,a,b][m] for b in B],float)
def ci(x,lev):
    if np.isnan(x).any(): return 'undefined (back missing)'
    bs=x[idx].mean(1); q=(100-lev)/2
    lo,hi=np.percentile(bs,[q,100-q])
    return f'{x.mean():.3g}  [{lo:.3g}, {hi:.3g}]  {lev}%'
out=[]
def P(s): out.append(s)
def S(l,a,c): return vec(l,a,'survive')-vec(l,c,'survive')
P('1) (bank-big all) - (bank-big half), survive: '+ci(S('all','bank','big')-S('half','bank','big'),99))
P('2) all survive bank-today: '+ci(S('all','bank','today'),99))
P('2) all survive bank-big: '+ci(S('all','bank','big'),99))
P('3) none survive bank-today: '+ci(S('none','bank','today'),90))
P('5) (mended-today all) - (mended-today half), survive: '+ci(S('all','mended','today')-S('half','mended','today'),99))
P('5 other readings) (mended-big all)-(half): '+ci(S('all','mended','big')-S('half','mended','big'),99))
P('5 other readings) (bank-today all)-(half): '+ci(S('all','bank','today')-S('half','bank','today'),99))
P('\n4)')
pairs=[('bank','today'),('bank','big'),('mended','today'),('mended','big'),('mended','bank'),('big','today'),('told','today'),('told','big'),('bank','told')]
for l in L:
    for m in ['survive','back']:
        for a,c in pairs:
            P(f'{l} {m} {a}-{c}: '+ci(vec(l,a,m)-vec(l,c,m),99))
P('\nmeans (survive, back, brains)')
for l in L:
    for a in A:
        P(f"{l} {a}: "+'  '.join(f'{vec(l,a,m).mean():.4g}' for m in ['survive','back','brains']))
P('\nissues')
for k,v in issues.items(): P(f'{k}: {v} (e.g. {ex[k]})')
P('\ninfo')
for k in sorted(info): P(f'{k}: {sorted(info[k])[:8]}{" ..." if len(info[k])>8 else ""}')
P('returning parts per Bob: '+str({l:sorted({V[l,"today",b]["nback"] for b in B}) for l in L}))
open('table.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
