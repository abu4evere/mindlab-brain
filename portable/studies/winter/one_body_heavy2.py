# The jumps of one fruit's worth, and four habits for whole years: always eat when full (<.1), never, only midsummer to midwinter, only midwinter to midsummer. One body, meals by dice.
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from one_body_heavy import *
def jumps(law,burn,w,meal,waste,m,cold,t0,n=1200,reps=1500,seed=1):

    d=np.random.default_rng(seed); W=1600
    pace=cold+(1-cold)*(1+np.cos(2*np.pi*np.arange(-W+t0,n+t0)/800))/2
    eat=d.random((reps,W+n))<pace/m
    h=np.full(reps,.3); F=np.zeros(reps)
    for t in range(W):
        h,F=step(h,F,eat[:,t],law,burn,w,meal,waste); s=h>=1; h=np.where(s,.3,h); F=np.where(s,0,F)
    h0,h1,F0,F1=h*0,h*0,F.copy(),F+(1-waste)*meal
    tot=np.zeros((2,4,reps)); p=[h0**2,h1**2]; al=[np.ones(reps)]*2
    st=[(h0,F0),(h1,F1)]
    for t in range(n):
        for i in (0,1):
            h,F=step(*st[i],eat[:,W+t],law,burn,w,meal,waste); q=np.minimum(1,h)**2
            tot[i]+=10*np.exp(L*t)[:,None]*al[i]*(p[i]-q); al[i]=al[i]*(h<1); p[i]=q; st[i]=(h,F)
    return tot[1].std(1)
def habit(who,law,burn,w,meal,waste,m,cold,years=12,reps=1500,seed=2):
    d=np.random.default_rng(seed); h=np.full(reps,.3); F=np.zeros(reps); out=[]
    for t in range(800*years):
        p=(t/800)%1; e=d.random(reps)<(cold+(1-cold)*(1+np.cos(2*np.pi*p))/2)/m
        stores=who=="always" or who=="autumn" and p<.5 or who=="spring" and p>=.5
        if not stores: e&=h>=.1
        h,F=step(h,F,e,law,burn,w,meal,waste); s=h>=1
        out.append((h.mean(),(np.minimum(1,h)**2).mean(),s.mean(),F.mean())); h=np.where(s,.3,h); F=np.where(s,0,F)
    o=np.array(out[800:]).mean(0); return f"{who} hunger {o[0]:.2f} felt {1000*o[1]:.0f} starved a year {800*o[2]:.2f} fat {o[3]:.2f}"
for law,burn,w,meal,waste,m in (("always",800,.5,.7,0,60),("always",800,.5,.7,0,90),("hungry",400,.5,.7,0,60),("starving",1,.5,.7,0,60),("starving",1,.25,.7,0,60),("always",800,.5,.35,.5,25)):
    r=[run(law,burn,w,meal,waste,m,.25,t0,reps=1500)[0] for t0 in (600,200,300)]
    print(law,burn,"weight",w,"meal",meal,"lost",waste,"every",m,"| spring, autumn, late autumn"," | ".join(" ".join(f"{x:+.2f}" for x in q) for q in r),"| jumps",jumps(law,burn,w,meal,waste,m,.25,300).round(2))
    print("    "+"; ".join(habit(x,law,burn,w,meal,waste,m,.25) for x in ("always","never","autumn","spring")),flush=True)
