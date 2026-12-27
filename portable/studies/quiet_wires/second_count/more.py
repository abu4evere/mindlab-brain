import io,contextlib,math
src=open(__import__('sys').argv[1],encoding='utf8').read()
with contextlib.redirect_stdout(io.StringIO()): exec(src)
g=np.array(get('stay','other place')); rooms['twin_other']=g
TO=sc('twin_other'); print('twin who never went, exam at the other place',ci(TO),'| his other - twin other',ci(O-TO),'| >=30 rooms',((g[...,0]==1).sum(1)>=30).sum())
print('--- alternative scores')
for n in rooms:
    a=rooms[n][...,0]; G=(a==1).sum(1);Bd=(a==0).sum(1); t=G+Bd
    ok=t>0; x=np.where(ok,100*(G-Bd)/np.maximum(t,1),0.); pooled=100*(G[I].sum(1)-Bd[I].sum(1))/t[I].sum(1)
    x3=100*G/40
    gb=sc(n); bb=gb[I].mean(1)
    print(n,'per bite',ci(x)[:30],'| pooled',round(100*(G.sum()-Bd.sum())/t.sum(),2),np.percentile(pooled,[2.5,97.5]).round(2),'| 90% iv',np.percentile(bb,[5,95]).round(2),'| t',round(gb.mean()/(gb.std(ddof=1)/96**.5),2),'| Bobs>=30',(G>=30).sum(),'median',np.median(gb))
for sd in range(5):
    r2=np.random.default_rng(sd).integers(0,96,(10000,96)); nb=sc('newborn')[r2].mean(1); print('newborn seed',sd,np.percentile(nb,[2.5,97.5]).round(2),end=' ')
print()
# same rooms? agreement of first bite in rooms with a bite on step 1
nm=list(rooms)
for i,a in enumerate(nm):
    for b in nm[i+1:]:
        A1=rooms[a];B1=rooms[b]; k=(A1[...,1]==1); print(f'{a}/{b}: step-1 rooms of first also step-1 same result in second {((B1[...,1]==1)&(A1[...,0]==B1[...,0]))[k].mean():.2f}',end=' ; ')
print()
print('--- rule 5 other ways')
z=1.96;p=al.mean();n=96;print('Wilson',((p+z*z/2/n)+np.array([-1,1])*z*math.sqrt(p*(1-p)/n+z*z/4/n/n))/(1+z*z/n)*100)
print('other score>=45 too',(al&(O>=45)).sum(),'after>=.75 twin too',(al&(A>=.75*TA)).sum(),'after>=.75 before too',(al&(A>=.75*B)).sum(),'all alone (before>=60, after>=.75 twin, other>=45, bites>random & ghost)',((B>=60)&(A>=.75*TA)&(O>=45)&pg).sum(),'plus 30/40 rooms',(al&(B>=60)&(A>=.75*TA)&(O>=45)).sum())
print('good>random mean of all',(w[:,0]>r[:,0].mean()).sum(),'good>=1.5x own random',(al&(w[:,0]>=1.5*r[:,0])).sum())
print('twin before&after>=30',((rb>=30)&((rooms['tafter'][...,0]==1).sum(1)>=30)).sum())
print('min of ratios him/random',(w[:,0]/r[:,0]).min(),'net good-bad him',ci(w[:,0]-w[:,1]),'random',ci(r[:,0]-r[:,1]))
print('good share of bites him',(w[:,0]/w.sum(1)).mean(),'random',(r[:,0]/r.sum(1)).mean())
print('starved bobs',[(S[i],d['worm'][i]['hunger']) for i in range(96) if d['worm'][i]['hunger'][1]>0])
print('granularity of home',set((w*2%1).ravel().tolist()),set((r*2%1).ravel().tolist()))
for k in('worm','stay','rand','liar'):
    m=np.array([os.path.getmtime(f'{P[k]}_{s}.json') for s in S]); o=np.argsort(m); print(k,'max rank shift vs seed order',int(np.abs(np.argsort(o)-np.arange(96)).max()),'biggest gap s',round(float(np.diff(np.sort(m)).max()),1))
print('page saved',__import__('datetime').datetime.fromtimestamp(os.path.getmtime('D:/mindlab/design/portable_brain/worm_exam_v3.md')))
print('hunger same worm/stay',sum(a['hunger']==b['hunger'] for a,b in zip(d['worm'],d['stay'])))
print('unfit (kept) one by one: A<.75TA',(A<.75*TA).sum(),'lost>=30 points vs before',(B-A>=30).sum(),'twin lost>=30',(B-TA>=30).sum())
