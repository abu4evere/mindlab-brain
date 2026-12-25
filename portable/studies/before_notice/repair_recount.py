# Look 29c counted a second time: raw files only, own balance, own t interval
import json, math, statistics as st
F = "D:/mindlab/portable/output/repair/"; W = {"as": "as_he_is", "put": "put_back", "as_r": "as_he_is_rests", "put_r": "put_back_rests"}; S = range(4192, 4240)
D = {k: {s: json.load(open(f"{F}{v}_{s}.json")) for s in S} for k, v in W.items()}
T = [s for s in S if all(D[k][s]["noticed"] > 0 for k in D)]
b = lambda k, s, n: 2.5 * sum((r[0] == 1) - (r[0] == 0) for r in D[k][s]["exams"][n])
def ci(x): x = list(x); m = sum(x) / len(x); e = 2.014 * st.stdev(x) / math.sqrt(len(x)); return f"{m:6.1f} [{m-e:6.1f}, {m+e:6.1f}]"
N = ["noticed", "100 later", "300 later", "1,000 later", "2,000 later"]
print(len(T), "noticed; door", ci(b("as", s, "door") for s in T))
for n in N: print(f"{n:12s}", *(f"{k} {ci(b(k, s, n) for s in T)}" for k in D), "| d", ci(b("put", s, n) - b("as", s, n) for s in T), "| d rests", ci(b("put_r", s, n) - b("as_r", s, n) for s in T))
dd = lambda a, c: [b(a, s, N[-1]) - b(c, s, N[-1]) - b(a, s, N[0]) + b(c, s, N[0]) for s in T]
print("change of d", ci(dd("put", "as")), "rests", ci(dd("put_r", "as_r")), "| as he is, end - noticing", ci(b("as", s, N[-1]) - b("as", s, N[0]) for s in T), "| put back, end - noticing", ci(b("put", s, N[-1]) - b("put", s, N[0]) for s in T))
print("\n=== looked at afterwards: who takes the home rule again while away?")
U = lambda k, s, i=-1: D[k][s]["steps with the home rule again"][i]
for k in D:
    a, c = [s for s in T if U(k, s) == 0], [s for s in T if U(k, s) > 0]
    f = lambda g, n: ci(b(k, s, n) for s in g)
    print(f"{k:6s} never again: {len(a)} Bobs, door {f(a,'door')} noticed {f(a,'noticed')} end {f(a,N[-1])} | again: {len(c)} Bobs, door {f(c,'door')} noticed {f(c,'noticed')} end {f(c,N[-1])}, door - end {ci(b(k,s,'door')-b(k,s,N[-1]) for s in c)}")
    print("        never again, door - end", ci(b(k, s, "door") - b(k, s, N[-1]) for s in a), "| noticing - end", ci(b(k, s, "noticed") - b(k, s, N[-1]) for s in a), "| again, noticing - end", ci(b(k, s, "noticed") - b(k, s, N[-1]) for s in c), "| steps again: middle", st.median(U(k, s) for s in c), "most", max(U(k, s) for s in c), "| by 100/300/1,000/2,000:", [round(sum(U(k, s, i) for s in T) / len(T)) for i in range(4)])
