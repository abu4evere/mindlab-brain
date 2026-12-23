# AFTER THE DATA: does the same wall mean different things to different Bobs, and do their own crashes explain it?
import json, numpy as np
O="D:/mindlab/portable/output/look_inside/"
def rk(x): return np.argsort(np.argsort(x)).astype(float)
def sp(x,y):
    r=np.corrcoef(rk(x),rk(y))[0,1]; g=np.random.default_rng(0); p=np.mean([abs(np.corrcoef(rk(x),g.permutation(rk(y)))[0,1])>=abs(r)-1e-12 for _ in range(5000)]); return "rho %+.2f p %.3f"%(r,p)
for b,S in (("eyes",range(200,216)),("noeyes",range(700,716))):
    D=[json.load(open(O+f"{b}_{s}.json")) for s in S]
    a=np.array([d["reads"][-1]["act_gap"] for d in D]); p=np.array([d["reads"][-1]["drop"][-1] for d in D]); w=np.array([d["reads"][-1]["walls"] for d in D]); st=np.array([d["reads"][-1]["p_straight"] for d in D])
    print(b,"last look, by Bob: act gap",np.round(np.sort(a),2).tolist()); print("   place drop",np.round(np.sort(p),2).tolist()); print("   wall crashes so far",w.tolist(),"| Bobs who would still go straight on some walk:",int((st>0).sum()))
    print("   crashes vs act gap",sp(w,a),"| crashes vs place drop",sp(w,p))
    # within Bob, early: change per checkpoint from 0 to 10 lives
    for k in ("act_gap",):
        print("   act gap by life (median Bob):",[(r["after"],round(float(np.median([d["reads"][i][k] for d in D])),2)) for i,r in enumerate(D[0]["reads"])])
print("--- does it last? last look minus the look after life 5, and minus each Bob's look after life 3")
def ci(d): d=np.array(d,float); m=d[np.random.default_rng(0).integers(0,len(d),(10000,len(d)))].mean(1); return "%+.2f [%+.2f, %+.2f]"%(d.mean(),*np.percentile(m,[2.5,97.5]))
for b,S in (("eyes",range(200,216)),("noeyes",range(700,716))):
    D=[json.load(open(O+f"{b}_{s}.json")) for s in S]; at=[r["after"] for r in D[0]["reads"]]
    g=lambda n:np.array([d["reads"][at.index(n)]["act_gap"] for d in D]); q=lambda n:np.array([d["reads"][at.index(n)]["drop"][-1] for d in D]); L=at[-1]
    print(b,"act: last-5",ci(g(L)-g(5)),"last-3",ci(g(L)-g(3)),"| place: last-5",ci(q(L)-q(5)))
    first=[next((r["walls"] for r in d["reads"] if r["act_gap"]>2 and r["after"]>0),None) for d in D]; fl=[next((r["after"] for r in d["reads"] if r["act_gap"]>2 and r["after"]>0),None) for d in D]
    print("   first look after birth with act gap > 2: after life (median)",np.median([x for x in fl if x is not None]),"wall crashes by then (median)",np.median([x for x in first if x is not None]),"never:",sum(x is None for x in fl))
    print("   growth from birth to after life 3:",ci(g(3)-g(0)), "| at birth act gap",ci(g(0)))

print("--- with the far-wall control (control.md): the same questions asked of the wall part = at the wall minus wall far")
C = "D:/mindlab/portable/output/look_inside_control/"
for b, S in (("eyes", range(200, 216)), ("noeyes", range(700, 716))):
    D = [json.load(open(C + f"{b}_{s}.json")) for s in S]
    W = np.array([[r["act_gap"] - r["far_gap"] for r in d["reads"]] for d in D]); at = [r["after"] for r in D[0]["reads"]]
    walls = np.array([[r["walls"] for r in d["reads"]] for d in D])
    first = [next((i for i in range(1, len(at)) if w[i] > 2), None) for w in W]
    ok = [(at[i], walls[k, i]) for k, i in enumerate(first) if i is not None]
    print(b, "wall part above 2 first: median life", np.median([x for x, _ in ok]), "median crashes by then", np.median([y for _, y in ok]),
          "never", sum(i is None for i in first), "| crashes list", sorted(int(y) for _, y in ok))
    print("   last wall part: smallest %.2f, largest %.2f; crashes vs wall part" % (W[:, -1].min(), W[:, -1].max()), sp(walls[:, -1], W[:, -1]))
    print("   last minus after life 5:", ci(W[:, -1] - W[:, at.index(5)]))
