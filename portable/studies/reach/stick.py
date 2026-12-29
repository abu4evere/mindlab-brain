"""Where does the lesson of the dug-up meal get lost? (29 Dec 2026, after expect.py; the creator, 00:3x: "A hot stove creates a sudden, unexpected, important consequence, and the brain connects it to what just happened.") Only looking: nothing in the land or in Bob is changed.
  python stick.py run seed steps       python stick.py show seed seed ...
A meal = he digs up good food that has lain there 3 steps or more. His own moment (what he sensed, felt, had done) is kept, and he is asked again what this very move in this very moment takes away: just before it, one step later, then 10, 100, 1,000 steps later.
  never went in     one step later he does not expect it                faded     he expects it then, and later no more
  not recognised    he still expects it there, but not at the next buried good food, on another cell, 50 steps later or more
Beside it: a ripe fruit he walked to (every 10th), and the dig at his last moment with nothing in the ground within 3 cells. The second table: what he expects from the dig on good food, by how many such meals he has had."""
import json
import sys

import earth
import numpy as np
import reach
from reach import DIR, long

OUT, LAGS = earth.OUT.parent / "stick", (0, 1, 10, 100, 1_000)


def sees(ag, raw):
    """What his senses part makes of a moment now. Today's Bob first takes his senses apart by what he has learned about his hunger (one_bob, "told")."""
    w = ag.ways[ag._attached_id]
    return ag.encoder.peek(ag._bundles[ag._attached_id].adapter, np.clip(w.T @ (raw[0] - w.felt), -4, 4), *raw[1:])


def weighs(ag, hunger):
    """For each move: what it takes away in this step and what he thinks the place after it is worth (both in the currency he chooses by), and the best he sees behind it when he thinks ahead."""
    q, n, out = ag._bundles[ag._attached_id], np.array([hunger]), []
    best = ag.scores(ag.h, n, [0.0] * 4)
    for a in range(4):
        z, d = q.model.predict(ag.h, q.adapter.act_emb[a], q.head)
        out.append([float(ag.cfg.reward_scale * (hunger ** 2 - np.clip(hunger + d[0], 0, 1) ** 2)), float(ag.cfg.gamma * q.value.v(z)), float(best[a])])
    return out


def run(seed, steps):
    agents, ev, stand, meals, last, walked, born, old = {}, [], [], {}, {}, {}, reach.born, earth.OLD_STEP

    def noted(kind, s):
        ag = born(kind, s)
        act = ag.act

        def keep(obs):
            ag.now = np.array(obs.senses, float)
            return act(obs)
        ag.act = keep
        agents[s - 5_000_000 - 10_000 * seed] = ag
        return ag

    def thinks(ag, raw, a):
        q, z = ag._bundles[ag._attached_id], sees(ag, raw)
        return -100 * float(q.model.predict(z, q.adapter.act_emb[a], q.head)[1][0])

    def ripe(land, b, a):                                                   # is there really good fruit where this move would take him?
        p = (b.at[0] + int(DIR[(b.heading + a - 1) % 4][0]), b.at[1] + int(DIR[(b.heading + a - 1) % 4][1]))
        return 0 <= p[0] < land.laws.size and 0 <= p[1] < land.laws.size and land.kind[p] == land.good and land.wait[p] <= 0

    def step(self, moves):
        asked = []
        for b, a in zip(self.bodies, moves):
            ag = agents.get(b.k)
            if ag is None:
                continue
            p = ag._pending
            raw = (ag.now, p["prev"] if p["prev"] >= 0 else None, p["dneeds"], p["h_prev"])
            for e in open_.get(b.k, []):
                if b.t - e["t"] in LAGS[1:]:
                    e["says"].append(thinks(ag, e["raw"], e["a"]))
                    if e.get("beside"):
                        e["nothing"].append(thinks(ag, e["beside"], 3))
                    if b.t - e["t"] == LAGS[-1]:
                        e["relived"] = int(ag.memory()[0][e["t"]])
            x, to = self.buried.get(b.at), (b.at[0] + int(DIR[(b.heading + a - 1) % 4][0]), b.at[1] + int(DIR[(b.heading + a - 1) % 4][1]))
            lain = -1 if x is None else self.t - (x[1] - self.laws.keep)
            what = None
            if b.pouch < 0 and x is None and not any((b.at[0] + i, b.at[1] + j) in self.buried for i in range(-3, 4) for j in range(-3, 4)):
                last[b.k] = raw                                             # nothing in the ground anywhere near: the cell before the meal would smell of the meal
            if b.pouch < 0 and lain >= 3 and x[0] == self.good:
                m = meals.setdefault(b.k, [])
                far = [i for i, (t, at) in enumerate(m) if b.t - t >= 50 and at != b.at]
                same.append(float(np.abs(sees(ag, raw) - ag.h).max()))
                stand.append([b.k, b.t, len(m), len(far), thinks(ag, raw, 3), int(a == 3), b.hunger, thinks(ag, last[b.k], 3) if b.k in last else None, weighs(ag, b.hunger), int(any(ripe(self, b, m_) for m_ in range(3)))])
                if a == 3:
                    what = "meal"
                    m.append((b.t, b.at))
            elif a < 3 and 0 <= to[0] < self.laws.size and 0 <= to[1] < self.laws.size and self.kind[to] == self.good and self.wait[to] <= 0:
                walked[b.k] = walked.get(b.k, 0) + 1
                what = "fruit" if walked[b.k] % 10 == 1 else None
            if what:
                e = dict(what=what, who=b.k, t=b.t, a=a, raw=raw, says=[thinks(ag, raw, a)], n=len(meals.get(b.k, [])) if what == "meal" else walked[b.k], beside=last.get(b.k) if what == "meal" else None, nothing=[])
                if e["beside"]:
                    e["nothing"].append(thinks(ag, e["beside"], 3))
                open_.setdefault(b.k, []).append(e)
                ev.append(e)
                asked.append((b, e))
        h = {b.k: b.hunger for b, _ in asked}
        out = old(self, moves)
        for b, e in asked:
            e["real"] = 100 * (h[b.k] - b.hunger)
        return out
    open_, same = {}, []
    reach.born = noted
    long.QuickGround.step, long.Quick._obs, reach.KINDS = step, earth.nose, (16, 16)
    r = reach.live("mixed", seed, steps, read=False)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{seed}.json").write_text(json.dumps(dict(events=[{k: v for k, v in e.items() if k not in ("raw", "beside")} for e in ev], stand=stand)))
    print(sum(e["what"] == "meal" for e in ev), "meals,", len(ev), "events,", len(stand), "moments on good food, to step", r["end"], round(r["seconds"]), "s; asked again at once he sees the same up to (median, worst):", np.median(same), max(same))


def show(seeds):
    J = [json.loads((OUT / f"{s}.json").read_text()) for s in seeds]
    E, S = [e for j in J for e in j["events"]], [x for j in J for x in j["stand"]]
    print(f"lands {seeds}; hundredths of a whole hunger taken away")
    print(f"{'asked again about the very same moment':44s}{'how many':>9s}{'really':>8s}   he says: just before, 1, 10, 100, 1,000 steps later | the dig where nothing lay near, same times")
    for name, f in (("meal, his first", lambda e: e["what"] == "meal" and e["n"] == 1), ("meal, a later one", lambda e: e["what"] == "meal" and e["n"] > 1), ("fruit he walked to, his first", lambda e: e["what"] == "fruit" and e["n"] == 1), ("fruit he walked to, later", lambda e: e["what"] == "fruit" and e["n"] > 1)):
        Q = [e for e in E if f(e) and len(e["says"]) == 5]
        if Q:
            print(f"{name:44s}{len(Q):9d}{np.mean([e['real'] for e in Q]):8.1f}   " + " ".join(f"{v:6.1f}" for v in np.mean([e["says"] for e in Q], 0)) + " | " + (" ".join(f"{v:6.1f}" for v in np.mean([e["nothing"] for e in Q if len(e["nothing"]) == 5], 0)) if Q[0]["nothing"] else "") + f"   relived {np.mean([e['relived'] for e in Q]):.0f} times in the 1,000 steps")
    print("standing on good food in the ground; by how many such meals on other cells, 50 steps ago or more")
    for lo, hi in ((0, 0), (1, 1), (2, 3), (4, 999)):
        Q = [x for x in S if lo <= x[3] <= hi]
        if Q:
            print(f"  {lo if lo == hi else f'{lo} to {hi}'} meals: {len(Q)} moments of {len({(i, x[0]) for i, j in enumerate(J) for x in j['stand'] if lo <= x[3] <= hi})} Bobs, he expects {np.mean([x[4] for x in Q]):.1f} (from the dig far from any food in the ground, asked at the same time: {np.mean([x[7] for x in Q if x[7] is not None]):.1f}), digs {100 * np.mean([x[5] for x in Q]):.0f} of 100, age {np.mean([x[1] for x in Q]):.0f}")
            W = np.array([x[8] for x in Q])
            top = W[:, :3, 2].argmax(1)
            other = W[np.arange(len(W)), top]
            print(f"      in the currency he chooses by, dig against his best other move: this step {W[:, 3, 0].mean():+.2f} {other[:, 0].mean():+.2f}, the place after it {W[:, 3, 1].mean():+.2f} {other[:, 1].mean():+.2f}, all he sees ahead {W[:, 3, 2].mean():+.2f} {other[:, 2].mean():+.2f}; hunger {np.mean([x[6] for x in Q]):.2f}")
            no = np.array([x[9] == 0 for x in Q])
            print(f"      no good fruit on any of the three cells beside him: {no.sum()} moments; there he expects from his best other move in this step {other[no, 0].mean():+.2f}, from the dig {W[no, 3, 0].mean():+.2f}, digs {100 * np.mean([x[5] for x in Q if x[9] == 0]):.0f} of 100")


if __name__ == "__main__":
    run(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == "run" else show([int(x) for x in sys.argv[2:]])
