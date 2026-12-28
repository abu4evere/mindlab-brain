"""Second count of look 71 with separate code: land dummies in one regression (statsmodels-free), a land-by-land slope average, and a shuffle inside each land."""
import json, glob, math, numpy as np
R="D:/mindlab/portable/output/growing_look71/price_%s/%d.json"; N=["cells","memory","speed","curious","nothing"]; first=[24,5000,1,1]
for price in ("0","0.2"):
    rows=[]
    for land in range(100,124):
        d=json.load(open(R%(price,land)))
        for x in d["lives"]:
            if x["parent"]==-1: rows.append([land]+[math.log2(v/f) for v,f in zip(x["build"],first)]+[math.log2(x["nothing"]),x["lived"],x["children"],x["burns"],x["lived"]>=d["end"]])
    A=np.array(rows,float); L=np.unique(A[:,0]); print(price,"first ones",len(A),"per land",{int((A[:,0]==l).sum()) for l in L},"still alive at the end %.1f%%"%(100*A[:,9].mean()),"middle",round(A[:,6].mean()),"median",round(np.median(A[:,6])))
    D=(A[:,:1]==L).astype(float); X=np.c_[A[:,1:6],D]
    for nm,c in (("lived",6),("children",7)):
        b=np.linalg.lstsq(X,A[:,c],rcond=None)[0][:5]
        g=np.random.default_rng(71); S=[]
        for _ in range(1500):
            y=A[:,c].copy()
            for l in L: k=np.flatnonzero(A[:,0]==l); y[k]=y[g.permutation(k)]
            S.append(np.linalg.lstsq(X,y,rcond=None)[0][:5])
        p=(np.abs(S)>=np.abs(b)).mean(0)
        print("  ",nm," ".join(f"{n} {v:+.2f} (by chance {q:.3f})" for n,v,q in zip(N,b,p)))
