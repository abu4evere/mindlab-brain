import json,hashlib,numpy as np,os,collections
R='D:/mindlab/portable/output/quiet_wires/'
S=range(5056,5152); N=96
P={k:R+v for k,v in dict(worm='soft_big_long/worm',stay='soft_big_long/stay',rand='random/worm',liar='soft_big_long/own_liar',stranger='soft_big_long/own_stranger',nose='soft_big_long/own_only_nose',ghost='soft_big_long/own_ghost').items()}
raw={k:[open(f'{p}_{s}.json','rb').read() for s in S] for k,p in P.items()}
d={k:[json.loads(x) for x in v] for k,v in raw.items()}
print('--- INTEGRITY')
for k,v in d.items():
    print(k,len(v),'keysets',collections.Counter(tuple(x) for x in v))
    def strip(x): return json.dumps({a:b for a,b in x.items() if a!='seconds'},sort_keys=True)
    c=collections.defaultdict(list)
    for s,x in zip(S,v): c[strip(x)].append(s)
    print('   same content:',[w for w in c.values() if len(w)>1][:12], 'n groups',sum(len(w)>1 for w in c.values()))
    m=[os.path.getmtime(f'{P[k]}_{s}.json') for s in S]
    import datetime as T
    print('   written',T.datetime.fromtimestamp(min(m)),T.datetime.fromtimestamp(max(m)))
rooms={}
def get(k,e):
    out=[]
    for x in d[k]: out.append((x['exams'] if k in('worm','stay') else x)[e])
    return out
for name,k,e in [('before','worm','before'),('after','worm','after'),('other','worm','other place'),('tbefore','stay','before'),('tafter','stay','after'),('newborn','liar','newborn'),('liar','liar','liar'),('stranger','stranger','stranger'),('nose','nose','only nose')]:
    g=get(k,e); ln=collections.Counter(len(r) for r in g)
    a=np.array(g); rooms[name]=a
    fb=collections.Counter(a[...,0].ravel().tolist()); st=a[...,1]
    print(name,a.shape,dict(ln),'first',dict(fb),'steps',st.min(),st.max(),'nobite steps',set(st[a[...,0]==-1].tolist()),'bite at 140',int(((a[...,0]>=0)&(st>=140)).sum()),'dup room lists',N-len({r.tobytes() for r in a}))
print('stay exams keys',collections.Counter(tuple(x['exams']) for x in d['stay']))
print('twin before == his before',int((rooms['before']==rooms['tbefore']).all((1,2)).sum()),'home same',sum(a['home']==b['home'] for a,b in zip(d['worm'],d['stay'])))
if 'other place' in d['stay'][0]['exams']:
    o=np.array(get('stay','other place'));print('twin other',o.shape)
rng=np.random.default_rng(271227); I=rng.integers(0,N,(10000,N))
sc=lambda n:100*((rooms[n][...,0]==1).mean(1)-(rooms[n][...,0]==0).mean(1))
def ci(x): x=np.asarray(x,float); b=x[I].mean(1); return f'{x.mean():.2f} [{np.percentile(b,2.5):.2f}, {np.percentile(b,97.5):.2f}] sd {x.std(ddof=1):.1f} min {x.min():.1f} n>0 {(x>0).sum()} n<0 {(x<0).sum()}'
H=lambda k:np.array([x['home'] for x in d[k]],float); U=lambda k:np.array([x['hunger'] for x in d[k]],float)
w,r=H('worm'),H('rand'); g=np.array([x['good bites'] for x in d['ghost']],float)
print('--- RULE 1'); print('him good',ci(w[:,0]));print('random good',ci(r[:,0]));print('ghost good',ci(g))
print('him-random',ci(w[:,0]-r[:,0]));print('him-ghost',ci(w[:,0]-g));print('bad: him',ci(w[:,1]),'random',ci(r[:,1]),'diff',ci(w[:,1]-r[:,1]))
B,A,O,TA,ST=map(sc,['before','after','other','tafter','stranger'])
print('--- RULE 2',ci(B)); print('--- RULE 3 after',ci(A),'\n twin after',ci(TA),'\n stranger',ci(ST),'\n after-stranger',ci(A-ST),'\n twin-after',ci(TA-A),'\n before-after',ci(B-A))
q=A[I].mean(1)/TA[I].mean(1); print(' kept',A.mean()/TA.mean(),np.percentile(q,[2.5,97.5]),'share of draws <.75',(q<.75).mean())
print(' kept vs before',A.mean()/B.mean()); m=TA>0; print(' mean of ratios (twin>0)',(A[m]/TA[m]).mean(),'median',np.median(A[m]/TA[m]),'n twin<=0',(~m).sum())
print('--- RULE 4',ci(O),'before-other',ci(B-O))
rb,ra=(rooms['before'][...,0]==1).sum(1),(rooms['after'][...,0]==1).sum(1); ro=(rooms['other'][...,0]==1).sum(1)
pb,pa,pg=rb>=30,ra>=30,w[:,0]>r[:,0]
al=pb&pa&pg
print('--- RULE 5 alone',al.sum(),'before',pb.sum(),'after',pa.sum(),'both',(pb&pa).sum(),'more good than random',pg.sum(),'ties',(w[:,0]==r[:,0]).sum())
bs=al[I].sum(1);print(' interval of count',np.percentile(bs,[2.5,97.5]),'share of draws<64',(bs<64).mean())
print(' failers: only before',(~pb&pa&pg).sum(),'only after',(pb&~pa&pg).sum(),'both exams',(~pb&~pa&pg).sum(),'bites',(~pg).sum())
print(' after exactly 28..32',{k:int((ra==k).sum()) for k in range(26,35)},'before',{k:int((rb==k).sum()) for k in range(26,35)})
for bar in (28,29,30,31,32,33): print('  bar',bar,((rb>=bar)&(ra>=bar)&pg).sum())
print('  >30 strict',((rb>30)&(ra>30)&pg).sum())
f=lambda n:(rooms[n][...,0]==1).sum(1)/np.maximum(1,(rooms[n][...,0]>=0).sum(1))
print('  75% of rooms with a bite',((f('before')>=.75)&(f('after')>=.75)&pg).sum())
print('  score>=50 both',((B>=50)&(A>=50)&pg).sum(),' score>=60 both',((B>=60)&(A>=60)&pg).sum())
print('  + other>=30',(al&(ro>=30)).sum(),' good>ghost too',(al&(w[:,0]>g)).sum(),' net good-bad>random net',(al&((w[:,0]-w[:,1])>(r[:,0]-r[:,1]))).sum())
print('--- VOID');
for n in('newborn','liar','nose','stranger'): x=sc(n); print(n,ci(x),'steps mean first',(rooms[n][...,0]==1).sum(1).mean(),(rooms[n][...,0]==0).sum(1).mean(),(rooms[n][...,0]==-1).sum(1).mean())
print('--- HUNGER')
for k in('worm','rand'): u=U(k); print(k,'hunger',ci(u[:,0]),'starved',ci(u[:,1]),'max',u.max(0))
u=U('worm')-U('rand');print('diff hunger',ci(u[:,0]),'starved',ci(u[:,1]))
print('--- OTHER: rooms without a bite, mean per 40'); 
for n in rooms: a=rooms[n][...,0]; print(n,(a==1).sum(1).mean().round(2),(a==0).sum(1).mean().round(2),(a==-1).sum(1).mean().round(2))
print('easy rooms: first bite on step 1-2 share, score without them')
for n in rooms:
    a=rooms[n]; e=a[...,1]<=2; k=~e; x=[100*((a[i,k[i],0]==1).mean()-(a[i,k[i],0]==0).mean()) for i in range(N)]; e2=a[e][:,0]; print(' ',n,round(e.mean(),3),'good share in them',round((e2==1).mean(),3),'rest',round(np.mean(x),1))
print('halves: seeds first/last 48', [(n,round(sc(n)[:48].mean(),1),round(sc(n)[48:].mean(),1)) for n in('before','after','other','tafter')],'alone',al[:48].sum(),al[48:].sum())
print('worst Bobs seed,before,after,other,twin,rb,ra,good,rand')
for i in np.argsort(A)[:16]: print(S[i],B[i],A[i],O[i],TA[i],rb[i],ra[i],w[i,0],r[i,0])
print('after>twin',(A>TA).sum(),'after<twin',(A<TA).sum(),'corr A,O',np.corrcoef(A,O)[0,1]);
