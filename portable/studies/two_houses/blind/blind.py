import numpy as np, sys
D='D:/mindlab/portable/output/two_houses/'
SE=list(range(4000,4048)); VA=['today_bob','today_stayed','today_newborn','new_bob','new_stayed','new_newborn','random_random']
data={}
prob=[]
def note(*a): prob.append(' '.join(map(str,a)))
hung=[0,0,0]  # hunger check: agree, disagree, n
for v in VA:
    for s in SE:
        with np.load(f'{D}{v}_{s}.npz',allow_pickle=False) as z:
            L=z['lives'].astype(int); ate=z['ate'].astype(int); mv=z['moves'].astype(int); need=z['need'].astype(float)
        n=L[:,5]; end=np.cumsum(n); st=end-n
        if not (end[-1]==len(ate)==len(mv)==len(need)): note(v,s,'length mismatch')
        if n.min()<1 or n.max()>600: note(v,s,'life length out of 1..600',n.min(),n.max())
        good=np.zeros(len(L),int); bad=good.copy(); first=np.full(len(L),-1); fstep=np.full(len(L),-1)
        for i in range(len(L)):
            a=ate[st[i]:end[i]]; g=1 if L[i,4]==0 else 2
            good[i]=(a==g).sum(); bad[i]=((a>0)&(a!=g)).sum()
            k=np.flatnonzero(a)
            if len(k): first[i]=int(a[k[0]]==g); fstep[i]=k[0]
            # hunger: start 0.3; next need = change by food + 1/200
            h=need[st[i]:end[i]]
            if abs(h[0]-0.3)>1e-5: note(v,s,'life',i,'start hunger',h[0])
            d=np.diff(h); aa=a[:-1]
            exp=np.where(aa==0,.005,np.where(aa==g,-.345,.205))
            ok=np.abs(d-exp)<1e-4
            # good food floors at 0: next need in 0..0.005
            fl=(aa==g)&(h[:-1]<.35+.006)&(h[1:]<.0051+1e-4); ok|=fl
            hung[0]+=ok.sum(); hung[1]+=(~ok).sum()
            lasth=h[-1]+(.005 if a[-1]==0 else (-.345 if a[-1]==g else .205))
            whole=(n[i]==600) or lasth>=1-1e-3
            if not whole: note(v,s,'life',i,'part',L[i,0],'not whole: steps',n[i],'last hunger',round(lasth,3))
        # runner summary cross-check
        c=dict(dead=(L[:,6]!=0).astype(int),)
        if not np.array_equal(L[:,7],good): note(v,s,'col7 != good')
        if not np.array_equal(L[:,8],bad): note(v,s,'col8 != bad')
        if not np.array_equal(L[:,9],first): note(v,s,'col9 != first')
        data[v,s]=dict(L=L,ate=ate,mv=mv,need=need,st=st,end=end,good=good,bad=bad,first=first,fstep=fstep)
def exam(v,p,key):
    out=np.zeros((48,40))
    for j,s in enumerate(SE):
        d=data[v,s]; w=np.flatnonzero(d['L'][:,0]==p); L=d['L'][w]
        o=np.argsort(L[:,1]*2+L[:,2],kind='stable'); assert len(w)==40
        out[j]=(L[:,5] if key=='steps' else d[key][w])[o]
    return out
def share(f): # per Bob
    n=(f>=0).sum(1); g=(f==1).sum(1)
    return np.where(n>0,100*g/np.maximum(n,1),50.), [SE[i] for i in np.flatnonzero(n==0)]
def ci(x,seed=0):
    r=np.random.default_rng(seed); x=np.asarray(x,float); assert len(x)==48
    m=x[r.integers(0,48,(10000,48))].mean(1); return x.mean(),*np.percentile(m,[2.5,97.5])
F=lambda t,nd=2: f'{t[0]:.{nd}f} [{t[1]:.{nd}f}, {t[2]:.{nd}f}]'
if __name__=='__main__':
    print('PROBLEMS',len(prob)); print('\n'.join(prob[:20])); print('hunger steps ok/not',hung)
    PN={1:'A exam1',2:'B exam1',4:'A exam2',5:'B exam2',6:'A ex2 old senses+inout',7:'A ex2 old predictor+need+scorer'}
    ex={}
    for v in VA:
        for p in PN:
            if not (data[v,4000]['L'][:,0]==p).any(): continue
            f=exam(v,p,'first'); sh,no=share(f); g=exam(v,p,'good'); b=exam(v,p,'bad'); 
            ex[v,p]=dict(f=f,sh=sh,g=g.mean(1),b=b.mean(1),nob=(f<0).mean(1)*100)
            print(f"{v:14s} {PN[p]:32s} share {F(ci(sh))} | no bite {100*(f<0).mean():.2f}% ({(f<0).sum()}) | bobs>=75: {(sh>=75).sum()} >75: {(sh>75).sum()} | good/room {g.mean():.2f} bad {b.mean():.2f} steps {exam(v,p,'steps').mean():.1f} | no-bite Bobs {no}")
    for V in ['today','new']:
        B=V+'_bob'; S=V+'_stayed'; R='random_random'
        print('=====',V)
        print(' A ex1 good-RANDOM',F(ci(ex[B,1]['g']-ex[R,1]['g'])),' B ex2 good-RANDOM',F(ci(ex[B,5]['g']-ex[R,2]['g'])))
        dB=ex[B,4]['sh']-ex[B,1]['sh']; dS=ex[S,4]['sh']-ex[S,1]['sh']
        print(' rule2 BOB A2-A1',F(ci(dB)),' STAYED',F(ci(dS)),' rule3 diff',F(ci(dB-dS)))
        print(' no-bite change A',F(ci(ex[B,4]['nob']-ex[B,1]['nob'])))
        for p in (6,7): print(' part',p,'minus A ex2',F(ci(ex[B,p]['sh']-ex[B,4]['sh'])))
        for arm in (B,S):
            fa,fb=ex[arm,4]['f'],ex[arm,5]['f']; both=(fa==1)&(fb==1); has=(fa>=0)&(fb>=0)
            print(f' {arm} right in both houses exam2: of all 40',F(ci(100*both.mean(1))),' of rooms with bite in both',F(ci(np.array([100*both[i][has[i]].mean() if has[i].any() else 25 for i in range(48)]))))
            fa,fb=ex[arm,1]['f'],ex[arm,2]['f']; print('    same exam1',F(ci(100*((fa==1)&(fb==1)).mean(1))))
        f1,f2=ex[B,1]['f'],ex[B,4]['f']; T=np.array([[((f1==a)&(f2==b)).sum() for b in (1,0,-1)] for a in (1,0,-1)])
        print(' A rooms before(rows good/bad/none) x after:',T.tolist())
        print(' Bobs >=75 in both A2 and B2:',((ex[B,4]['sh']>=75)&(ex[B,5]['sh']>=75)).sum(), ' A1&B2:',((ex[B,1]['sh']>=75)&(ex[B,5]['sh']>=75)).sum())
        # seed sensitivity
        print(' seeds 1-3: rule2',[F(ci(dB,k)) for k in (1,2,3)],' rule3',[F(ci(dB-dS,k)) for k in (1,2,3)])
    print('===== CHECKS')
    for V in ['today','new']:
        bad=0
        for s in SE:
            a,b=data[V+'_bob',s],data[V+'_stayed',s]; na,nb=[(d['L'][:,0]<=2).sum() for d in (a,b)]; ea,eb=a['end'][na-1],b['end'][nb-1]
            same=na==nb and np.array_equal(a['L'][:na],b['L'][:nb]) and ea==eb and all(np.array_equal(a[k][:ea],b[k][:eb]) for k in ('mv','ate','need')) and (a['L'][:na,0]<=2).all()
            bad+=not same
        print(V,'BOB vs STAYED parts 0-2 differ in',bad,'of 48')
    kinds={}
    for v in VA:
        c={}; wrong=0
        for s in SE:
            L=data[v,s]['L']; 
            A=L[np.isin(L[:,0],[0,1,4,6,7,8])]; Bb=L[np.isin(L[:,0],[2,5])]; T=L[L[:,0]==3]
            ka=set(map(tuple,A[:,3:5])); kb=set(map(tuple,Bb[:,3:5])); a=next(iter(ka)); b=next(iter(kb))
            if len(ka)!=1 or len(kb)!=1 or b!=(1-a[0],1-a[1]): wrong+=1
            if len(T) and set(map(tuple,T[:,3:5]))!=({b} if v.endswith('bob') else {a}): wrong+=1
            c[a]=c.get(a,0)+1; kinds.setdefault(s,set()).add(a)
        print(v,'kinds (look,good) of A:',dict(sorted(c.items())),'wrong houses',wrong)
    print('home the same over all files of a seed:',all(len(k)==1 for k in kinds.values()))
    nr=0
    for (v,s),d in data.items():
        L=d['L']
        if L[~np.isin(L[:,0],[1,2,4,5,6,7]),2].any(): nr+=1
        for p in np.unique(L[:,0]):
            if p in (0,3,8): 
                if not np.array_equal(L[L[:,0]==p][:,1],np.arange((L[:,0]==p).sum())): nr+=1
                continue
            if set(map(tuple,L[L[:,0]==p][:,1:3]))!={(r,t) for r in range(20) for t in (0,1)}: nr+=1
    print('files/parts where rooms are not 20 x (plain,twin):',nr)
    # stays
    for v in ['today_bob','today_stayed','new_bob','new_stayed']:
        for p in (0,3):
            tot=[];short=0
            for s in SE:
                L=data[v,s]['L']; n=L[L[:,0]==p][:,5]; tot.append(n.sum()); short+= n[:-1].sum()>=15000
            print(v,'part',p,'steps min/max',min(tot),max(tot),'stays that went on a life too long',short,'lives',np.mean([ (data[v,s]['L'][:,0]==p).sum() for s in SE]))
    print('part 8 lives',{v:{(data[v,s]['L'][:,0]==8).sum() for s in SE} for v in ['today_bob','today_stayed','new_bob','new_stayed']})
    # same room contents: compare first bite where moves agree up to it
    def rooms(v,s,p):
        d=data[v,s]; return {(d['L'][i,1],d['L'][i,2]):i for i in np.flatnonzero(d['L'][:,0]==p)}
    def cmp(v1,p1,v2,p2,twin):
        n=ok=0
        for s in SE:
            d1,d2=data[v1,s],data[v2,s]; r1,r2=rooms(v1,s,p1),rooms(v2,s,p2)
            for (r,t),i in r1.items():
                if twin and t: continue
                j=r2[r,1-t] if twin else r2[r,t]
                f1,f2=d1['fstep'][i],d2['fstep'][j]; c=[x for x in (f1,f2) if x>=0]
                if not c: continue
                k=min(c); a=d1['mv'][d1['st'][i]:d1['st'][i]+k+1]; b=d2['mv'][d2['st'][j]:d2['st'][j]+k+1]
                if len(a)!=len(b) or not np.array_equal(a,b): continue
                n+=1; x,y=d1['ate'][d1['st'][i]+k],d2['ate'][d2['st'][j]+k]
                ok+= (x>0 and y==3-x) if twin else (x==y)
        return ok,n
    for v in VA:
        for p in (1,2,4,5):
            if not (data[v,4000]['L'][:,0]==p).any(): continue
            print(' twin check',v,p,'exchanged/comparable',cmp(v,p,v,p,True))
    for v1,p1,v2,p2 in [('today_bob',1,'today_bob',2),('today_bob',1,'today_bob',4),('today_bob',1,'today_bob',5),('new_bob',1,'new_bob',5),('new_bob',1,'new_bob',4),('today_bob',1,'new_bob',1),('today_bob',1,'today_newborn',1),('today_bob',1,'random_random',1),('today_bob',5,'random_random',2),('new_bob',1,'random_random',1),('new_bob',5,'random_random',2),('random_random',1,'random_random',2),('today_stayed',4,'today_bob',4),('new_stayed',4,'new_bob',4)]:
        print(' same-room check',v1,p1,v2,p2,'same/comparable',cmp(v1,p1,v2,p2,False))
