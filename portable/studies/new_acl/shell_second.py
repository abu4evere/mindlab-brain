"""Second count of the hard fruit (new_acl_v1.md), written before anybody read a result. Plain Python, own dice, sums over lands and then rates, 99 of 100."""
import json, os, random, sys
B = "D:/mindlab/portable/output/shell/"
ARMS = ("strength", "closed", "random", "newborn")
def land(arm, s):
    r = json.load(open(f"{B}{arm}/{s}.json")); c = {k: 0 for k in ("ea", "eap", "ew", "ewp", "la", "lap", "lw", "lwp", "tog", "one", "self", "steps", "kids", "pieces")}
    for ages in r["tally"].values():
        for i, ((ma, pa), (mw, pw)) in enumerate(ages):
            p = "e" if i == 0 else "l"
            c[p + "a"] += ma; c[p + "ap"] += pa; c[p + "w"] += mw; c[p + "wp"] += pw
    for _, who in r["burst"]: c["tog" if len(who) >= 2 else "one" if who else "self"] += 1
    for x in r["lives"]: c["steps"] += x["lived"]; c["kids"] += x["children"]
    c["pieces"] = sum(r["pieces"].values()); f = [x["lived"] for x in r["lives"] if x["parent"] < 0]; c["first"] = sum(f) / len(f); c["limit"] = int(r["full"] > 0); return c
def rates(cs):
    t = {k: sum(c[k] for c in cs) for k in cs[0]}; pc = lambda a, b: 100 * a / max(1, b)
    e, l = pc(t["ewp"], t["ew"]) - pc(t["eap"], t["ea"]), pc(t["lwp"], t["lw"]) - pc(t["lap"], t["la"])
    return dict(beside=1000 * (t["ea"] + t["ew"] + t["la"] + t["lw"]) / t["steps"], early_alone=pc(t["eap"], t["ea"]), early_with=pc(t["ewp"], t["ew"]), late_alone=pc(t["lap"], t["la"]), late_with=pc(t["lwp"], t["lw"]), early_diff=e, late_diff=l, late_minus_early=l - e,
                together_land=t["tog"] / len(cs), one_land=t["one"] / len(cs), self_land=t["self"] / len(cs), together_rate=1000 * t["tog"] / max(1, t["ew"] + t["lw"]), pieces=1000 * t["pieces"] / t["steps"], children=1000 * t["kids"] / t["steps"], firsts=t["first"] / len(cs))
def main(a, b):
    S = [s for s in range(a, b) if all(os.path.exists(f"{B}{x}/{s}.json") for x in ARMS)]
    L = {x: [land(x, s) for s in S] for x in ARMS}; R = {x: rates(L[x]) for x in ARMS}; rng = random.Random(11)
    throws = [[rng.randrange(len(S)) for _ in S] for _ in range(6000)]
    T = {x: [rates([L[x][i] for i in q]) for q in throws] for x in ARMS}
    def ci(v): v = sorted(v); return v[int(.005 * len(v))], v[int(.995 * len(v)) - 1]
    out = dict(lands=len(S), late_with={x: sum(c["lw"] for c in L[x]) for x in ARMS}, limit={x: sum(c["limit"] for c in L[x]) for x in ARMS}, means=R)
    for o in ("closed", "random"):
        out["minus " + o] = {k: (R["strength"][k] - R[o][k], *ci([p[k] - q[k] for p, q in zip(T["strength"], T[o])])) for k in R[o]}
    out["late minus early"] = (R["strength"]["late_minus_early"], *ci([p["late_minus_early"] for p in T["strength"]]))
    c = lambda d, k: d[k][1] > 0
    mc, mr = out["minus closed"], out["minus random"]
    out["WORDS"] = {"readable": len(S) >= 20 and max(out["limit"].values()) <= 3, "enough moments": min(out["late_with"]["strength"], out["late_with"]["closed"]) >= 300, "learned to use the other one": c(mc, "late_diff") and out["late minus early"][1] > 0,
                    "open more together": c(mr, "together_rate"), "go to the trees": c(mr, "beside"), "it pays": c(mc, "children") or c(mc, "firsts")}
    return out
if __name__ == "__main__":
    o = main(int(sys.argv[1]), int(sys.argv[2]))
    for k, v in o.items():
        if isinstance(v, dict) and k not in ("late_with", "limit", "WORDS"):
            print("==", k)
            for n, w in v.items(): print(f"  {n:18s}", "  ".join(f"{a} {b:.2f}" for a, b in w.items()) if isinstance(w, dict) else "%+.2f [%+.2f, %+.2f]" % w)
        else: print(k, v)
