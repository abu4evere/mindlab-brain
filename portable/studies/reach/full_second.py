import json, random, statistics as st
B="../../output/full/"
R={w:{s:json.load(open(f"{B}{w}/{s}.json"))["windows"] for s in range(780,792)} for w in ("learns","newborn","random")}
rng=random.Random(5)
def ci(v):
    m=sorted(st.mean(rng.choices(v,k=len(v))) for _ in range(8000)); return f"{st.mean(v):+6.2f} [{m[40]:+.2f}, {m[7959]:+.2f}]{'*' if m[40]*m[7959]>0 else ' '} n={len(v)}"
W={"curiosity decides":lambda w:100*w["curious"]/15,"new ground":lambda w:100*w["new"]/15,"far":lambda w:w["far"],"takes":lambda w:100*w["take"]/15,"buries":lambda w:100*w["bury"]/15,"digs":lambda w:100*w["dig"]/15,"eats good":lambda w:100*w["good"]/15,"eats bad":lambda w:100*w["bad"]/15,"pushes":lambda w:100*w["stopped"]/15,"straight":lambda w:100*w["moves"][1]/15,"4th move":lambda w:100*w["moves"][3]/15,"closer":lambda w:100*(w["near"][0]-w["near"][1])/15 if None not in w["near"] else None}
def pick(who,s,full): return [w for w in R[who][s] if (who!="learns" or w["t"]>=1000) and (w["left"]==0 if full else w["left"]>=.3)]
mean=lambda q,f: st.mean([x for x in map(f,q) if x is not None])
print("over all lands with 5 or more of both sorts, each kind of Bob by itself; then learns - random in the same lands")
for n,f in W.items():
    d={}
    for who in ("learns","random"):
        d[who]={s:mean(pick(who,s,1),f)-mean(pick(who,s,0),f) for s in range(780,792) if min(len(pick(who,s,1)),len(pick(who,s,0)))>=5}
    both=[s for s in d["learns"] if s in d["random"]]
    lev=[mean(pick("learns",s,1),f) for s in d["learns"]],[mean(pick("learns",s,0),f) for s in d["learns"]]
    # the same Bobs: 3 or more of both sorts
    same=[]
    for s in range(780,792):
        by={}
        for full in (0,1):
            for w in pick("learns",s,full): by.setdefault(w["who"],([],[]))[full].append(w)
        v=[mean(b[1],f)-mean(b[0],f) for b in by.values() if len(b[0])>=3 and len(b[1])>=3 and (n!="closer" or all(any(None not in w["near"] for w in q) for q in b))]
        if v: same.append((st.mean(v),len(v)))
    print(f"{n:18s} full {st.mean(lev[0]):6.2f} hungry {st.mean(lev[1]):6.2f} | learns {ci(list(d['learns'].values()))} | same Bobs {ci([a for a,_ in same])} ({sum(b for _,b in same)} Bobs) | minus random {ci([d['learns'][s]-d['random'][s] for s in both])}")
def own(sets,vec):
    P={}
    for k,(A,B_) in sets.items(): P[k]=[ [st.mean(c) for c in zip(*map(vec,q))] for q in (A,B_)]
    if len(P)<3: return None
    sd=[st.pstdev([p[0][i] for p in P.values()])+1e-9 for i in range(len(next(iter(P.values()))[0]))]
    D=lambda a,b: sum(((x-y)/s)**2 for x,y,s in zip(a,b,sd))
    return st.mean(100*st.mean([D(P[k][0],P[j][1])>D(P[k][0],P[k][1]) for j in P if j!=k]) for k in P)
moves=lambda w:[m/15 for m in w["moves"]]
allv=lambda w:moves(w)+[w["new"]/15,w["far"]/15]
for who in ("learns","newborn","random"):
    for name,sel in (("full, split in two",lambda s:(pick(who,s,1),None)),("all windows, split in two",lambda s:([w for w in R[who][s] if who!="learns" or w["t"]>=1000],None)),("full against his own hungry",lambda s:(pick(who,s,1),pick(who,s,0)))):
        for vn,vec in (("moves, new ground, far",allv),("moves only",moves)):
            out=[];N=0
            for s in range(780,792):
                a,b=sel(s); by={}
                for w in a: by.setdefault(w["who"],[]).append(w)
                if b is None: S={k:(q[::2],q[1::2]) for k,q in by.items() if len(q)>=6}
                else:
                    hb={}
                    for w in b: hb.setdefault(w["who"],[]).append(w)
                    S={k:(q,hb[k]) for k,q in by.items() if len(q)>=3 and len(hb.get(k,[]))>=3}
                o=own(S,vec)
                if o is not None: out.append(o); N+=len(S)
            print(f"own way, {who:8s} {name:28s} {vn:24s}", ci(out) if len(out)>1 else "too few", N,"Bobs")
