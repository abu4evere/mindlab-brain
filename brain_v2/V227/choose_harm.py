"""V2-27 pilot rule (amendment A1): for each hazard, the largest H in {10, 20, 30} with TODAY's mean survival >= 0.70
and the hazard met in >= 0.50 of lives (seeds 101-104). Writes output/pilot/choice.json, or stops (back to the creator)."""
import json
from pathlib import Path

import numpy as np

O = Path(__file__).parent / "output" / "pilot"
res, choice = {}, {}
for kind, key in (("poison", "Hp"), ("trap", "Ht")):
    ok = []
    for H in (10, 20, 30):
        rows = [json.loads((O / f"{kind}_{H}_{s}.json").read_text()) for s in (101, 102, 103, 104)]
        surv, met = float(np.mean([r["survival"] for r in rows])), float(np.mean([r["met"] for r in rows]))
        res[f"{kind}_{H}"] = {"survival": surv, "met": met}
        print(f"{kind:6s} H={H:2d}: survival {surv:.3f}, met {met:.3f}")
        if surv >= 0.70 and met >= 0.50:
            ok.append(H)
    choice[key] = max(ok) if ok else None
out = {**choice, "rows": res, "pass": all(v is not None for v in choice.values())}
(O / "choice.json").write_text(json.dumps(out, indent=1))
print("choice:", choice, "| PASS" if out["pass"] else "| FAIL: back to the creator")
