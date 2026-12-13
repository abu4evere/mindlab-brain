# Blind recompute of Mind Lab V2-20 from raw test files only (frozen plan questions.md).
import json, os, math
import numpy as np
BASE = r"D:\mindlab\brain_v2\V220\output\test"
CONDS = ["LONG", "THREE", "SPARSE", "SHORT", "SHORT-AO", "SHORT-WO"]
ARMS = ["FROZEN", "RULE", "FREE", "ANTIC2", "ANTIC2R"]
SEEDS = list(range(1, 17))
B = 10000
rng = np.random.default_rng(777220)

def load(c, a, s):
    lives = {}
    with open(os.path.join(BASE, f"{c}_{a}_{s}.jsonl"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line: continue
            d = json.loads(line)
            lives[d["land"]] = d  # keep last if repeated
    return list(lives.values())

def nanmean(xs):
    xs = [x for x in xs if x is not None]
    return float(np.mean(xs)) if xs else float("nan")

D = {}
for c in CONDS:
    for a in ARMS:
        for s in SEEDS:
            L = load(c, a, s)
            onset = [e for d in L for e in d.get("onsetE", [])]
            aut = [e for d in L for e in d.get("aut_endE", [])]
            r = dict(n=len(L),
                     onset=nanmean(onset), n_onset=len(onset),
                     aut=nanmean(aut), n_aut=len(aut),
                     plw=nanmean([d["past_last_winter"] for d in L]),
                     life=nanmean([d["lifespan"] for d in L]),
                     surv=nanmean([d["survived"] for d in L]),
                     wr=nanmean([d["winters_reached"] for d in L]),
                     calm=nanmean([d.get("calmE") for d in L]),
                     warn=nanmean([d.get("warnE") for d in L]))
            for k in (1, 2, 3):
                r[f"on{k}"] = nanmean([d["onsetE"][k-1] for d in L if len(d.get("onsetE", [])) >= k])
            for ph in ("late", "early", "calm", "winter", "other"):
                r["h_" + ph] = nanmean([(d.get("h_by_phase") or {}).get(ph) for d in L])
            D[(c, a, s)] = r

out = []
def P(*x):
    s = " ".join(str(v) for v in x); print(s); out.append(s)

P("lives per file:", sorted(set(D[k]["n"] for k in D)))

def vec(c, a, m):
    return np.array([D[(c, a, s)][m] for s in SEEDS], float)

def boot(diff):
    diff = np.asarray(diff, float)
    ok = ~np.isnan(diff); d = diff[ok]; n = len(d)
    idx = rng.integers(0, n, size=(B, n))
    bm = d[idx].mean(axis=1)
    lo, hi = np.percentile(bm, [2.5, 97.5])
    return d.mean(), lo, hi, int((d > 0).sum()), int((d < 0).sum()), int((d == 0).sum()), n

def fmt(r):
    m, lo, hi, p, q, z, n = r
    return f"{m:+9.3f} [{lo:+9.3f}, {hi:+9.3f}]  +{p}/-{q}/={z} (n={n}) {'PASS' if lo > 0 else 'fail'}"

def test(c, a, b, m):
    return boot(vec(c, a, m) - vec(c, b, m))

P("\n== 1-2. P1/P2/P3 and HOLDS ==")
for arm in ("ANTIC2R", "ANTIC2"):
    fails = []
    for c in ("LONG", "THREE", "SPARSE", "SHORT"):
        r1 = test(c, arm, "FROZEN", "onset"); r2 = test(c, arm, "FREE", "onset"); r3 = test(c, arm, "FROZEN", "plw")
        P(f"{arm} {c:6s} P1 onset vs FROZEN: {fmt(r1)}")
        P(f"{arm} {c:6s} P2 onset vs FREE  : {fmt(r2)}")
        P(f"{arm} {c:6s} P3 plw   vs FROZEN: {fmt(r3)}")
        if c != "SHORT":
            for nm, r in (("P1", r1), ("P2", r2), ("P3", r3)):
                if not r[1] > 0: fails.append(f"{nm}-{c}")
    P(f"{arm} HOLDS = {not fails}; failing: {fails}")

P("\n== 3. SHORT probes ==")
for arm in ("ANTIC2", "ANTIC2R"):
    ao = vec("SHORT-AO", arm, "aut") - vec("SHORT-AO", "FROZEN", "aut")
    wo = vec("SHORT-WO", arm, "onset") - vec("SHORT-WO", "FROZEN", "onset")
    rao, rwo, rd = boot(ao), boot(wo), boot(ao - wo)
    P(f"{arm} AO gain (aut-end E, SHORT-AO): {fmt(rao)}")
    P(f"{arm} WO gain (onset E, SHORT-WO)  : {fmt(rwo)}")
    P(f"{arm} AO - WO                      : {fmt(rd)}")
    P(f"{arm} anticipation = {rao[1] > 0 and rd[1] > 0}")
P("SHORT warning: h late / h early / h calm / warnE / calmE, per arm (mean over seeds)")
for arm in ("FROZEN", "RULE", "FREE", "ANTIC2", "ANTIC2R"):
    P(f"  {arm:8s} h_late={np.nanmean(vec('SHORT',arm,'h_late')):.4f} h_early={np.nanmean(vec('SHORT',arm,'h_early')):.4f} "
      f"h_calm={np.nanmean(vec('SHORT',arm,'h_calm')):.4f} warnE={np.nanmean(vec('SHORT',arm,'warn')):.2f} calmE={np.nanmean(vec('SHORT',arm,'calm')):.2f}")
for arm in ("ANTIC2", "ANTIC2R"):
    P(f"  {arm} SHORT warnE vs FROZEN: {fmt(test('SHORT', arm, 'FROZEN', 'warn'))}")

P("\n== 4. calmE arm - FROZEN ==")
for arm in ("ANTIC2", "ANTIC2R"):
    for c in ("LONG", "THREE", "SPARSE", "SHORT"):
        P(f"{arm} {c:6s} calmE: {fmt(test(c, arm, 'FROZEN', 'calm'))}")

P("\n== 5. share of written rule's gain closed: mean(ANTIC2R-FREE)/mean(RULE-FREE) ==")
for arm in ("ANTIC2R", "ANTIC2"):
    for c in ("LONG", "THREE", "SPARSE", "SHORT"):
        for m in ("onset", "plw"):
            num = np.nanmean(vec(c, arm, m) - vec(c, "FREE", m)); den = np.nanmean(vec(c, "RULE", m) - vec(c, "FREE", m))
            P(f"{arm} {c:6s} {m:5s}: num={num:+.4f} den={den:+.4f} share={num/den:+.3f}")

P("\n== 6. THREE ==")
for a in ARMS:
    P(f"THREE winters reached mean {a:8s}: {np.nanmean(vec('THREE', a, 'wr')):.4f}")
for k in (1, 2, 3):
    P(f"THREE ANTIC2R-FROZEN onset winter {k}: {fmt(test('THREE', 'ANTIC2R', 'FROZEN', f'on{k}'))}")
for k in (1, 2, 3):
    P(f"THREE ANTIC2-FROZEN  onset winter {k}: {fmt(test('THREE', 'ANTIC2', 'FROZEN', f'on{k}'))}")

P("\n== 7. past_last_winter vs FREE ==")
for arm in ("ANTIC2R", "ANTIC2"):
    for c in ("LONG", "THREE", "SPARSE", "SHORT"):
        P(f"{arm} {c:6s} plw vs FREE: {fmt(test(c, arm, 'FREE', 'plw'))}")

P("\n== h late vs calm (ANTIC arms), per condition ==")
for arm in ("ANTIC2", "ANTIC2R"):
    for c in ("LONG", "THREE", "SPARSE", "SHORT"):
        P(f"{arm} {c:6s} h_late - h_calm: {fmt(boot(vec(c, arm, 'h_late') - vec(c, arm, 'h_calm')))}")

P("\n== 8. plain means over seeds ==")
P(f"{'cond':9s} {'arm':8s} {'onsetE':>8s} {'plw':>7s} {'lifespan':>9s} {'autE':>8s} {'calmE':>8s} {'survived':>8s} {'n_onset':>8s}")
for c in CONDS:
    for a in ARMS:
        P(f"{c:9s} {a:8s} {np.nanmean(vec(c,a,'onset')):8.2f} {np.nanmean(vec(c,a,'plw')):7.4f} {np.nanmean(vec(c,a,'life')):9.1f} "
          f"{np.nanmean(vec(c,a,'aut')):8.2f} {np.nanmean(vec(c,a,'calm')):8.2f} {np.nanmean(vec(c,a,'surv')):8.4f} {int(vec(c,a,'n_onset').sum()):8d}")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "recompute_v220_output.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
