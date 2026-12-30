import json,os,hashlib,math,collections
import numpy as np
from scipy import stats
R='D:/mindlab/portable/output/life_lines2'
AF=['own','copy','hunger','slow','mixed','newborn','random']
CF=['own','copy','hunger','false','slow','mixed','late']
AN=list(range(30000000,30000120)); CN=list(range(1200,1224))
B=100000
def load(part,forms,nums,ignore):
    out={}
    for f in forms:
        d=f'{R}/{part}/{f}'; names=sorted(os.listdir(d))
        want={f'{n}.json' for n in nums}
        extra=[x for x in names if x not in want and x not in ignore]
        miss=sorted(want-set(names)); bad=[]
        for n in nums:
            try: out[f,n]=json.load(open(f'{d}/{n}.json'))
            except Exception as e: bad.append((n,repr(e)))
        print(f'{part}/{f}: wanted {len(want)} missing {miss} broken {bad} extra {extra}')
    return out
A=load('A',AF,AN,{'990000.json','990001.json','990002.json'})
C=load('C',CF,CN,{'77.json'})
print('A other folders',[x for x in os.listdir(R+'/A') if x not in AF],'C other',[x for x in os.listdir(R+'/C') if x not in CF])
# ---- shape checks
for f in AF:
    pr=collections.Counter()
    for n in AN:
        r=A[f,n]
        for k in('exam','exam again'):
            if len(r[k])!=20 or any(len(x)!=2 for x in r[k]): pr[k+' shape']+=1
            for s,a in r[k]:
                if not(math.isfinite(s) and math.isfinite(a)) or a<0 or a!=int(a) or s<=0: pr[k+' odd value']+=1
                pr[k+' maxsteps']=max(pr[k+' maxsteps'],s)
        b=r['buttons']
        if len(b)!=6: pr['buttons shape']+=1
        if any(not math.isfinite(x) or x<0 or x>100 for x in b): pr['buttons odd']+=1
        if len(r['school'])!=40: pr['school!=40']+=1
        pr['keys '+','.join(k for k in r)]+=1
        if r['exam']==r['exam again']: pr['exam==again']+=1
        if len({tuple(x) for x in r['exam']})==1: pr['exam 20 same lives']+=1
        if len({tuple(x) for x in r['exam again']})==1: pr['again 20 same lives']+=1
        pr['exam lives of exactly 140 steps 0 apples']+=sum(1 for s,a in r['exam'] if s==140 and a==0)
        pr['again lives of exactly 140 steps 0 apples']+=sum(1 for s,a in r['exam again'] if s==140 and a==0)
    print('A',f,dict(pr))
for f in CF:
    pr=collections.Counter(); mach=collections.Counter()
    for n in CN:
        r=C[f,n]; L=r['lives']; first=[x for x in L if x['generation']==0]; p1=[x for x in L if x['parent']==-1]
        if len(first)!=12: pr['first!=12']+=1
        if [x['name'] for x in first]!=[x['name'] for x in p1]: pr['gen0 != parent-1']+=1
        if len({x['name'] for x in L})!=len(L): pr['name repeated']+=1
        cnt=collections.Counter(x['parent'] for x in L)
        by={x['name']:x for x in L}
        for x in L:
            if cnt[x['name']]!=x['children']: pr['children field != counted']+=1
            if x['parent']!=-1 and (x['parent'] not in by or by[x['parent']]['generation']+1!=x['generation']): pr['bad parent/gen']+=1
            if x['generation']==0 and x['born']!=0: pr['first one not born at 0']+=1
            if x['born']+x['lived']>r['end']: pr['lived past the end']+=1
        if r['end']!=r['steps']: pr['ended before steps']+=1
        pr['alive0']+= r['alive']==0
        if sum(1 for x in L if x['why']=='')!=r['alive']: pr['alive != no-why']+=1
        pr['full>0']+= r['full']>0
        pr['asked True']+=sum(bool(x['asked']) for x in L); pr['lives']+=len(L)
        pr['asked True among first']+=sum(bool(x['asked']) for x in first)
        pr['steps=%s'%r['steps']]+=1
        pr['keys '+','.join(r)]+=1
        mach[r.get('machine')]+=1
    print('C',f,dict(pr),dict(mach))
# ---- identical content
def canon(r,drop=('seconds','machine')): return hashlib.md5(json.dumps({k:v for k,v in r.items() if k not in drop},sort_keys=True).encode()).hexdigest()
for nm,S,parts in(('A',A,['school','exam','exam again','buttons']),('C',C,['lives'])):
    g=collections.defaultdict(list)
    for k,r in S.items(): g[canon(r)].append(k)
    d=[v for v in g.values() if len(v)>1]; print(nm,'whole-file identical groups (without seconds, machine):',len(d),d[:6])
    for p in parts:
        g=collections.defaultdict(list)
        for k,r in S.items(): g[json.dumps(r[p])].append(k)
        d=[v for v in g.values() if len(v)>1]
        c=collections.Counter()
        for v in d: c[(tuple(sorted({x[0] for x in v})),'same number' if len({x[1] for x in v})==1 else 'different numbers')]+=1
        print('  ',nm,p,'identical groups',len(d),dict(c))
# ---- numbers
M={}
M['exam']={f:np.array([np.mean([a for s,a in A[f,n]['exam']]) for n in AN]) for f in AF}
M['exam again']={f:np.array([np.mean([a for s,a in A[f,n]['exam again']]) for n in AN]) for f in AF}
M['buttons']={f:np.array([np.mean(A[f,n]['buttons']) for n in AN]) for f in AF}
M['children']={f:np.array([100*sum(x['children'] for x in C[f,n]['lives'] if x['generation']==0)/12 for n in CN]) for f in CF}
base=[('copy','own'),('hunger','own'),('copy','mixed'),('copy','slow')]
P={'exam':base,'exam again':base,'buttons':base+[('copy','random'),('hunger','random')],'children':base+[('copy','late'),('hunger','false')]}
rng=np.random.default_rng(20261230)
for m in M:
    print('\n==',m)
    for f,v in M[m].items(): print(f'  {f:8s} n={len(v)} mean {v.mean():.4f} sd {v.std(ddof=1):.4f} min {v.min():.2f} max {v.max():.2f}')
    n=len(next(iter(M[m].values())))
    for a,b in P[m]:
        d=M[m][a]-M[m][b]
        bs=np.concatenate([d[rng.integers(0,n,(5000,n))].mean(1) for _ in range(B//5000)])
        lo,hi=np.quantile(bs,[.0025,.9975]); h=stats.t.ppf(.9975,n-1)*d.std(ddof=1)/math.sqrt(n); t0,t1=d.mean()-h,d.mean()+h
        w=lambda l,u:'above' if l>0 else 'below' if u<0 else 'crosses'
        print(f'  {a}-{b}: {d.mean():+.4f} boot [{lo:+.4f},{hi:+.4f}] {w(lo,hi)}  t [{t0:+.4f},{t1:+.4f}] {w(t0,t1)}  units +{(d>0).sum()} 0:{(d==0).sum()} -{(d<0).sum()}')
