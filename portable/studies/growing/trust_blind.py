import json,os,collections
import numpy as np
R='D:/mindlab/portable/output/trust'
rng=np.random.default_rng(12345)
W0,W1,K=144000,160000,4000
odd=collections.defaultdict(list)
def load(a,l):
    p=f'{R}/{a}/{l}.json'
    if not os.path.exists(p): odd['missing'].append(p); return None
    return json.load(open(p))
def check(d,tag,part1):
    L=d['lives']; by={}
    for x in L:
        if x['name'] in by: odd['dup name'].append(tag)
        by[x['name']]=x
    kids=collections.Counter(x['parent'] for x in L if x['parent']!=-1)
    for x in L:
        p=x['parent']
        if p!=-1:
            if p not in by: odd['parent missing'].append(tag); continue
            q=by[p]
            if x['born']<q['born']: odd['child before parent'].append(tag)
            if x['born']>q['born']+q['lived']: odd['born after parent death'].append(tag)
            if x['generation']!=q['generation']+1: odd['generation'].append(tag)
        else:
            if x['born']!=0 or x['generation']!=0: odd['first one not born 0'].append(tag)
            if part1 and (x['trust']!=0 or x['nothing']!=0): odd['first nonzero'].append(tag)
        if x['children']!=kids[x['name']]: odd['children count mismatch'].append(tag)
        if x['lived']<0 or x['born']<0 or x['born']+x['lived']>d['steps'] or x['meals']<0: odd['impossible'].append(tag)
    n=sum(x['born']+x['lived']==d['end'] and x.get('why')=='' for x in L)
    if n!=d['alive']: odd['alive count mismatch'].append(tag)
    if d['alive']>0 and d['end']!=d['steps']: odd['alive but end<steps'].append(tag)
    if d.get('full'): odd['full nonzero'].append(tag)
    return by
print('PART1')
for arm in ['trust','sham']:
    live=[];dead=[];mt=[];mn=[];null=np.zeros(K)
    for l in range(1100,1116):
        d=load(arm,l)
        if d is None: continue
        if d['steps']!=160000: odd['steps'].append((arm,l))
        by=check(d,(arm,l),True)
        if d['alive']==0: dead.append((l,d['end']));continue
        live.append(l); L=d['lives']
        w=np.array([max(0,min(x['born']+x['lived'],W1)-max(x['born'],W0)) for x in L],float); w/=w.sum()
        mt.append(w@[x['trust'] for x in L]); mn.append(w@[x['nothing'] for x in L])
        need=set()
        for x,wi in zip(L,w):
            nm=x['name'] if wi>0 else -1
            while nm!=-1 and nm not in need: need.add(nm); nm=by[nm]['parent']
        val={}; acc=np.zeros(K); wd={x['name']:wi for x,wi in zip(L,w)}
        for nm in sorted(need,key=lambda n:(by[n]['generation'],n)):
            p=by[nm]['parent']
            v=np.zeros(K,np.float32) if p==-1 else val[p]+(0.1*rng.standard_normal(K,dtype=np.float32))
            val[nm]=v
            if wd[nm]>0: acc+=wd[nm]*v
        null+=acc
    null/=len(live); mt=np.array(mt);mn=np.array(mn)
    print(arm,'live',len(live),'dead(land,end)',dead)
    print(' trust mean %.4f above0 %d; nothing mean %.4f above0 %d'%(mt.mean(),(mt>0).sum(),mn.mean(),(mn>0).sum()))
    print(' null 0.5/99.5 pct %.4f %.4f; sd %.4f; share>=obs %.4f'%(*np.percentile(null,[.5,99.5]),null.std(),(null>=mt.mean()).mean()))
    print(' per land trust',dict(zip(live,mt.round(3).tolist())))
print('PART2')
res={}
for a in ['ordinary_among_ordinary','ordinary_among_late','late_among_ordinary','late_among_late']:
    M=[]
    ndead=0; cens=0; gen=collections.Counter()
    for l in range(1150,1198):
        d=load(a,l)
        if d['steps']!=8000: odd['steps'].append((a,l))
        check(d,(a,l),False); ndead+=d['alive']==0
        s=[x for x in d['lives'] if x['asked']]
        if len(s)!=12: odd['asked!=12'].append((a,l,len(s)))
        cens+=sum(x.get('why')=='' for x in s); gen.update((x['generation'],x['born']) if x['born']==0 else (x['generation'],'later') for x in s)
        M.append([100*np.mean([x['children'] for x in s]),np.mean([x['lived'] for x in s]),np.mean([x['meals'] for x in s])])
    res[a]=np.array(M)
    print(a,'children/100 %.2f lived %.1f meals %.3f'%tuple(res[a].mean(0)),'lands died',ndead,'asked alive at end',cens,'asked gen/born',dict(gen))
idx=rng.integers(0,48,(10000,48))
for x,y in [('ordinary_among_late','ordinary_among_ordinary'),('late_among_late','ordinary_among_late'),('late_among_late','ordinary_among_ordinary')]:
    D=res[x]-res[y]; B=D[idx].mean(1); lo,hi=np.percentile(B,[.5,99.5],axis=0)
    print(x,'-',y,' | '.join('%.3f [%.3f, %.3f]'%(m,a,b) for m,a,b in zip(D.mean(0),lo,hi)))
print('ODD',{k:(len(v),v[:5]) for k,v in odd.items()})
