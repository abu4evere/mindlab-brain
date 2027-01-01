"""The mended memory beside the old one (design/mended_memory_v1.md). One thing is changed in v27: the brain that leads may learn and be curious. fair.py, v25 and v27 stay as they are.
  python mend.py check WORKERS | run WORKERS"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import fair
import numpy as np
from fair import v27

OUT = fair.ROOT / "portable/output/mended_memory"
BOBS = range(71_000_024, 71_000_048)
WORLDS = ("buttons", "hidden_two", "hidden_four", "visual_two", "snake")
ARMS = ("today", "today_more", "forgets", "bank", "mended")


class Mended(v27.SharedBobV27Learner):
    """v27 with whole brains. act() is that of v25, word for word, but for who leads and who may learn while the strongest kept brain has less than .50 and all kept ones .40 or more:
    there (WAY "old") it leads and may not learn; "learn": it leads and may learn; "yield": it may not learn, so it does not lead, the scout does.
    What learn() does at a moment he feels something (a kept brain under .50 does not take that moment in) is not touched."""
    WAY = "learn"

    def act(self, obs, phase_char="H"):
        self.total_act_steps += 1
        K = len(self.bank)
        pi_bank_total = float(self.pi_route[:K].sum())
        k_star = int(np.argmax(self.pi_route[:K]))
        needs = np.asarray(obs.needs, dtype=np.float64)
        j_hand = self._jensen_handover()
        sure = self.pi_route[k_star] >= 0.50
        leads = self.steady_scout is None or (pi_bank_total >= 0.40 and not j_hand and (sure or self.WAY != "yield"))
        may = leads and (sure or self.WAY == "learn" or (self.steady_scout is None and K == 1))
        scout_acts = {}
        for idx, ag in enumerate(self._all_existing()):
            ag.learning = (idx == k_star and may) if idx < K else True
            scout_acts[idx] = ag.act(obs)
        if not leads:
            self.handover_steps += int(j_hand)
            chosen = scout_acts[K + 1] if self._fast_ready() and self.pi_route[-1] > self.pi_route[K] else scout_acts[K]
            self._sync_prev_action(chosen)
            return chosen
        self.bank_act_steps += 1
        self.led_dumb = getattr(self, "led_dumb", 0) + int(not self.bank[k_star].learning)
        if K == 1:
            self._sync_prev_action(scout_acts[0])
            return scout_acts[0]
        w = self.pi_route[:K] / max(pi_bank_total, 1e-12)
        n_act = self.world.n_actions
        Q = np.zeros((K, n_act), dtype=np.float64)
        for k, ag in enumerate(self.bank):
            bonus = np.zeros(n_act, dtype=np.float64)
            if ag.learning and ag.region is not None:
                lp = ag._bundles[ag._attached_id].lp
                bonus = np.array([lp.bonus(ag.region, a_i) for a_i in range(n_act)], dtype=np.float64)
            Q[k] = ag.scores(ag.z, needs, bonus)
        Q_bar = w @ Q
        ties = np.flatnonzero(Q_bar >= Q_bar.max() - 1e-12)
        chosen = int(ties[0] if len(ties) == 1 else ties[int(self.rng.integers(len(ties)))])
        self._sync_prev_action(chosen)
        return chosen


_old, LAST = fair.make_bob, []


def make_bob(arm, w, bob):  # "mended" is the way "yield" (design/mended_memory_v1.md, chosen by argument before any trial result)
    him = Mended("full_v27_gated", w, bob) if arm in ("old", "learn", "yield", "mended") else _old(arm, w, bob)
    if isinstance(him, Mended):
        him.WAY = "yield" if arm == "mended" else arm
    LAST[:] = [him]
    return him


fair.make_bob = make_bob


def job(x):
    world, arm, bob = x
    f = OUT / world / arm / f"{bob}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        r = fair.live(world, arm, bob)
        r["led_without_learning"] = getattr(LAST[0], "led_dumb", None)
        f.write_text(json.dumps(r, default=int))
    return x


def one(x):
    r = fair.live(*x)
    return x, r["bites"], r["deaths"], getattr(LAST[0], "led_dumb", None)


def check(workers):
    """Never counted, only to see that the copy of act() is true and the fault gone: the locked Bob 71,000,015 of the first test and brains 71,900,005 to 007."""
    sets = (("buttons", 71_000_015, 1.0), ("hidden_two", 71_900_005, .5), ("hidden_four", 71_900_006, .3), ("snake", 71_900_007, .5))
    with ProcessPoolExecutor(workers) as ex:
        R = {(x[0], x[1]): (b, d, n) for x, b, d, n in ex.map(one, [(w, a, b, s) for w, b, s in sets for a in ("bank", "old", "mended")])}
    for w, _, _ in sets:
        same = R[w, "bank"][:2] == R[w, "old"][:2]
        print(w, "the copy of act() without the change is v27:", same, "| steps led without learning, old", R[w, "old"][2], "mended", R[w, "mended"][2], "| another life than before:", R[w, "mended"][:2] != R[w, "bank"][:2])
        assert same and R[w, "mended"][2] == 0


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check(int(sys.argv[2]))
    if sys.argv[1] == "run":
        todo = [(w, a, b) for b in BOBS for w in WORLDS for a in ARMS if not (OUT / w / a / f"{b}.json").exists()]
        t0, n = time.time(), 0
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for f in as_completed([ex.submit(job, x) for x in todo]):
                n += 1
                print(time.strftime("%H:%M"), n, "of", len(todo), *f.result(), flush=True)
        print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)
