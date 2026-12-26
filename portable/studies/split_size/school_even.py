"""In school there is one body, so OWN differs from TODAY only in reliving the older half evenly. What does that alone do? (960 Bobs, asked afterwards)"""
import sys
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parents[2]/"output"/"forgetting_cure"; S=range(3000,3960)
A={a:np.zeros((960,2,40)) for a in ("today","own","new","small","big")}; T={a:np.zeros((960,2,40)) for a in A}
for a in A:
    for i,s in enumerate(S):
        with np.load(OUT/f"{a}_{s}.npz") as f:
            for part,k,n,end,ap in f["lives"].tolist():
                if part<2: A[a][i,part,k]=ap; T[a][i,part,k]=n
D=np.random.default_rng(1).integers(0,960,(10000,960))
def ci(x):
    b=x[D].mean(1); return f"{x.mean():+.2f} [{np.quantile(b,.025):+.2f}, {np.quantile(b,.975):+.2f}]"
print("school, apples per life, blocks of 5 lives")
for a in A: print(f" {a:6s}"," ".join(f"{A[a][:,0,k:k+5].mean():5.2f}" for k in range(0,40,5)), "| steps in school", f"{T[a][:,0].sum(1).mean():.0f}", "| exam", f"{A[a][:,1,2:22].mean():.2f}")
print("own - today, school lives 31-40", ci((A['own']-A['today'])[:,0,30:].mean(1)), "| exam after school", ci((A['own']-A['today'])[:,1,2:22].mean(1)))
print("small - own (refreshing alone), school 31-40", ci((A['small']-A['own'])[:,0,30:].mean(1)), "| exam", ci((A['small']-A['own'])[:,1,2:22].mean(1)))
