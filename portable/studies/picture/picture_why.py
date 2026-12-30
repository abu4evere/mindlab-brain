"""After the fact, only a look (a hint): when in life does the copy eat more, and when does he die?   python picture_why.py"""
import json
import numpy as np
from picture import file

S, E = range(950, 998), (0, 100, 250, 500, 1_000, 2_000, 4_000, 8_000)
for a in ("own", "adds", "raw", "nose", "dice", "random"):
    F = [[x for x in json.loads(file(a, s).read_text())["lives"] if x["parent"] < 0] for s in S]
    al, row = [x for l in F for x in l], []
    for lo, hi in zip(E, E[1:]):
        lived = sum(min(x["lived"], hi) - lo for x in al if x["lived"] > lo)
        row.append(f"{1000 * sum(lo < t <= hi for x in al for t in x['meals'] + x['caught']) / lived:5.1f} ({sum(lo < x['lived'] <= hi and bool(x['why']) for x in al):3d})")
    print(f"{a:7s} meals in 1,000 steps lived (and died) in the ages " + "  ".join(f"{lo}-{hi}: {r}" for lo, hi, r in zip(E, E[1:], row)))
    why = {}
    for x in al:
        why[x["why"]] = why.get(x["why"], 0) + 1
    print("        ended by", why)
