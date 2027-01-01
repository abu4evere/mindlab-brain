import json, numpy as np, collections
R='D:/mindlab/portable/output/unseen_worlds/'
ARMS=['today','today_more','big','forgets','bank','mended']
issues=collections.defaultdict(list); info=collections.Counter()
data={}; keys=collections.Counter()
for a in ARMS:
    for w in range(48):
        d=json.load(open(R+a+'/%d.json'%w)); data[a,w]=d
        keys[tuple(sorted(d))]+=1
res={}
for a in ARMS:
    res[a]={k:[] for k in ('survive','starved','back','brains','deaths_n','brains_raw')}
    for w in range(48):
        d=data[a,w]; t='%s/%d'%(a,w)
        plan,ends,b,dt=d['plan'],d['ends'],d['bites'],d['deaths']
        n=len(plan)
        if d['world']!=w: issues['world field mismatch'].append(t)
        if d['arm']!=a: issues['arm field mismatch'].append((t,d['arm']))
        if len(ends)!=n: issues['len(ends)!=len(plan)'].append((t,len(ends),n))
        if any(y<=x for x,y in zip([0]+ends,ends)): issues['ends not increasing'].append(t)
        if any(p<0 or p>=len(d['rules']) for p in plan): issues['plan index out of range'].append(t)
        rules=[tuple(sorted(d['rules'][p])) for p in plan]
        if len(set(map(lambda r:tuple(sorted(r)),d['rules'])))<len(d['rules']): issues['identical rules in list'].append(t)
        for name,L,sz in (('bites',b,3),('deaths',dt,4)):
            if any(len(x)!=sz for x in L): issues[name+' wrong row length'].append(t)
            st=[x[0] for x in L]
            if st!=sorted(st): issues[name+' steps not ordered'].append(t)
            bad=0
            for x in L:
                s,p=x[0],x[1]
                if not 0<=p<len(ends): bad+=1; continue
                lo=ends[p-1] if p else 0
                if not lo<=s<=ends[p]: bad+=1
            if bad: issues[name+' step outside its part'].append((t,bad))
        if any(x[2] not in (0,1) for x in b): issues['good not 0/1'].append(t)
        if any(x[3] not in (0,1) for x in dt): issues['starved not 0/1'].append(t)
        if any(x[2]<=0 for x in dt): issues['death life length <=0'].append((t,sum(x[2]<=0 for x in dt)))
        if any(x[2]>x[0]+1 for x in dt): issues['death life length > step+1'].append(t)
        # lives between consecutive deaths
        prev=0; m=0
        for x in dt:
            if abs((x[0]-prev)-x[2])>1: m+=1
            prev=x[0]
        info['deaths where length differs from gap to previous death by >1']+=m
        info['deaths total']+=len(dt)
        late=[x for x in dt if x[1]>=1]
        s=sum(x[3] for x in late)
        res[a]['deaths_n'].append(len(late))
        res[a]['starved'].append(s)
        if not late: info[a+' worlds with no late deaths']+=1
        res[a]['survive'].append(100*(1-s/len(late)) if late else 100.0)
        vals=[]
        for i in range(n):
            if rules[i] in rules[:i]:
                pb=[x[2] for x in b if x[1]==i][:20]
                if len(pb)<20: info[a+' repeat parts with <20 bites']+=1
                if not pb: info[a+' repeat parts with 0 bites']+=1
                g=sum(pb); vals.append(100*(g-(len(pb)-g))/20)
        info[a+' repeat parts']+=len(vals)
        if not vals: issues['no repeated part (back undefined)'].append(t)
        res[a]['back'].append(np.mean(vals) if vals else np.nan)
        br=d['brains']; res[a]['brains_raw'].append(br)
        res[a]['brains'].append(len(br) if isinstance(br,(list,dict)) else br)
# pairing checks across arms
for w in range(48):
    for k in ('plan','ends','rules','size','kinds','each','seen','bob'):
        v={json.dumps(data[a,w].get(k)) for a in ARMS}
        if len(v)>1: issues['differs across arms: '+k].append(w)
def f(x): return '%.3g'%x
out=[]
rng=np.random.default_rng(12345)
N=200000
idx=rng.integers(0,48,(N,48))
def cmp(n,x,y,lvl):
    for m in ('survive','back'):
        d=np.array(res[x][m])-np.array(res[y][m])
        bs=d[idx].mean(1)
        lo,hi=np.percentile(bs,[(100-lvl)/2,100-(100-lvl)/2])
        z=np.abs(d)<1e-9
        out.append('%s %s - %s %s: mean %s, %d%% [%s, %s], above %d, below %d, zero %d'%(n,x,y,m,f(d.mean()),lvl,f(lo),f(hi),((d>0)&~z).sum(),((d<0)&~z).sum(),z.sum()))
for i,y in enumerate(['today','today_more','big','forgets']): cmp('%d)'%(i+1),'bank',y,99)
cmp('5)','mended','bank',90)
for i,y in enumerate(['today','today_more','big','forgets']): cmp('6%s)'%'abcd'[i],'mended',y,99)
out.append('')
out.append('arm: survive, starved, back, brains (means over 48 worlds)')
for a in ARMS:
    out.append('%s: %s'%(a,', '.join(f(np.mean(res[a][m])) for m in ('survive','starved','back','brains'))))
out.append('')
out.append('key sets: %s'%dict(keys))
out.append('brains sample: '+str({a:res[a]['brains_raw'][:6] for a in ARMS})[:1500])
out.append('info: '+json.dumps(info,indent=1))
out.append('late deaths mean per arm: '+str({a:f(np.mean(res[a]['deaths_n'])) for a in ARMS}))
out.append('issues:')
for k,v in issues.items(): out.append('  %s: %d, e.g. %s'%(k,len(v),v[:5]))
s='\n'.join(out); print(s)
open('D:/mindlab/portable/output/unseen_worlds_blind/table.txt','w').write(s+'\n')
