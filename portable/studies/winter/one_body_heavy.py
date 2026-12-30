# Fat is heavy: a step costs rate x (1 + w x fat). One body, meals by dice, more seldom in winter; one more fruit eaten when full at a given time of the year: relief it brings, later steps counting .97 .99 .995 .999. The very same meals with and without it.
# How fat gives: "always" 1/burn of it each step; "hungry" that times how hungry he is; "starving" only at the worst hunger (the old law)
import numpy as np, sys
G=np.array([.97,.99,.995,.999]); L=np.log(G); R=.005
def step(h,F,e,law,burn,w,meal,waste):
    cost=R*(1+w*F)
    want=F/burn*(1 if law=="always" else 3*h if law=="hungry" else 0)
    give=np.minimum(cost,np.minimum(F,want)); F=F-give; h=h+cost-give
    F=np.where(e,F+(1-waste)*np.maximum(0,meal-h),F); h=np.where(e,np.maximum(0,h-meal),h)
    b=np.where(h>=1,np.minimum(F,h-1+1e-6),0); return h-b,F-b
def run(law,burn,w,meal,waste,m,cold,t0,n=1200,reps=1000,seed=0):
    d=np.random.default_rng(seed); W=1600
    pace=cold+(1-cold)*(1+np.cos(2*np.pi*np.arange(-W+t0,n+t0)/800))/2
    eat=d.random((reps,W+n))<pace/m
    h=np.full(reps,.3); F=np.zeros(reps); S=[]
    for t in range(W):
        h,F=step(h,F,eat[:,t],law,burn,w,meal,waste); s=h>=1; h=np.where(s,.3,h); F=np.where(s,0,F)
        if t>=W-800: S.append((h.mean(),s.mean(),F.mean()))
    h0,h1,F0,F1=h*0,h*0,F.copy(),F+(1-waste)*meal
    v=np.zeros((4,reps)); p0,p1=h0**2,h1**2; a0=a1=np.ones(reps)
    for t in range(n):
        h0,F0=step(h0,F0,eat[:,W+t],law,burn,w,meal,waste); h1,F1=step(h1,F1,eat[:,W+t],law,burn,w,meal,waste)
        q0,q1=np.minimum(1,h0)**2,np.minimum(1,h1)**2
        v+=10*np.exp(L*t)[:,None]*(a1*(p1-q1)-a0*(p0-q0)); a0,a1=a0*(h0<1),a1*(h1<1); p0,p1=q0,q1
    S=np.array(S); return v.mean(1),S[:,0].mean(),S[:,1].sum(),S[:,2].mean()
if __name__=="__main__":
    print("law, burn, weight | meal, lost, every m steps | worth .97 .99 .995 .999 at: spring (t 600) | midsummer (0) | mid-autumn (200) | late autumn (300) | mean hunger, starved a year, fat")
    for law,burn in (("always",800),("hungry",800),("hungry",400),("starving",0)):
        for w in (0,.5,1):
            for meal,waste,m in ((.35,.5,35),(.7,0,90)):
                r=[run(law,burn or 1,w,meal,waste,m,.25,t0) for t0 in (600,0,200,300)]
                print(f"{law:8s} {burn:3d} {w:3.1f} | {meal} {waste} {m:3d} | "+" | ".join(" ".join(f"{x:+.2f}" for x in q[0]) for q in r)+f" | {r[0][1]:.2f} {r[0][2]:.2f} {r[0][3]:.2f}",flush=True)
