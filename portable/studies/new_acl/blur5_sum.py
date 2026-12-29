import glob, json, sys
import numpy as np
L = [json.load(open(f))["lives"] for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]
for age in ("500", "1000", "2000"):
    G = [[x["asked"][age] for x in l if x["asked"].get(age)] for l in L]
    al = [g for l in G for g in l]
    print(f"\nage {age}: {len(al)} Bobs; of 100 times: fruit 3, fruit 5, animal 3, animal 5, nothing 3, nothing 5")
    for w in al[0]:
        d = [np.mean([g[w][1] - g["own"][1] for g in l]) * 20 for l in G if l]
        print(f"  {w:16s}" + " ".join(f"{x:5.0f}" for x in np.mean([g[w] for g in al], 0) * 20) + f"    fruit 5 against own {np.mean(d):+.0f} +- {np.std(d) / len(d) ** .5:.0f}")
