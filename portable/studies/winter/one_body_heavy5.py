# Fat is heavy while walking; who is full may rest. Habits: when full (h<.1) he goes on walking and eating (busy) or rests: all the year, never, or only in a part of the year that begins at p0 and lasts half or a quarter of it.
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from one_body_heavy import *
def many(law,burn,w,m,cold,meal=.7,waste=0,years=9,reps=700):
    P=[("busy",0,1),("rests",0,0)]+[(f"{l:.2f} from {s:.3f}",s,l) for l in (.25,.5) for s in np.arange(0,1,.125)]
    d=np.random.default_rng(6); k=len(P); h=np.full((k,reps),.3); F=np.zeros((k,reps)); a=np.zeros((k,2))
    st=np.array([q[1] for q in P]); ln=np.array([q[2] for q in P])
    for t in range(800*years):
        p=(t/800)%1; busy=((p-st)%1)<ln; walks=busy[:,None]|(h>=.1)
        e=walks&(d.random(reps)<(cold+(1-cold)*(1+np.cos(2*np.pi*p))/2)/m)[None]
        cost=R*(1+w*F*walks); want=F/burn*(1 if law=="always" else 3*h if law=="hungry" else 0)
        give=np.minimum(cost,np.minimum(F,want)); F=F-give; h=h+cost-give
        F=np.where(e,F+(1-waste)*np.maximum(0,meal-h),F); h=np.where(e,np.maximum(0,h-meal),h)
        b=np.where(h>=1,np.minimum(F,h-1+1e-6),0); h=h-b; F=F-b; s=h>=1
        if t>=800: a+=np.c_[(np.minimum(1,h)**2).mean(1),s.mean(1)]
        h=np.where(s,.3,h); F=np.where(s,0,F)
    a/=800*(years-1); return [q[0] for q in P],1000*a[:,0],800*a[:,1]
G5=[(l,b,w,m,c) for l,b in (("always",400),("hungry",200),("starving",1)) for w in (0,.25,.5,1) for c in (.25,0) for m in (30,)]
k=int(sys.argv[1])
for g in G5[k::4]:
    n,f,s=many(*g); i=int(np.argmin(f)); half=slice(10,18); tot=f+1000*s*0
    print(f"{g[0]:8s} fat {g[1]:3d} weight {g[2]:4.2f} winter {g[4]:4.2f} | busy {f[0]:.0f}/{s[0]:.2f} rests {f[1]:.0f}/{s[1]:.2f} | least felt: {n[i]} {f[i]:.0f}/{s[i]:.2f} | half a year busy, from 0 .125 ... : "+" ".join(f"{x:.0f}/{y:.2f}" for x,y in zip(f[half],s[half])),flush=True)
