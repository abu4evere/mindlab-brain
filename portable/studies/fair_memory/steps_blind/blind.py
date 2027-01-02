import json, os, hashlib
import numpy as np
from collections import Counter, defaultdict
ROOT='D:/mindlab/portable/output/steps_between'
L=['none','quarter','half','three','all']; A=['today','wide','bank','told']; B=list(range(71000216,71000240))
odd=[]; S={}; BK={}; BR={}; BT={}; hashes=defaultdict(list)
rulesets=defaultdict(Counter); meta=defaultdict(Counter); short=Counter(); nback=Counter(); nodeath=Counter(); tot=Counter()
partlen=[]; oc=Counter(); eqend=Counter(); hasb=Counter(); ndeaths=defaultdict(list); steps=defaultdict(list)
BKalt={}
for l in L:
    for a in A:
        have=set(os.listdir(f'{ROOT}/{l}/{a}')); exp={f'{b}.json' for b in B}
        if have!=exp: odd.append(('files',l,a,sorted(have^exp)))
        for b in B:
            p=f'{ROOT}/{l}/{a}/{b}.json'
            raw=open(p,'rb').read(); d=json.loads(raw)
            k=(l,a,b)
            if (d['world'],d['arm'],d['bob'])!=(l,a,b): odd.append(('label',k,d['world'],d['arm'],d['bob']))
            bites=d['bites']; which=d['which']; ends=d['ends']; plan=d['plan']; deaths=d['deaths']
            r=[set(x) for x in d['rules']]
            hashes[hashlib.md5(json.dumps([bites,which,deaths,ends]).encode()).hexdigest()].append(k)
            rulesets[l][json.dumps(d['rules'])]+=1
            meta[l][json.dumps([plan,d['size'],d['kinds'],d['each'],d['seen'],sorted(d.keys())])]+=1
            if len(bites)!=len(which): odd.append(('len',k,len(bites),len(which)))
            if len(ends)!=len(plan): odd.append(('ends',k,len(ends),len(plan)))
            if any(y<=x for x,y in zip(ends,ends[1:])): odd.append(('ends order',k))
            if any(y[0]<x[0] for x,y in zip(bites,bites[1:])): odd.append(('bite order',k))
            if any(y[0]==x[0] for x,y in zip(bites,bites[1:])): oc['two bites same step']+=1
            for (s,pt,g),w in zip(bites,which):
                if g!=int(w in r[plan[pt]]): oc['good flag mismatch']+=1
                # part by step
                lo=ends[pt-1] if pt else 0
                if not (lo<=s<=ends[pt]): oc['bite step out of part']+=1
                if s==ends[pt]: eqend['bite at end of own part']+=1
                if pt and s==lo: eqend['bite at end of previous part']+=1
            prev=0
            for i,(s,pt,ln,st) in enumerate(deaths):
                lo=ends[pt-1] if pt else 0
                if not (lo<=s<=ends[pt]): oc['death step out of part']+=1
                if s==ends[pt]: eqend['death at end of own part']+=1
                if pt and s==lo: eqend['death at end of previous part']+=1
                if st not in (0,1): odd.append(('starved flag',k,st))
                if i and s-prev!=ln: oc['life length != gap']+=1
                if not st: oc[f'nonstarved len {ln}']+=1
                prev=s
            dd=[x for x in deaths if x[1]>=1]
            tot[l,a]+=len(dd)
            if not dd: nodeath[l,a]+=1
            S[k]=100*(1-sum(x[3]==1 for x in dd)/len(dd)) if dd else 100.
            vals=[]; valt=[]
            for pt in range(1,len(plan)):
                if plan[pt] in plan[:pt]:
                    f=[x[2] for x in bites if x[1]==pt][:20]
                    nback[l,a]+=1
                    if len(f)<20: short[l,a]+=1; odd.append(('short part',k,pt,len(f)))
                    sc=sum(1 if g else -1 for g in f)
                    vals.append(100*sc/20); valt.append(100*sc/len(f) if f else 0)
            BK[k]=np.mean(vals); BKalt[k]=np.mean(valt)
            BR[k]=d['brains']
            c=[0]*4
            for (s,pt,g),w in zip(bites,which):
                if pt<1: continue
                n=(w in r[0])+(w in r[1])
                c[0 if n==2 else 3 if n==0 else 1 if g else 2]+=1
            st=ends[-1]-ends[0]; steps[l,a].append(st)
            BT[k]=[1000*x/st for x in c]; partlen+=[y-x for x,y in zip(ends,ends[1:])]
print('ODD',len(odd)); [print(o) for o in odd[:60]]
print('checks',dict(oc)); print('boundary',dict(eqend))
print('duplicates',[v for v in hashes.values() if len(v)>1][:40])
for l in L: print(l,len(rulesets[l]),rulesets[l].most_common(3)); print('  ',meta[l].most_common(4))
print('part lengths min/med/max',min(partlen),np.median(partlen),max(partlen))
print('no deaths',dict(nodeath),'short',dict(short))
g=lambda D,l,a:np.array([D[l,a,b] for b in B],float)
print('\nlevel arm survive back brains  back_alt deaths steps')
for l in L:
    for a in A: print(f'{l:8s}{a:6s} {g(S,l,a).mean():8.2f} {g(BK,l,a).mean():8.2f} {g(BR,l,a).mean():7.3f}   {g(BKalt,l,a).mean():8.2f} {tot[l,a]:5d} {np.mean(steps[l,a]):8.0f}  brains {dict(Counter(BR[l,a,b] for b in B))}')
print('\nbites per 1000: both, one-good, one-bad, neither, sum')
for l in L:
    for a in A:
        m=np.mean([BT[l,a,b] for b in B],0); print(f'{l:8s}{a:6s}',' '.join(f'{x:8.2f}' for x in m),f'{m.sum():8.2f}')
D={l:g(S,l,'bank')-g(S,l,'wide') for l in L}
x=np.array([0,.25,.5,.75,1]); xc=x-x.mean()
Y=np.array([D[l] for l in L]); slope=(xc[:,None]*Y).sum(0)/(xc**2).sum()
assert np.allclose(slope,np.polyfit(x,Y,1)[0])
lines=[(f'D({l})',D[l]) for l in L]+[('slope',slope),('D(all)-D(quarter)',D['all']-D['quarter']),('(all-three)-(three-none)/3',(D['all']-D['three'])-(D['three']-D['none'])/3)]
for seed in (1,2):
    print('\nseed',seed)
    rng=np.random.default_rng(seed)
    idx=rng.integers(0,24,(100000,24))
    for n,v in lines:
        m=v[idx].mean(1); lo,hi=np.percentile(m,[.5,99.5])
        print(f'{n:30s} mean {v.mean():8.3f}  99% [{lo:8.3f}, {hi:8.3f}]  above 0: {"yes" if lo>0 else "no"}  below 0: {"yes" if hi<0 else "no"}  bobs +{(v>0).sum()} -{(v<0).sum()} ={(v==0).sum()}')
