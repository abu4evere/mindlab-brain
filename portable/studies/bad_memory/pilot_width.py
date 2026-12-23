"""The pilot's one rule (study_forget_danger_frozen.md): the smallest board on which he hits walls at most a quarter as often per step as in
school lives 21-40. Writes width.json (null: no board does, and OPEN is dropped)."""
import json

import numpy as np

import run_forget as F

D, width = F.OUT / "pilot", None
for w in F.WIDTHS:
    s = np.zeros((2, 2))
    for seed in F.PILOT:
        R = np.load(D / f"open{w}_{seed}.npz")["rows"]
        hit = R[np.arange(len(R)), 4 + R[:, 3].astype(int)] == 1
        for i, m in enumerate(((R[:, 0] == 0) & (R[:, 1] >= 20), R[:, 0] == 1)):
            s[i] += hit[m].sum(), m.sum()
    school, wide = 1000 * s[:, 0] / s[:, 1]
    print(f"{w} cells: wall crashes per 1,000 steps {wide:.2f}, in school lives 21-40 {school:.2f}, share {wide / school:.2f} (needs 0.25 or less)")
    if width is None and wide <= school / 4:
        width = w
(D / "width.json").write_text(json.dumps({"width": width}))
print("width:", width)
