from blind2 import *
import re
print('problems',len(prob),'hunger',hung[:2])
for v in VA:
    for p in (1,2,4,5,6,7):
        if not (data[v,4048]['L'][:,0]==p).any(): continue
        f=exam(v,p,'first'); sh=share(f)[0]; nb=(f<0).mean()
        print(f"{v:14s} p{p} share {F(ci(sh),1)} nobite {100*nb:.1f} ({(f<0).sum()}) {'NOT READ' if nb>.25 else ''} >=75 {(sh>=75).sum()} good {exam(v,p,'good').mean():.1f} bad {exam(v,p,'bad').mean():.1f} steps {exam(v,p,'steps').mean():.0f}")
B,S,R='new_bob','new_stayed','random_random'; h=lambda v,p:share(exam(v,p,'first'))[0]; g=lambda v,p:exam(v,p,'good').mean(1); n=lambda v,p:100*(exam(v,p,'first')<0).mean(1)
dB,dS=h(B,4)-h(B,1),h(S,4)-h(S,1)
for k,x in dict(goodA=g(B,1)-g(R,1),goodB=g(B,5)-g(R,2),rule2=dB,stayed=dS,rule3=dB-dS,nobite=n(B,4)-n(B,1),p6=h(B,6)-h(B,4),p7=h(B,7)-h(B,4)).items(): print(k,F(ci(x),1))
print('goodB other seeds',[F(ci(g(B,5)-g(R,2),k),2) for k in range(1,6)]); print('B2 share other seeds',[F(ci(h(B,5),k),1) for k in range(1,6)])
for a in (B,S):
    fa,fb=exam(a,4,'first'),exam(a,5,'first'); b=(fa==1)&(fb==1); H=(fa>=0)&(fb>=0); print(a,'both of 40',F(ci(100*b.mean(1)),1),'with bite in both',F(ci(100*b.sum(1)/H.sum(1)),1),'min rooms',H.sum(1).min())
x=np.sort(h(B,5)); print('B2 shares sorted',x.round(0).astype(int).tolist()); print('Bobs lower in A2',(dB<0).sum())
c6=n1=tot=bad=0
for (v,s),d in data.items():
    L=d['L']; tot+=len(L)
    for i in range(len(L)):
        q=d['need'][d['st'][i]:d['end'][i]]; a=d['ate'][d['end'][i]-1]; G=1 if L[i,4]==0 else 2
        died=q[-1]+(.005 if a==0 else -.345 if a==G else .205)>=1-1e-3; c6+=int(died)!=L[i,6]; n1+=(q>=1).any(); bad+=not(died or L[i,5]==600)
print('lives',tot,'col6 differs',c6,'go on after hunger 1',n1,'ended wrongly',bad)
def total(path,drop):
    t=[0,0];r=[0,0]
    for l in open(path):
        m=re.search(r'\(np\.int64\((\d+)\), (\d+)\)',l)
        if not m: continue
        if 'twin check' in l:
            if any(x in l for x in drop): continue
            t[0]+=int(m[1]);t[1]+=int(m[2])
        elif 'same-room' in l: r[0]+=int(m[1]);r[1]+=int(m[2])
    return t,r
print('second try twins/same rooms',total('blind2_out.txt',['new_stayed 1','new_stayed 2']))
print('FIRST try all',total('blind_out.txt',[]),'without arms that are the same data',total('blind_out.txt',['stayed 1','stayed 2','new_newborn']))
