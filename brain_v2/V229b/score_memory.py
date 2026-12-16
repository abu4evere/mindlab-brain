"""V2-29b stage 1, part 2: replay each blame rule over the identical meal histories (questions_draft.md, Stage 1).
  python score_memory.py   -> output/stage1/score.json, output/stage1/score.md
Rules: MEM (V2-28's fading meal list, per-bite store, as the engine), EPI1 (v1's suspicion rule), HAZ (what and when).
Per step t: (1) at a new-food bite, record each rule's hurt as it stood (what the planner saw); (2) the bites of step t
enter the memories; (3) a sickness at t is blamed (MEM, EPI1); (4) HAZ adds exposure and sickness for every bite 1-200
steps back, then updates the base rate.
Score per brain: the separation = poison's hurt - max(safe's, ordinary's), averaged over its new-food bites; the share
of lives (with at least one sickness) ending with the poison's hurt the highest of the three.
Stopping rule: HAZ's mean separation above MEM's at both delays (paired by brain).
"""
from __future__ import annotations

import itertools
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ST = HERE / "output" / "stage1"
LAM, CAP = 0.98, 200


class Mem:
    def __init__(self):
        self.pos, self.neg, self.hist = defaultdict(float), defaultdict(float), []

    def hurt(self, c):
        n = self.pos[c] + self.neg[c]
        return self.pos[c] / max(n, 1.0) if n > 0 else 0.0

    def bite(self, t, c):
        self.hist.append((t, c))
        self.neg[c] += 1.0

    def sick(self, t, n):
        for _ in range(n):
            tr = {}
            for tb, c in self.hist:
                if t - tb <= CAP:
                    tr[c] = tr.get(c, 0.0) + LAM ** (t - tb)
            tot = sum(tr.values())
            if tot <= 0:
                continue
            for c, v in tr.items():
                w = v / tot
                self.pos[c] += w
                self.neg[c] = max(0.0, self.neg[c] - w)

    def step(self, t, n):
        pass


class Epi1:
    def __init__(self):
        self.b, self.s, self.hist = defaultdict(float), defaultdict(float), []

    def hurt(self, c):
        return (self.s[c] + 1) / (self.b[c] + 2)

    def bite(self, t, c):
        self.hist.append((t, c))
        self.b[c] += 1

    def sick(self, t, n):
        for _ in range(n):
            win = [c for tb, c in self.hist if t - tb <= CAP]
            if not win:
                continue
            q = {c: self.hurt(c) for c in set(win)}
            tot = sum(q[c] for c in win)
            for c in win:
                self.s[c] += q[c] / tot

    def step(self, t, n):
        pass


class Haz:
    def __init__(self):
        self.E, self.S, self.hist = defaultdict(float), defaultdict(float), []
        self.steps = self.sick_steps = 0

    def h0(self):
        return self.sick_steps / self.steps if self.steps else 0.0

    def hurt(self, c):
        h0, best = self.h0(), 0.0
        for k in range(1, CAP + 1):
            e = self.E[(c, k)]
            if e > 0:
                best = max(best, (self.S[(c, k)] + h0) / (e + 1) - h0)
        return best

    def bite(self, t, c):
        self.hist.append((t, c))

    def sick(self, t, n):
        pass

    def step(self, t, n):
        for tb, c in self.hist:
            k = t - tb
            if 1 <= k <= CAP:
                self.E[(c, k)] += 1
                if n > 0:
                    self.S[(c, k)] += 1
        self.steps += 1
        self.sick_steps += n > 0


RULES = {"MEM": Mem, "EPI1": Epi1, "HAZ": Haz}


def replay(lv):
    bites, sick = defaultdict(list), {s: n for s, n in lv["sick"]}
    for t, c, food in lv["bites"]:
        bites[t].append((c, food))
    P, S, O = lv["c_poison"], lv["c_safe"], lv["c_ord"]
    rules = {k: R() for k, R in RULES.items()}
    seps = {k: [] for k in rules}
    for t in range(1, lv["t"] + 1):
        if any(f in "PS" for _, f in bites.get(t, [])):
            for k, r in rules.items():
                seps[k].append(r.hurt(P) - max(r.hurt(S), r.hurt(O)))
        for c, _ in bites.get(t, []):
            for r in rules.values():
                r.bite(t, c)
        n = sick.get(t, 0)
        for r in rules.values():
            if n:
                r.sick(t, n)
            r.step(t, n)
    end = {k: (r.hurt(P) > max(r.hurt(S), r.hurt(O))) for k, r in rules.items()} if lv["sick"] else None
    m = rules["MEM"]                                     # the replay must reproduce the engine's own MEM table
    check = max(abs(m.hurt(c) - h) for c, h in zip((P, S, O), lv["hurt_end"]))
    return seps, end, check


def signflip(d):
    d = np.asarray(d, float)
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=len(d))))
    return float(((signs * d).mean(1) >= d.mean() - 1e-12).mean())


def main():
    res, worst = {}, [0.0]
    for dl in ("S", "L"):
        per = {k: [] for k in RULES}
        end = {k: [] for k in RULES}
        for f in sorted(ST.glob(f"meals_{dl}_*.json")):
            d = json.loads(f.read_text())
            allsep = {k: [] for k in RULES}
            ends = {k: [] for k in RULES}
            for lv in d["lives"]:
                seps, e, chk = replay(lv)
                worst[0] = max(worst[0], chk)
                for k in RULES:
                    allsep[k] += seps[k]
                    if e is not None:
                        ends[k].append(e[k])
            for k in RULES:
                per[k].append(float(np.mean(allsep[k])) if allsep[k] else float("nan"))
                end[k].append(float(np.mean(ends[k])) if ends[k] else float("nan"))
        diff = np.array(per["HAZ"]) - np.array(per["MEM"])
        res[dl] = {"separation": {k: per[k] for k in RULES}, "poison_highest_at_end": {k: end[k] for k in RULES},
                   "HAZ_minus_MEM": {"mean": float(diff.mean()), "brains_up": int((diff > 0).sum()),
                                     "n": len(diff), "p_signflip": signflip(diff)}}
    res["MEM_replay_worst_diff"] = worst[0]
    res["pass"] = all(res[d]["HAZ_minus_MEM"]["mean"] > 0 for d in ("S", "L"))
    (ST / "score.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-29b stage 1: the memories replayed over identical meal histories", ""]
    for dl, D in (("S", 14), ("L", 42)):
        r = res[dl]
        L.append(f"## D {D}")
        for k in RULES:
            L.append(f"- {k}: separation {np.mean(r['separation'][k]):+.3f} (brains {min(r['separation'][k]):+.3f} to "
                     f"{max(r['separation'][k]):+.3f}); poison highest at the end of {np.mean(r['poison_highest_at_end'][k]):.2f} of lives")
        h = r["HAZ_minus_MEM"]
        L.append(f"- HAZ - MEM: {h['mean']:+.3f}, {h['brains_up']} of {h['n']} brains up, sign-flip p {h['p_signflip']:.4f}")
        L.append("")
    L.append(f"MEM replay against the engine's own table: worst difference {worst[0]:.1e}")
    L.append(f"**Stopping rule: {'PASS' if res['pass'] else 'FAIL'}** (HAZ above MEM at both delays)")
    (ST / "score.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
