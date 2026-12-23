"""The far-wall control for the act (control.md). The same exact reruns; read-only.

  python portable/studies/look_inside/control.py --body eyes --seeds 200 201
  python portable/studies/look_inside/control.py --read
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import look_inside as L  # noqa: E402

FIRST = L.OUT
L.OUT = L.DATA / "look_inside_control"


def probe(agent, body, walks):
    cfg, b = agent.cfg, agent._bundles[agent._attached_id]
    mv, emb, out = L._ModelView(agent.model, b.head), b.adapter.act_emb, []
    for obs in walks:
        rec = {}
        for name in ("wall", "far"):
            h, prev_a, prev_n = agent.h.copy(), None, None
            for o in obs:
                s, n = (o.senses if name == "wall" else obs[0].senses), np.asarray(o.needs, float)
                h = agent.encoder.peek(b.adapter, s, prev_a, np.zeros(1) if prev_n is None else n - prev_n, h)
                prev_a, prev_n = 1, n
            sc, dn = [], []
            for a in range(3):
                z1, d = mv.predict(h, emb[a])
                n1 = np.clip(n + d, 0, 1)
                sc.append(cfg.reward_scale * (L.felt(n) - L.felt(n1)) + cfg.gamma * agent.value.v(z1))
                dn.append(float(d[0]))
            ch, _ = L.plan(h, 3, emb, mv, agent.value, n, lambda a: 0.0, cfg, np.random.default_rng(0))
            rec[name] = [float(max(sc[0], sc[2]) - sc[1]), dn[1], float(ch == 1)]
        out.append([rec["wall"], rec["far"]])
    m = np.mean(out, 0)
    return {"act_gap": float(m[0, 0]), "dn_straight": float(m[0, 1]), "p_straight": float(m[0, 2]),
            "far_gap": float(m[1, 0]), "far_dn_straight": float(m[1, 1]), "far_p_straight": float(m[1, 2])}


def ci(d):
    d = np.asarray(d, float)
    m = d[np.random.default_rng(0).integers(0, len(d), (10_000, len(d)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return "%+.2f [%+.2f, %+.2f]" % (d.mean(), lo, hi), lo > 0


def read():
    for body, seeds in (("eyes", range(200, 216)), ("noeyes", range(700, 716))):
        D = [json.loads((L.OUT / f"{body}_{s}.json").read_text("utf-8")) for s in seeds]
        F = [json.loads((FIRST / f"{body}_{s}.json").read_text("utf-8")) for s in seeds]
        same = all(d["match"] and all(abs(x["act_gap"] - y["act_gap"]) < 1e-9 and x["after"] == y["after"]
                                      for x, y in zip(d["reads"], f["reads"], strict=True)) for d, f in zip(D, F))
        print(f"\n== {body}: {len(D)} files, equal to the saved runs and to the first look: {same}")
        G = {k: np.array([[r[k] for r in d["reads"]] for d in D]) for k in D[0]["reads"][0]}
        part = G["act_gap"] - G["far_gap"]
        print(" after | at the wall | wall far | wall part | straight at the wall | straight when far | hunger guess, far")
        for i, r in enumerate(D[0]["reads"]):
            print("  %4d | %+11.2f | %+8.2f | %+9.2f | %20.2f | %17.2f | %+.3f" % (
                r["after"], G["act_gap"][:, i].mean(), G["far_gap"][:, i].mean(), part[:, i].mean(),
                G["p_straight"][:, i].mean(), G["far_p_straight"][:, i].mean(), G["far_dn_straight"][:, i].mean()))
        (a, y1), (g, y2) = ci(part[:, -1]), ci(part[:, -1] - part[:, 0])
        print(" WALL PART last", a, "| growth since birth", g, "->", "the wall itself" if y1 and y2 else "WITHDRAWN")
        print(" far gap, last", ci(G["far_gap"][:, -1])[0], "| goes straight when far minus at the wall, last",
              ci(G["far_p_straight"][:, -1] - G["p_straight"][:, -1])[0])
        print(" wall part by Bob, last:", np.round(np.sort(part[:, -1]), 2).tolist())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--body", choices=("eyes", "noeyes"))
    ap.add_argument("--seeds", type=int, nargs="+", default=[])
    ap.add_argument("--read", action="store_true")
    ap.add_argument("--lives", type=int)
    a = ap.parse_args()
    if a.read:
        read()
    else:
        L.probe = probe
        for s in a.seeds:
            L.run(a.body, s, a.lives or (40 if a.body == "eyes" else 60))
