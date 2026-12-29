# a second reading of the raw moments with other code, and three cuts asked after seeing the first table
import json, statistics as st
R=[dict(x,land=s) for s in (77,78) for x in json.load(open(f"D:/mindlab/portable/output/push/{s}.json"))]
m=lambda v: st.mean(v) if v else float("nan")
H=[x for x in R if x["what"]=="hard"]; late=[x for x in H if x["t"]>=1000]; P=[x for x in late if x["a"]==x["i"]]; G=[x for x in R if x["what"]=="good" and x["t"]>=1000]; Go=[x for x in G if x["a"]==x["i"]]
f=lambda x,k: x["says"][x["i"]][k]
print("late hard", len(late), "pushes %.1f"%(100*len(P)/len(late)), "| at a push: stopped foreseen %.3f, hunger taken %.2f"%(m([f(x,1) for x in P]), m([f(x,0) for x in P])), "| good fruit, when he goes there %.2f, all %.2f"%(m([f(x,0) for x in Go]), m([f(x,0) for x in G])))
for lo,hi in ((0,9),(10,24),(25,49),(50,99),(100,9**9)):
    q=[x for x in H if lo<=x["vain"]<=hi]; p=[x for x in q if x["a"]==x["i"]]
    print(f"vain {lo}-{hi}: expects {m([f(x,0) for x in q]):.2f}, foresees stop {m([f(x,1) for x in q]):.2f}, pushes {100*len(p)/len(q):.1f}; at a push expects {m([f(x,0) for x in p]):.2f}")
N=[x for x in R if x["what"]=="nothing" and x["t"]>=1000]; c=[sum(x["a"]==k for x in N)/len(N) for k in range(4)]
print("habit where nothing is near (left, ahead, right, pouch):", [round(100*v,1) for v in c], len(N))
w=[sum(x["i"]==k for x in late)/len(late) for k in range(3)]; print("hard fruit stands left/ahead/right", [round(100*v,1) for v in w], "-> by habit alone he would push %.1f"%(100*sum(a*b for a,b in zip(w,c))))
for k,n in enumerate(("left","ahead","right")):
    q=[x for x in late if x["i"]==k]; g=[x for x in G if x["i"]==k]
    print(f"  {n}: pushes {100*m([x['a']==k for x in q]):.1f} ({len(q)}), ordinary good fruit {100*m([x['a']==k for x in g]):.1f} ({len(g)}), habit {100*c[k]:.1f}")
for lo,hi in ((0,.2),(.2,.4),(.4,.6),(.6,.8),(.8,1.01)):
    q=[x for x in late if lo<=x["hunger"]<hi]; g=[x for x in G if lo<=x["hunger"]<hi]
    print(f"hunger {lo}-{hi}: pushes hard {100*m([x['a']==x['i'] for x in q]):.1f} ({len(q)}), goes to good fruit {100*m([x['a']==x['i'] for x in g]):.1f} ({len(g)}), expects there {m([f(x,0) for x in g]):.1f}")
print("rows of pushes on the same one: how long, share of late pushes that follow a push on the same one %.1f"%(100*m([x["again"] for x in P])))
b={}
for x in late: b.setdefault((x["land"],x["who"]),[]).append(x["a"]==x["i"])
v=sorted(100*m(q) for q in b.values() if len(q)>=30); print("one Bob to the next, push share, those with 30 or more moments:", len(v), "from %.0f to %.0f, middle %.0f"%(v[0],v[-1],st.median(v)))
