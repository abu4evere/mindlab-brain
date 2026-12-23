"""Checks made after the data (findings.md, "After the data"): the old food button, and SAME against random on its own lands."""
import json, sys, numpy as np
sys.path.insert(0,"D:/mindlab")
from portable.worlds.buttons import ButtonWorld
from portable import checks
P="D:/mindlab/portable/output/curiosity_v12_check/"; Q="D:/mindlab/portable/output/button_random/"
def ci(d): d=np.array(d,float); m=d[np.random.default_rng(0).integers(0,len(d),(10000,len(d)))].mean(1); return "%+.3f [%+.3f, %+.3f]"%(d.mean(),*np.percentile(m,[2.5,97.5]))
# 1. does he cling to last life's food button? (32 seeds, lives 2-5, v11-real; random presses beside)
for arm in ("v11-real","v11-sham"):
    old=[];new=[];od=[];os_=[]
    for s in range(400,432):
        d=json.load(open(P+f"{arm}_{s}.json")); c={k:i for i,k in enumerate(d["cols"])}
        L=[[] for _ in range(5)]
        for r in d["rows"]: L[r[0]].append(r)
        F=[next((r[c["a"]] for r in R if r[c["role"]]=="feeder"),None) for R in L]
        o1=[];n1=[]
        for k in range(1,5):
            w=ButtonWorld(); w.reset(checks._life_seed(s,k)); w0=ButtonWorld(); w0.reset(checks._life_seed(s,k-1))
            f0,f1=w0.roles.index("feeder"),w.roles.index("feeder")
            if f0==f1: continue
            a=np.array([r[c["a"]] for r in L[k][:210]]); o1.append((a==f0).mean()); n1.append((a==f1).mean())
            (os_ if d["lives"][k]["survived"] else od).append((a==f0).mean())
        if o1: old.append(np.mean(o1)); new.append(np.mean(n1))
    print(arm,"first 210 presses after the buttons change: on LAST life's food button %.2f, on the NEW food button %.2f (chance 0.20)"%(np.mean(old),np.mean(new)),"old-new",ci(np.array(old)-np.array(new)),"| old button share: died %.2f (n=%d) survived %.2f (n=%d)"%(np.mean(od) if od else -1,len(od),np.mean(os_),len(os_)))
# 2. SAME: lives 1..5 and random presses on that very land
S=[json.load(open(Q+f"same_{s}.json"))["lives"] for s in range(400,416)]
print("SAME, life 1..5: survived",[round(np.mean([L[k]["survived"] for L in S]),2) for k in range(5)],"meals/1000",[round(np.mean([1000*L[k]["meals"]/L[k]["steps"] for L in S]),0) for k in range(5)],"felt",[round(np.mean([L[k]["felt_mean"] for L in S]),3) for k in range(5)])
R=[];FE=[]
for s in range(400,416):
    r=np.random.default_rng([s,5]); m=0;n=0;fe=0
    for k in range(3):
        w=ButtonWorld(); o=w.reset(checks._life_seed(s,0))
        for a in r.integers(0,5,3000):
            h=o.needs[0]; o=w.step(int(a)); m+=o.needs[0]<h-1e-12; n+=1; fe+=o.needs[0]**2
            if o.done: break
    R.append(1000*m/n); FE.append(fe/n)
late=np.array([np.mean([1000*L[k]["meals"]/L[k]["steps"] for k in (3,4)]) for L in S])
print("random on the same lands: meals/1000 %.1f felt %.4f"%(np.mean(R),np.mean(FE)),"| SAME lives 4-5 minus random, meals/1000",ci(late-np.array(R)))
