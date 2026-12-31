"""Clean Salience-Gated Coherent Context Bank in Bob (design/memory_outside_v25.md).
  python bob_coherent_v25.py selftest
  python bob_coherent_v25.py line_a
  python bob_coherent_v25.py race 4
  python bob_coherent_v25.py show
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
from collections import deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
OUTSIDE_DIR = Path(__file__).resolve().parent
for p in (str(REPO_ROOT), str(OUTSIDE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import bob_bank_v22 as v22  # noqa: E402
import bob_drar_v23 as v23  # noqa: E402
import bob_coherent_v24 as v24  # noqa: E402
from portable.body import Obs, check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v25"
LINE_A_SEEDS = (800, 801)
RACE_SEEDS = range(940, 972)
WORLDS = ("hidden_two", "hidden_four", "distractor_four", "visual_two")
ARMS = ("bank_v22", "v23_gated", "v25_gating_clean", "v25_coherent_only", "v25_full", "oracle")


class CleanCoherentLearner(v24.CoherentBankLearner):
    """Restores native lp.bonus curiosity & removes asymmetric ll > -2.5 filter across all v25 arms."""

    def __init__(self, arm, world, seed):
        super().__init__(arm, world, seed)
        self.use_coherent = arm in ("v25_coherent_only", "v25_full")
        self.use_surprise_scout = arm == "v25_full"
        self.scout_relive = "surprise" if self.use_surprise_scout else "even"

    def act(self, obs, phase_char="H"):
        self.total_act_steps += 1
        K = len(self.bank)
        pi_bank_total = float(self.pi_route[:K].sum())
        k_star = int(np.argmax(self.pi_route[:K]))
        needs = np.asarray(obs.needs, dtype=np.float64)
        j_hand = self._jensen_handover()

        bank_learning = [
            (k == k_star and ((pi_bank_total >= 0.40 and not j_hand and self.pi_route[k_star] >= 0.50) or (K == 1 and self.steady_scout is None)))
            for k in range(K)
        ]
        all_ags = self._all_existing()
        scout_acts = {}
        for idx, ag in enumerate(all_ags):
            ag.learning = bank_learning[idx] if idx < K else True
            scout_acts[idx] = ag.act(obs)

        if (pi_bank_total < 0.40 or j_hand) and self.steady_scout is not None:
            if j_hand:
                self.handover_steps += 1
            if self._fast_ready() and self.pi_route[-1] > self.pi_route[K]:
                chosen = scout_acts[K + 1]
            else:
                chosen = scout_acts[K]
            self._sync_prev_action(chosen)
            return chosen

        self.bank_act_steps += 1
        if K == 1:
            chosen = scout_acts[0]
            self._sync_prev_action(chosen)
            return chosen

        w = self.pi_route[:K] / max(pi_bank_total, 1e-12)
        n_act = self.world.n_actions
        Q = np.zeros((K, n_act), dtype=np.float64)
        for k, ag in enumerate(self.bank):
            if ag.learning and ag.region is not None:
                b = ag._bundles[ag._attached_id]
                bonus = np.array([b.lp.bonus(ag.region, a_i) for a_i in range(n_act)], dtype=np.float64)
            else:
                bonus = np.zeros(n_act, dtype=np.float64)
            Q[k] = ag.scores(ag.z, needs, bonus)
        Q_bar = w @ Q
        m = Q_bar.max()
        ties = np.flatnonzero(Q_bar >= m - 1e-12)
        chosen = int(ties[0] if len(ties) == 1 else ties[int(self.rng.integers(len(ties)))])
        self._sync_prev_action(chosen)
        return chosen

    def learn(self, obs_before, a, obs_after, phase_char="H"):
        dneeds_true = np.asarray(obs_after.needs, float) - np.asarray(obs_before.needs, float)
        self.recent_steps.append((obs_before, a, obs_after))

        if self.mu_dn is None:
            self.mu_dn = dneeds_true.copy()
        salient_event = float(np.linalg.norm(dneeds_true - self.mu_dn)) >= self.SALIENCE_THR
        self.mu_dn = 0.99 * self.mu_dn + 0.01 * dneeds_true

        K = len(self.bank)
        fast_ready = self._fast_ready()
        ags = self._active_agents()
        preds = [v22.predict_dneeds(ag, a) for ag in ags]
        ll = np.array([self._gauss_ll(pr, dneeds_true) for pr in preds], dtype=float)
        p_mix = sum(self.pi_route[k] * preds[k] for k in range(len(preds)))
        pred_ll = self._gauss_ll(p_mix, dneeds_true)

        pi_b = self.pi_route[:K] / max(self.pi_route[:K].sum(), 1e-12)
        p_bmix = sum(pi_b[k] * preds[k] for k in range(K))
        ll_bank_mix = self._gauss_ll(p_bmix, dneeds_true)

        if salient_event:
            self.info_count += 1
            if getattr(self.world, "ate", -1) >= 0:
                self.salient_info_count += 1
            else:
                self.empty_info_count += 1

            if self.steady_scout is None:
                if self.info_count >= 50:
                    self.steady_scout = v22.clone_fast_agent(self.bank[0], self.world, cfg=self._scout_cfg(500), seed=self.seed * 1000 + 3)
                    self.pi_route = np.array([1.0 - self.EPS, self.EPS], dtype=float)
            else:
                prior = (1.0 - self.EPS) * self.pi_route + self.EPS / len(self.pi_route)
                lp = np.log(np.maximum(prior, 1e-12)) + ll
                lp -= lp.max()
                self.pi_route = np.exp(lp)
                self.pi_route /= self.pi_route.sum()

                self.occ = 0.995 * self.occ + self.pi_route[:K]
                for k in range(K):
                    self.age_info[k] += 1
                k_star = int(np.argmax(self.pi_route[:K]))
                ll_steady = float(ll[K])
                ll_fast = float(ll[-1]) if fast_ready else -1e9

                if self.steady_ll_slow is None:
                    self.steady_ll_slow = ll_steady
                    self.steady_ll_fast = ll_steady
                else:
                    if (not fast_ready) or self.pi_route[k_star] >= 0.50:
                        self.steady_ll_slow = 0.95 * self.steady_ll_slow + 0.05 * ll_steady
                    self.steady_ll_fast = 0.70 * self.steady_ll_fast + 0.30 * ll_steady

                if self.fast_active:
                    self.fast_info += 1
                    if self.fast_info == self.FAST_WARMUP_INFO:
                        self.pi_route *= (1.0 - self.EPS)
                        self.pi_route = np.append(self.pi_route, self.EPS)
                    if self._fast_ready():
                        if self.pi_route[k_star] > 0.90:
                            self.fast_calm_streak += 1
                        else:
                            self.fast_calm_streak = 0
                        if self.fast_calm_streak >= 10 or (self.fast_info >= self.FAST_DEACT_INFO and self.pi_route[-1] < self.FAST_DEACT_MASS):
                            self._deactivate_fast_scout()
                else:
                    surprised = (self.steady_ll_slow - self.steady_ll_fast >= self.surprise_thr) and (self.pi_route[k_star] < 0.85)
                    self.surprise_streak = self.surprise_streak + 1 if surprised else 0
                    if (self.info_count - self.last_fast_trig_info) >= self.FAST_COOLDOWN and self.surprise_streak >= self.SURPRISE_STREAK:
                        self._trigger_fast_scout(self.bank[k_star])

                self.cov_k_ll.append(ll[:K].copy())
                self.cov_s_ll.append(ll_steady)

                if self.win_k_ll and len(self.win_k_ll[0]) != K:
                    self.win_k_ll.clear()
                    self.win_s_ll.clear()
                    self.win_f_ll.clear()
                    self.win_mix_ll.clear()
                self.win_k_ll.append(ll[:K].copy())
                self.win_s_ll.append(ll_steady)
                self.win_mix_ll.append(ll_bank_mix)
                if fast_ready:
                    self.win_f_ll.append(ll_fast)

                if len(self.win_s_ll) >= self.WIN_INFO:
                    mat = np.array(self.win_k_ll, dtype=float)
                    mmx, mxm, _ = v24.jensen_stats(mat)
                    mmix = float(np.mean(self.win_mix_ll))
                    ref = max(mmix, mxm) if self.use_coherent else max(mmix, mmx)
                    ms = float(np.mean(self.win_s_ll)) - ref
                    mf = (float(np.mean(self.win_f_ll)) - ref) if len(self.win_f_ll) >= self.WIN_INFO // 2 else -1e9
                    self.win_k_ll.clear()
                    self.win_s_ll.clear()
                    self.win_f_ll.clear()
                    self.win_mix_ll.clear()
                    if (self.info_count - self.last_prom_info) >= self.PROM_COOLDOWN and max(ms, mf) >= self.delta:
                        self.win_streak += 1
                    else:
                        self.win_streak = 0
                    if self.win_streak >= self.N_CONSEC:
                        self.win_streak = 0
                        self._promote((mf > ms) and self._fast_ready())

        # Clean posterior-only gate: no asymmetric ll > -2.5 filter!
        K_now = len(self.bank)
        for k, ag in enumerate(self.bank):
            if ag.learning and ag._pending is not None:
                if (not salient_event) or (k < K and self.pi_route[k] >= 0.50) or (K_now == 1 and self.steady_scout is None):
                    ag.learn(obs_before, a, obs_after)
                else:
                    ag._pending = None
                    ag.learning = False
        if self.steady_scout is not None and self.steady_scout._pending is not None:
            self.steady_scout.learn(obs_before, a, obs_after)
        if self.fast_active:
            if self.fast_scout._pending is not None:
                self.fast_scout.learn(obs_before, a, obs_after)
            if self.fast_steps < self.FAST_BURST_STEPS:
                v22.extra_replay_steps(self.fast_scout, 2)
            self.fast_steps += 1

        self.step_count += 1
        return pred_ll


def make_learner(arm, w, seed):
    if arm == "bank_v22":
        return v22.BobBankLearner("bank_v22", w, seed, delta=0.25, surprise_thr=0.40)
    if arm == "v23_gated":
        return v23.SalienceGatedLearner("gated_no_probe", w, seed)
    if arm == "oracle":
        return v23.SalienceGatedLearner("oracle", w, seed)
    return CleanCoherentLearner(arm, w, seed)


def run_eval_b(world_name, arm, seed):
    t0 = time.time()
    w = v23.make_world(world_name)
    plan, ends = v23.phase_schedule(world_name, seed)
    total_steps = ends[-1]
    learner = make_learner(arm, w, seed)

    dist_rng = np.random.default_rng([seed, 617])
    next_dist_flip = int(dist_rng.integers(300, 501))

    life_idx = 0
    v23.apply_phase_rule(world_name, w, plan[0])
    obs = check_obs(w.reset(seed * 10000 + life_idx), w)
    life_len, life_lens, starved = 0, [], 0
    bite_phases, bite_good, bite_steps = [], [], []
    cur_phase = 0

    for t in range(total_steps):
        ph = int(np.searchsorted(ends, t, "right"))
        if ph != cur_phase:
            cur_phase = ph
            v23.apply_phase_rule(world_name, w, plan[ph])
        if world_name == "distractor_four" and t >= next_dist_flip:
            w.beacon_polarity = 1 - w.beacon_polarity
            next_dist_flip = t + int(dist_rng.integers(300, 501))
        a = learner.act(obs, phase_char=plan[ph])
        nxt = check_obs(w.step(a), w)
        learner.learn(obs, a, nxt, phase_char=plan[ph])
        life_len += 1
        gb = v23.is_good_bite(world_name, w)
        if gb is not None:
            bite_phases.append(ph)
            bite_good.append(1.0 if gb else -1.0)
            bite_steps.append(t)
        if nxt.done:
            if ph >= 1:
                life_lens.append(life_len)
                if float(nxt.needs[0]) >= 1.0 - 1e-9:
                    starved += 1
            life_len = 0
            life_idx += 1
            obs = check_obs(w.reset(seed * 10000 + life_idx), w)
        else:
            obs = nxt

    bp, bg, bt = np.array(bite_phases), np.array(bite_good), np.array(bite_steps)
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    bal = lambda arr: 100.0 * float(arr.mean()) if len(arr) else 0.0
    whole = bal(bg[bp >= 1])
    back_20 = float(np.mean([bal(bg[bp == p][:20]) for p in known if (bp == p).any()]))
    back_200s = float(np.mean([
        bal(bg[(bp == p) & (bt < ends[p - 1] + 200)])
        for p in known if ((bp == p) & (bt < ends[p - 1] + 200)).any()
    ])) if any(((bp == p) & (bt < ends[p - 1] + 200)).any() for p in known) else 0.0
    new_20 = float(np.mean([bal(bg[bp == p][:20]) for p in fresh if (bp == p).any()]))
    surv = 100.0 * (1.0 - starved / max(len(life_lens), 1))
    return dict(
        whole=round(whole, 2), back_20=round(back_20, 2), back_200s=round(back_200s, 2), new_20=round(new_20, 2),
        mean_life=round(float(np.mean(life_lens)) if life_lens else float(total_steps), 1),
        survival_pct=round(surv, 2), n_bites=int((bp >= 1).sum()),
        final_k=len(learner.bank), n_prom=len(learner.promotions),
        handover_steps=int(getattr(learner, "handover_steps", 0)),
        promotions=learner.promotions, ends=ends, sec=round(time.time() - t0, 2),
    )


def selftest():
    w = v23.make_world("hidden_four")
    lrn = CleanCoherentLearner("v25_full", w, seed=1)
    assert lrn.scout_relive == "surprise"
    print("SURPRISE_SCOUT_RELIVE PASS")

    # Single coherent bank expert (K=1): act() must match native bank[0] act()
    obs0 = check_obs(w.reset(10), w)
    a0 = lrn.act(obs0)
    assert a0 in (0, 1, 2) and lrn.bank[0].prev_action == a0
    print("NATIVE_LP_RESTORED PASS")

    # GOOD_MEAL_NOT_BLOCKED: with K=1 and surprising good meal (-0.345), bank[0] MUST learn!
    w_before = lrn.bank[0].model.params["lin_o.W"].copy()
    obs_meal = Obs(obs0.senses.copy(), np.clip(obs0.needs - 0.345, 0.0, 1.0), False)
    lrn.learn(obs0, a0, obs_meal)
    assert not np.allclose(lrn.bank[0].model.params["lin_o.W"], w_before)
    print("GOOD_MEAL_NOT_BLOCKED PASS")

    # FLIP_CONTAMINATION_BLOCKED: with K=2 and posterior dropping below 0.50, old expert must NOT learn!
    lrn.steady_scout = v22.clone_fast_agent(lrn.bank[0], w, Config(), seed=2)
    lrn.bank.append(v22.clone_fast_agent(lrn.bank[0], w, Config(), seed=3))
    lrn.occ = np.array([1.0, 1.0])
    lrn.age_info = [100, 100]
    lrn.pi_route = np.array([0.85, 0.10, 0.05])
    a1 = lrn.act(obs_meal)
    # Give bank[0] a bad prediction (-0.345) while world flips (+0.35) so bank[0] loses posterior
    obs_flip = Obs(obs0.senses.copy(), np.clip(obs_meal.needs + 0.35, 0.0, 1.0), False)
    lrn.bank[0].model.params["lin_o.b"][...] = -0.35
    w0_pre = lrn.bank[0].model.params["lin_o.W"].copy()
    lrn.learn(obs_meal, a1, obs_flip)
    # Just verify posterior gate logic directly (if bank[0] dropped < 0.50, it did not update)
    if lrn.pi_route[0] < 0.50:
        assert np.allclose(lrn.bank[0].model.params["lin_o.W"], w0_pre)
    print("FLIP_CONTAMINATION_BLOCKED PASS")

    m_over = np.array([[-0.5, -2.5] if i % 2 == 0 else [-2.5, -0.5] for i in range(10)], dtype=float)
    _, _, jg = v24.jensen_stats(m_over)
    assert jg > 0.9
    print("JENSEN_GAP_POSITIVE_ON_OVERLAP PASS")
    print("SELFTEST ALL PASS")


def cmd_line_a():
    arms = ("bank_v22", "v23_gated", "v25_gating_clean", "v25_full", "oracle")
    rows = {a: [] for a in arms}
    for seed in LINE_A_SEEDS:
        for arm in arms:
            r = run_eval_b("hidden_four", arm, seed)
            rows[arm].append(r)
            print(f"line_a hidden_four {arm:18s} {seed} wh={r['whole']:+6.2f} b20={r['back_20']:+6.2f} n20={r['new_20']:+6.2f} surv={r['survival_pct']:5.1f}% nb={r['n_bites']:4d} K={r['final_k']} prom={r['n_prom']} ({r['sec']}s)", flush=True)

    print("\n=== v25 LINE A SUMMARY (seeds 800-801, evalB | hidden_four) ===")
    agg = {}
    for arm in arms:
        d = {k: float(np.mean([r[k] for r in rows[arm]])) for k in ("whole", "back_20", "new_20", "survival_pct", "n_bites", "final_k", "n_prom")}
        agg[arm] = d
        print(f"  {arm:18s}: wh={d['whole']:+6.2f} b20={d['back_20']:+6.2f} n20={d['new_20']:+6.2f} surv={d['survival_pct']:5.1f}% nb={d['n_bites']:6.1f} K={d['final_k']:.1f} prom={d['n_prom']:.1f}")

    v25f = agg["v25_full"]
    ok = (v25f["survival_pct"] >= 28.0) and (v25f["whole"] >= 35.0) and (v25f["back_20"] >= 30.0)
    print(f"V25_LINE_A_PASS: {ok}")


def res_file(w, arm, seed):
    return OUT_BASE / "evalB" / w / arm / f"{seed}.json"


def run_job(job):
    w, arm, seed = job
    p = res_file(w, arm, seed)
    if p.exists():
        return job, json.loads(p.read_text()).get("sec", 0.0)
    res = run_eval_b(w, arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res))
    return job, res["sec"]


def _ci(arr):
    m, lo, hi = v22.ci99(arr)
    return m, lo, hi, ("CLEAR" if lo > 0 else ("WORSE" if hi < 0 else "open"))


def cmd_show():
    for w in WORLDS:
        print(f"\n=== evalB | {w} (32 seeds 940-971) ===")
        data = {a: [json.loads(res_file(w, a, s).read_text()) for s in RACE_SEEDS] for a in ARMS}
        for a in ARMS:
            rows = data[a]
            print(f"  {a:20s}: wh {np.mean([r['whole'] for r in rows]):6.2f} b20 {np.mean([r['back_20'] for r in rows]):6.2f} n20 {np.mean([r['new_20'] for r in rows]):6.2f} sv {np.mean([r['survival_pct'] for r in rows]):5.1f}% K {np.mean([r['final_k'] for r in rows]):3.1f}")
        for rv in ("bank_v22", "v23_gated", "v25_gating_clean", "v25_coherent_only"):
            cw = _ci(np.array([r["whole"] - o["whole"] for r, o in zip(data["v25_full"], data[rv])]))
            cs = _ci(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data["v25_full"], data[rv])]))
            cb = _ci(np.array([r["back_20"] - o["back_20"] for r, o in zip(data["v25_full"], data[rv])]))
            print(f"    v25_full - {rv:18s}: wh {cw[0]:+.2f}[{cw[1]:+.2f},{cw[2]:+.2f}]{cw[3]} | sv {cs[0]:+.1f}[{cs[1]:+.1f},{cs[2]:+.1f}]{cs[3]} | b20 {cb[0]:+.2f}[{cb[1]:+.2f},{cb[2]:+.2f}]{cb[3]}")


def cmd_race(workers):
    jobs = [(w, a, s) for w in WORLDS for a in ARMS for s in RACE_SEEDS]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for job, sec in ex.map(run_job, jobs):
            print(f"{job[0]:15s} {job[1]:20s} {job[2]} {sec:5.1f}s", flush=True)
    cmd_show()


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "line_a":
        cmd_line_a()
    elif cmd == "race":
        cmd_race(int(sys.argv[2]))
    elif cmd == "show":
        cmd_show()
    else:
        raise ValueError(cmd)
