import sys,time; sys.path.insert(0,"D:/mindlab/portable/studies/one_bob"); sys.argv=["x"]
import when as Q, when_pure as P, numpy as np
from portable.worlds.buttons import ButtonWorld
def live(land,dice):
    w,d=ButtonWorld(life=3000),np.random.default_rng(dice); o,X,A,U,C=w.reset(land),[],[],[],[]
    while not o.done and len(X)<3000:
        a=int(d.integers(5)); x=w.step(a); X.append(o.senses);A.append(a);U.append(float(np.square(o.needs).sum()-np.square(x.needs).sum()));C.append(float(o.needs.sum()-x.needs.sum())); o=x
    return np.array(X,float),np.array(A),np.array(U),np.array(C),int(w.enabling_lamp)
V={"square, no cap":(0,1e9),"square, cap 10":(0,10.),"plain, no cap":(1,1e9),"plain, cap 10":(1,10.),"plain, cap 5":(1,5.01)}
out,k,t0={}, {},time.time()
for s in range(300,305):
    L=[live(50_000+s,[s,1]),live(60_000+s,[s,2]),live(50_000+s,[s,3])]
    for h,(lin,cap) in V.items():
        ear=Q.When(6,5,cap=cap,seed=s)
        for name,(X,A,U,C,lamp) in zip(("A","B new","A again"),L):
            for i in range(len(X)):
                ear.feel(X[i]); ear.tell(X[i],int(A[i]),U[i],C[i] if lin else U[i])
                if i+1 in P.AT:
                    T=ear.T@ear.T; out.setdefault((name,h,i+1),[]).append(100*T[lamp,lamp]/np.trace(T))
        k.setdefault(h,[]).append(len(ear.kept))
print(f"{time.time()-t0:.0f} s",P.AT,{h:np.mean(v) for h,v in k.items()})
for n in ("A","B new","A again"):
    for h in V: print(f"{n:9s}{h:16s}"+"".join(f"{np.mean(out[n,h,t]):6.0f}" for t in P.AT))
