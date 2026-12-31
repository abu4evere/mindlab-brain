"""Blind second count for v26 (design/memory_outside_v26.md). Independent of shared_bank_v26.py.
  python shared_bank_v26_second.py cifar <output_root> <''|self|blind>
  python shared_bank_v26_second.py insects <output_dir> <csv_path>
"""
import json
import sys
from pathlib import Path
import numpy as np

PLAN = {"turned": "HAHAHA", "many": "HABHCABCHA"}
SEEDS_CIFAR = list(range(750, 758))
SEEDS_INSECTS = list(range(1500, 1508))
CIFAR_WAYS = ("long", "recent_best", "together", "bank_v21", "shared_compact_f", "shared_lora_f", "shared_lora_r")
INSECTS_WAYS = ("long", "plain", "recent", "bank_v21", "shared_compact_f", "shared_compact_r", "shared_lora_f")
LOOK = 10
START = 2000
TURN = 26568
BLOCK = 2000
BOOT = np.random.default_rng(20261231)


def ci99(d, axis=0):
    n = d.shape[axis]
    idx = BOOT.integers(0, n, (10_000, n))
    if axis == 0:
        s = d[idx].mean(1)
    else:
        s = d[:, idx].mean(2).mean(0)
    lo, hi = np.percentile(s, [0.5, 99.5])
    return float(d.mean()), float(lo), float(hi)


def lb95_one_sided(d):
    idx = BOOT.integers(0, len(d), (10_000, len(d)))
    s = d[idx].mean(1)
    return float(d.mean()), float(np.percentile(s, 5.0))


def cifar_metrics(j, world):
    r = np.asarray(j["right"], float)
    e = [0] + [v // LOOK for v in j["ends"]]
    plan = PLAN[world]
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    whole = float(r[e[1]:].mean())
    back = float(np.mean([r[e[p] + 1:e[p] + 11].mean() for p in known]))
    b30 = float(np.mean([r[e[p] + 1:e[p] + 4].mean() for p in known]))
    new = float(np.mean([r[e[p] + 1:e[p] + 11].mean() for p in fresh]))
    end_s = float(np.mean([r[e[p + 1] - 10:e[p + 1]].mean() for p in range(1, len(plan))]))
    return np.array([whole, back, b30, new, end_s])


def check_cifar(root, eye_dir):
    tag = "named" if eye_dir == "" else eye_dir
    sub = "outside_cifar" if eye_dir == "" else f"outside_cifar_{eye_dir}"
    res_by_world = {}
    dnll_by_world = {}
    pct_by_way = {}
    for world in ("turned", "many"):
        print(f"\n=== SECOND COUNT v26: {tag} | {world} ===")
        M = {}
        dnll_by_world[world] = {}
        for way in CIFAR_WAYS:
            arr, proms, secs, nlls, cpcts, dnlls, tsteps = [], [], [], [], [], [], []
            for s in SEEDS_CIFAR:
                j = json.loads((Path(root) / sub / world / way / f"{s}.json").read_text())
                arr.append(cifar_metrics(j, world))
                proms.append(len(j.get("promotions", j.get("caught", []))))
                secs.append(j.get("sec", 0.0))
                nlls.append(j.get("preq_nll", 0.0))
                cpcts.append(j.get("ctx_pct", 100.0))
                dnlls.append(j.get("max_audit_dnll", 0.0))
                tsteps.append(j.get("trunk_steps", 0))
            M[way] = np.array(arr)
            dnll_by_world[world][way] = float(np.max(dnlls))
            pct_by_way[way] = float(np.mean(cpcts))
            v = M[way].mean(0)
            print(
                f"  {way:18s}: whole {v[0]:5.2f}  back {v[1]:5.2f}  b30 {v[2]:5.2f}  new {v[3]:5.2f}  "
                f"nll {np.mean(nlls):.4f}  ctx% {np.mean(cpcts):5.2f}  dnll {np.max(dnlls):.4f}  ts {np.mean(tsteps):4.1f}  prom {np.mean(proms):4.1f}  sec {np.mean(secs):5.1f}"
            )
        res_by_world[world] = M
        for sw in ("shared_compact_f", "shared_lora_f", "shared_lora_r"):
            nis = []
            for idx, lbl, thr in ((0, "whole", -1.0), (1, "back", -1.0), (3, "new", -2.0)):
                m, lb = lb95_one_sided(M[sw][:, idx] - M["bank_v21"][:, idx])
                nis.append(f"{lbl} {m:+5.2f} lb95={lb:+5.2f} {'NI_PASS' if lb >= thr else 'NI_FAIL'}")
            print(f"    {sw:17s} - bank_v21: " + " | ".join(nis))
            for rv in ("long", "recent_best", "together"):
                ps = []
                for idx, lbl in ((0, "whole"), (1, "back"), (3, "new")):
                    m, lo, hi = ci99(M[sw][:, idx] - M[rv][:, idx])
                    st = "CLEAR" if lo > 0 else "WORSE" if hi < 0 else "open"
                    ps.append(f"{lbl} {m:+5.2f}[{lo:+5.2f},{hi:+5.2f}]{st}")
                print(f"    {sw:17s} - {rv:12s}: " + " | ".join(ps))
        ml, lo, hi = ci99(M["shared_lora_r"][:, 0] - M["shared_lora_f"][:, 0])
        st = "CLEAR" if lo > 0 else "WORSE" if hi < 0 else "open"
        print(f"    shared_lora_r - shared_lora_f (whole): {ml:+5.2f}[{lo:+5.2f},{hi:+5.2f}]{st}")

    c_gt = lambda sw, rv, w, idx: ci99(res_by_world[w][sw][:, idx] - res_by_world[w][rv][:, idx])[1] > 0
    c_nw = lambda sw, rv, w, idx: ci99(res_by_world[w][sw][:, idx] - res_by_world[w][rv][:, idx])[2] >= 0
    ni_ok = lambda sw, w, idx, thr: lb95_one_sided(res_by_world[w][sw][:, idx] - res_by_world[w]["bank_v21"][:, idx])[1] >= thr

    line1_arms = []
    line2_arms = []
    for sw in ("shared_compact_f", "shared_lora_f", "shared_lora_r"):
        ok1 = (pct_by_way[sw] < 15.0) and all(
            ni_ok(sw, w, 0, -1.0) and ni_ok(sw, w, 1, -1.0) and ni_ok(sw, w, 3, -2.0)
            for w in ("turned", "many")
        )
        ok2 = ok1 and all(
            all(c_gt(sw, "long", w, idx) for idx in (0, 1, 3))
            and all(c_gt(sw, "recent_best", w, idx) for idx in (0, 1)) and c_nw(sw, "recent_best", w, 3)
            and all(c_gt(sw, "together", w, idx) for idx in (0, 1)) and c_nw(sw, "together", w, 3)
            for w in ("turned", "many")
        )
        if ok1:
            line1_arms.append(sw)
        if ok2:
            line2_arms.append(sw)

    print(f"Line 1 (<15% Noninferiority vs bank_v21 on {tag}): {bool(line1_arms)} ({line1_arms})")
    print(f"Line 2 (<15% Beats long/recent_best/together on {tag}): {bool(line2_arms)} ({line2_arms})")
    r_vs_f = {w: ci99(res_by_world[w]["shared_lora_r"][:, 0] - res_by_world[w]["shared_lora_f"][:, 0]) for w in ("turned", "many")}
    max_dn = max(dnll_by_world[w]["shared_lora_r"] for w in ("turned", "many"))
    print(f"Rehearsed vs Frozen ({tag}): turned={r_vs_f['turned'][0]:+.2f}[{r_vs_f['turned'][1]:+.2f},{r_vs_f['turned'][2]:+.2f}], many={r_vs_f['many'][0]:+.2f}[{r_vs_f['many'][1]:+.2f},{r_vs_f['many'][2]:+.2f}], max_audit_dnll={max_dn:.4f}")


def check_insects(out_dir, csv_path):
    y = np.unique(np.loadtxt(csv_path, delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(Path(out_dir) / w / f"{s}.npz")["right"] for s in SEEDS_INSECTS]) * 100.0 for w in INSECTS_WAYS}
    S = {w: round(float(np.mean([float(np.load(Path(out_dir) / w / f"{s}.npz")["sec"]) for s in SEEDS_INSECTS])), 1) for w in INSECTS_WAYS}
    CP = {w: round(float(np.mean([float(np.load(Path(out_dir) / w / f"{s}.npz")["ctx_pct"]) for s in SEEDS_INSECTS])), 2) for w in INSECTS_WAYS}
    DN = {w: round(float(np.max([float(np.load(Path(out_dir) / w / f"{s}.npz")["max_audit_dnll"]) for s in SEEDS_INSECTS])), 4) for w in INSECTS_WAYS}
    print(f"\nMean sec: {S} | ctx_pct%: {CP} | max_audit_dnll: {DN}")
    at = np.arange(n)

    line4_arms = []
    for name, mask in (("all", np.ones(n, bool)), ("no_long_rows", row < 20)):
        parts = {"whole": mask & (at >= START), "new": mask & (at >= START) & (at < TURN), "known": mask & (at >= TURN)}
        print(f"\n=== SECOND COUNT v26 INSECTS ({name}) ===")
        for k, m in parts.items():
            print(f"  {k:6s}: " + "  ".join(f"{w}={V[w][:, m].mean():.2f}" for w in INSECTS_WAYS))
        for sw in ("shared_compact_f", "shared_compact_r", "shared_lora_f"):
            nis = []
            ni_pass = True
            for k in ("whole", "known"):
                m = parts[k]
                mean_d, lb95 = lb95_one_sided((V[sw] - V["bank_v21"])[:, m].mean(1))
                nis.append(f"{k} {mean_d:+.2f} lb95={lb95:+.2f} {'NI_PASS' if lb95 >= -1.0 else 'NI_FAIL'}")
                if lb95 < -1.0:
                    ni_pass = False
            print(f"    {sw:17s} - bank_v21: " + " | ".join(nis))
            ok_rv = True
            for rv in ("plain", "long", "recent"):
                out = []
                for k in ("whole", "new", "known"):
                    m = parts[k]
                    D = V[sw] - V[rv]
                    m1, a1, b1 = ci99(D[:, m].mean(1), 0)
                    blk = at // BLOCK
                    blocks = np.array([D[:, m & (blk == c)].mean() for c in np.unique(blk[m]) if (m & (blk == c)).sum() >= 200])
                    _, a2, b2 = ci99(blocks, 0)
                    st = "CLEAR" if a1 > 0 and a2 > 0 else "WORSE" if b1 < 0 and b2 < 0 else "open"
                    out.append(f"{k} {m1:+.2f} nets[{a1:+.2f},{b1:+.2f}] str[{a2:+.2f},{b2:+.2f}] {st}")
                    if name == "all" and k == "whole" and rv in ("plain", "long") and st != "CLEAR":
                        ok_rv = False
                    if name == "all" and k in ("whole", "known") and rv == "recent" and st == "WORSE":
                        ok_rv = False
                print(f"    {sw:17s} - {rv:7s}: " + " | ".join(out))
            if name == "all" and sw in ("shared_compact_f", "shared_compact_r") and CP[sw] < 15.0:
                sp = S["long"] / max(S[sw], 1e-6)
                if sp >= 5.0 and ok_rv and ni_pass:
                    line4_arms.append((sw, round(sp, 2)))
    print(f"Line 4 (<15% INSECTS speed>=5x + beats plain/long + NI vs bank_v21): {bool(line4_arms)} ({line4_arms})")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "cifar":
        check_cifar(sys.argv[2], sys.argv[3])
    elif mode == "insects":
        check_insects(sys.argv[2], sys.argv[3])
    else:
        raise ValueError(mode)
