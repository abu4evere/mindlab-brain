# Fat is heavy only when he WALKS (resting costs the plain rate). He rests a part of the time: when not hungry (h<.1 rests, else walks); meals only come while he walks, so resting has a price.
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from one_body_heavy import *
def life(law,burn,w,m,cold,eatfull,restunder,meal=.7,waste=0,years=9,reps=900,walk=1.0):
    d=np.random.default_rng(5); h=np.full(reps,.3); F=np.zeros(reps); a=np.zeros(4)
    for t in range(800*years):
        p=(t/800)%1; walks=h>=restunder
        e=walks&(d.random(reps)<(cold+(1-cold)*(1+np.cos(2*np.pi*p))/2)/m)
        ok={"always":True,"never":False,"autumn":p<.5,"spring":p>=.5}[eatfull]
        if not ok: e&=h>=.1
        cost=R*(1+w*F*walks); want=F/burn*(1 if law=="always" else 3*h if law=="hungry" else 0)
        give=np.minimum(cost,np.minimum(F,want)); F=F-give; h=h+cost-give
        F=np.where(e,F+(1-waste)*np.maximum(0,meal-h),F); h=np.where(e,np.maximum(0,h-meal),h)
        b=np.where(h>=1,np.minimum(F,h-1+1e-6),0); h=h-b; F=F-b; s=h>=1
        if t>=800: a+=((np.minimum(1,h)**2).mean(),s.mean(),F.mean(),walks.mean())
        h=np.where(s,.3,h); F=np.where(s,0,F)
    a/=800*(years-1); return f"{1000*a[0]:4.0f}/{800*a[1]:.2f}/{a[2]:.1f}/{100*a[3]:3.0f}"
k=int(sys.argv[1]); G4=[(l,b,w,c,m) for l,b in (("always",400),("hungry",200),("hungry",400)) for w in (.5,1) for c in (.25,0) for m in (30,)]
for g in G4[k::3]:
    print(f"{g[0]:7s} fat {g[1]} weight {g[2]} winter {g[3]:4.2f} | rests under | "+" | ".join(f"{r}: "+" ".join(f"{x} {life(*g[:3],g[4],g[3],x,r)}" for x in ("always","never","autumn","spring")) for r in (0,.1,.3)),flush=True)
