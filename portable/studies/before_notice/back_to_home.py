# Files of look 29 only ("as he is", 48 Bobs): how does the home rule come back into use while he is in the other house?
import json, statistics as st
from collections import Counter
W = {1: "another rule fits again", 2: "revised", 3: "a separate rule", 4: "another rule by the look of the place", 5: "in vain"}
D = {s: json.load(open(f"D:/mindlab/portable/output/before_notice/as_he_is_{s}.json")) for s in range(4288, 4336)}
how, stay, back, first = Counter(), [], 0, []
for s, d in D.items():
    if d["noticed"][0] < 0: continue
    r0, cur, t0, any_ = d["door rule"], d["door rule"], 3000, False
    ev = [e for e in d["notes"] if 3000 <= e[0] < 5000]
    for t, what, rule, place in ev:
        if what in (1, 3, 4) and rule != cur:
            if rule == r0: how[W[what]] += 1; t0 = t; any_ = True; first.append(t - 3000 - d["noticed"][0])
            elif cur == r0 and t0 > 3000: stay.append((t - t0, W[what]))
            cur = rule
    if cur == r0 and any_: stay.append((5000 - t0, "still on when the 2,000 steps end"))
    back += any_
print("Bobs in whom it comes back:", back, "of 47; returns in all:", sum(how.values()), dict(how))
x = [q[0] for q in stay]; print("a return lasts, middle", st.median(x), "steps; quarters", st.quantiles(x, n=4), "longest", max(x), "| how it ends:", dict(Counter(q[1] for q in stay)))
print("steps in all, mean a Bob:", round(sum(x) / 47), "| the share of these steps in the ten longest returns:", round(sum(sorted(x)[-10:]) / sum(x), 2)); print("first notes of one Bob", D[4288]["notes"][:6])
