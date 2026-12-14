"""V2-24 pilot choice (amendment A1's rule, written before the pilot finished): the (lr, entropy) pair with the highest
mean fresh-land home survival over pilot seeds 101-104; pairs within 0.02 of the best count as ties, broken by the lower
learning rate, then the lower entropy weight.  python choose_pilot.py -> output/pilot/choice.json"""
import json
from collections import defaultdict
from pathlib import Path

D = Path(__file__).parent / "output" / "pilot"
rows = [json.loads(x) for x in (D / "pilot.jsonl").read_text().splitlines() if x.strip()]
by = defaultdict(dict)
for r in rows:
    by[(r["lr"], r["ent"])][r["seed"]] = r
table = {k: {"survival": sum(v[s]["home_survival"] for s in v) / len(v), "meanE": sum(v[s]["meanE"] for s in v) / len(v),
             "n": len(v)} for k, v in by.items()}
assert len(table) == 4 and all(t["n"] == 4 for t in table.values()), {k: t["n"] for k, t in table.items()}
best = max(t["survival"] for t in table.values())
ties = sorted(k for k, t in table.items() if t["survival"] >= best - 0.02)
lr, ent = ties[0]
out = {"lr": lr, "ent": ent, "table": {f"lr {k[0]} ent {k[1]}": t for k, t in sorted(table.items())},
       "rule": "highest mean home survival; ties within 0.02 -> lower lr, then lower entropy"}
(D / "choice.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
