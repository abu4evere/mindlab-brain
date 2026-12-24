from blind import *
print('problems',len(prob))
c6=n1=tot=0
for (v,s),d in data.items():
    L=d['L']; tot+=len(L)
    for i in range(len(L)):
        h=d['need'][d['st'][i]:d['end'][i]]; a=d['ate'][d['end'][i]-1]; g=1 if L[i,4]==0 else 2
        last=h[-1]+(.005 if a==0 else -.345 if a==g else .205)
        died=last>=1-1e-3; c6+= int(died)!=L[i,6]; n1+= (h>=1).any()
print('lives',tot,'column 6 differs from hunger reaching 1:',c6,' lives that go on after hunger 1:',n1)
dif=sum(not all(np.array_equal(data['today_newborn',s][k],data['new_newborn',s][k]) for k in ('L','mv','ate','need')) for s in SE); print('newborn today vs new differ',dif)
d0=sum(not np.array_equal(data['today_bob',s]['mv'][:data['today_bob',s]['end'][0]],data['new_bob',s]['mv'][:data['new_bob',s]['end'][0]]) for s in SE); print('first life today vs new differ',d0)
for V in ('today','new'):
    B=V+'_bob';S=V+'_stayed'
    f1,f2,s2=exam(B,1,'first'),exam(B,4,'first'),exam(S,4,'first')
    a,b=share(f1)[0],share(f2)[0]
    print(V,'Bobs with lower share in A exam 2:',(b<a).sum(),' smallest loss',(a-b).min(),' loss >=10:',((a-b)>=10).sum())
    R=lambda x:100*(x==1).mean(1)
    print('  loss if no-bite counts wrong in both',F(ci(R(f2)-R(f1))))
    print('  no-bite counts 50%',F(ci(100*(np.where(f2<0,.5,f2)-np.where(f1<0,.5,f1)).mean(1))))
    print('  kindest: no-bite right in ex2, wrong in ex1',F(ci(100*(f2!=0).mean(1)-R(f1))))
    both=(f1>=0)&(f2>=0); print('  only rooms with a bite in both exams',F(ci([100*(f2[i][both[i]].mean()-f1[i][both[i]].mean()) for i in range(48)])))
    g=exam(B,5,'good').mean(1)-exam('random_random',2,'good').mean(1)
    print('  B ex2 good food minus RANDOM, other draw seeds',[F(ci(g,k),3) for k in range(6)])
    for p in (1,2,4,5): print('   no-bite rooms',p,F(ci(100*(exam(B,p,'first')<0).mean(1))))
    f5=exam(B,5,'first'); k=np.array([data[B,s]['L'][0,4] for s in SE]); print('  B ex2 share by good food at home X/Y',share(f5)[0][k==0].mean().round(1),share(f5)[0][k==1].mean().round(1))
