"""Shared-Trunk Reversible Context Codes in Living Bob (design/memory_outside_v27.md).
  python bob_shared_v27.py selftest
  python bob_shared_v27.py line_a
  python bob_shared_v27.py race 4
  python bob_shared_v27.py show
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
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
import bob_coherent_v25 as v25  # noqa: E402
from portable.body import Obs, check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.fast.engine import _p  # noqa: E402

OUT_BASE = Path(__file__).resolve().parents[2] / "output" / "outside_v27"
LINE_A_SEEDS = (800, 801)
RACE_SEEDS = range(980, 1012)
WORLDS = ("hidden_two", "hidden_four", "distractor_four", "visual_two")
ARMS = ("bank_v22", "v25_full", "full_v27_gated", "shared_fac_v27", "shared_own_v27", "oracle")


def bob_full_params(ag):
    b = ag._bundles[ag._attached_id]
    return (
        sum(a.size for a in ag.encoder.gru.params.values())
        + sum(a.size for a in b.adapter.params.values())
        + sum(a.size for a in ag.model.params.values())
        + sum(a.size for a in b.head.params.values())
        + sum(a.size for a in ag.value.params.values())
        + sum(a.size for a in b.heads.action.params.values())
        + sum(a.size for a in b.heads.blind.params.values())
    )


def snap_enc_ad(ag):
    b = ag._bundles[ag._attached_id]
    return dict(
        gru={k: v.copy() for k, v in ag.encoder.gru.params.items()},
        slow_gru={k: v.copy() for k, v in ag.encoder.slow["gru"].items()},
        ad={k: v.copy() for k, v in b.adapter.params.items()},
        slow_inp={k: v.copy() for k, v in b.adapter.slow_inp.items()},
    )


def restore_enc_ad(ag, snap):
    b = ag._bundles[ag._attached_id]
    for k, v in snap["gru"].items():
        ag.encoder.gru.params[k][...] = v
    for k, v in snap["slow_gru"].items():
        ag.encoder.slow["gru"][k][...] = v
    for k, v in snap["ad"].items():
        b.adapter.params[k][...] = v
    for k, v in snap["slow_inp"].items():
        b.adapter.slow_inp[k][...] = v


def snap_model(ag, keys):
    opt = ag.model.opt
    return {k: (ag.model.params[k].copy(), opt._m[0, k].copy(), opt._v[0, k].copy()) for k in keys}


def restore_model(ag, snap):
    opt = ag.model.opt
    for k, (p, m, v) in snap.items():
        ag.model.params[k][...] = p
        opt._m[0, k][...] = m
        opt._v[0, k][...] = v


def snap_heads(ag):
    b = ag._bundles[ag._attached_id]
    return dict(
        action={k: v.copy() for k, v in b.heads.action.params.items()},
        blind={k: v.copy() for k, v in b.heads.blind.params.items()},
    )


def apply_heads(ag, hs):
    b = ag._bundles[ag._attached_id]
    for k, v in hs["action"].items():
        b.heads.action.params[k][...] = v
    for k, v in hs["blind"].items():
        b.heads.blind.params[k][...] = v


class SharedBobV27Learner(v25.CleanCoherentLearner):
    """v25 CleanCoherentLearner + Gated Handover + Shared Frozen Trunk & ProgressHeads."""

    def __init__(self, arm, world, seed):
        super().__init__(arm, world, seed)
        self.use_coherent = True
        self.use_surprise_scout = False
        self.scout_relive = "even"
        self.use_gated_handover = arm in ("full_v27_gated", "shared_fac_v27", "shared_own_v27")
        self.is_shared_trunk = arm in ("shared_fac_v27", "shared_own_v27")

        self._hand_streak = 0
        self._gated_handover_active = False
        self.trunk_frozen = False
        self.trunk_frozen_step = -1
        self.enc_snap = None
        self.mod_snap = None
        self.shared_heads_snap = None
        self.peak_k = 1
        self.ever_fast = False

    def _jensen_handover(self):
        if self.use_gated_handover:
            return self._gated_handover_active
        return super()._jensen_handover()

    def _freeze_trunk_now(self):
        if self.trunk_frozen:
            return
        self.trunk_frozen = True
        self.trunk_frozen_step = self.step_count
        src = self.bank[0]
        self.enc_snap = snap_enc_ad(src)
        if self.arm == "shared_fac_v27":
            self.mod_snap = snap_model(src, ["lin_o.W", "lin_o.b", "lin_s.W", "lin_s.b"])
        self.shared_heads_snap = snap_heads(src)
        for ag in self._all_existing():
            restore_enc_ad(ag, self.enc_snap)
            if self.mod_snap is not None:
                restore_model(ag, self.mod_snap)
            apply_heads(ag, self.shared_heads_snap)

    def _sync_frozen_and_heads(self, source_ag=None):
        if not (self.is_shared_trunk and self.trunk_frozen):
            return
        if source_ag is not None:
            self.shared_heads_snap = snap_heads(source_ag)
        for ag in self._all_existing():
            restore_enc_ad(ag, self.enc_snap)
            if self.mod_snap is not None:
                restore_model(ag, self.mod_snap)
            if self.shared_heads_snap is not None:
                apply_heads(ag, self.shared_heads_snap)

    def act(self, obs, phase_char="H"):
        if (not self.is_shared_trunk) or (not self.trunk_frozen):
            return super().act(obs, phase_char=phase_char)

        self.total_act_steps += 1
        K = len(self.bank)
        pi_bank_total = float(self.pi_route[:K].sum())
        k_star = int(np.argmax(self.pi_route[:K]))
        needs = np.asarray(obs.needs, dtype=np.float64)
        senses = np.asarray(obs.senses, dtype=np.float64)
        j_hand = self._jensen_handover()

        bank_learning = [
            (k == k_star and ((pi_bank_total >= 0.40 and not j_hand and self.pi_route[k_star] >= 0.50) or (K == 1 and self.steady_scout is None)))
            for k in range(K)
        ]

        # Advance every agent's recurrent state with pb_act train=0 (encoder/adapter 100% frozen!)
        all_ags = self._all_existing()
        scout_acts = {}
        for idx, ag in enumerate(all_ags):
            ag.learning = bank_learning[idx] if idx < K else True
            b = ag._bundles[ag._attached_id]
            dneeds = np.zeros_like(needs) if ag.prev_needs is None or ag.prev_needs.shape != needs.shape else needs - ag.prev_needs
            prev = -1 if ag.prev_action is None or not 0 <= ag.prev_action < b.n_actions else ag.prev_action
            ag._L.pb_act(ag._c, ag._cbody[ag._attached_id], 0, prev, _p(senses), _p(dneeds), _p(ag.h), _p(ag.h_slow), _p(ag._hn), _p(ag._hsn))
            h, h_slow = ag._hn.copy(), ag._hsn.copy()
            region = b.lp.region(h_slow) if ag.learning else None
            bonus = np.array([b.lp.bonus(region, a_i) for a_i in range(b.n_actions)], dtype=np.float64) if region is not None else np.zeros(b.n_actions, dtype=np.float64)
            best = ag.scores(h, needs, bonus)
            ties = np.flatnonzero(best == best.max())
            scout_acts[idx] = int(ties[0] if len(ties) == 1 else ties[int(ag.rng.integers(len(ties)))])
            ag._pending = {"body_id": ag._attached_id, "h_prev": ag.h.copy(), "prev": prev, "dneeds": dneeds, "z": h, "region": region}
            ag.h, ag.h_slow, ag.prev_action, ag.prev_needs, ag.z, ag.region = h, h_slow, scout_acts[idx], needs, h, region

        if (pi_bank_total < 0.40 or j_hand) and self.steady_scout is not None:
            if j_hand:
                self.handover_steps += 1
            chosen = scout_acts[K + 1] if (self._fast_ready() and self.pi_route[-1] > self.pi_route[K]) else scout_acts[K]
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

    def _trigger_fast_scout(self, src_ag):
        super()._trigger_fast_scout(src_ag)
        self.ever_fast = True
        self._sync_frozen_and_heads()

    def _promote(self, use_fast_winner):
        super()._promote(use_fast_winner)
        if len(self.bank) > self.peak_k:
            self.peak_k = len(self.bank)
        if self.is_shared_trunk:
            self._freeze_trunk_now()
            self._sync_frozen_and_heads()

    def learn(self, obs_before, a, obs_after, phase_char="H"):
        dneeds_true = np.asarray(obs_after.needs, float) - np.asarray(obs_before.needs, float)
        self.recent_steps.append((obs_before, a, obs_after))

        if self.mu_dn is None:
            self.mu_dn = dneeds_true.copy()
        salient_event = float(np.linalg.norm(dneeds_true - self.mu_dn)) >= self.SALIENCE_THR
        self.mu_dn = 0.99 * self.mu_dn + 0.01 * dneeds_true

        K = len(self.bank)
        fast_ready = self._fast_ready()
        ags = self._active_models() if hasattr(self, "_active_models") else self._active_agents()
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
                if self.is_shared_trunk and (not self.trunk_frozen) and ((K >= 2) or (self.info_count >= 50 and self.pi_route[0] < 0.20)):
                    self._freeze_trunk_now()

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

                # Update gated handover status once per salient event
                if self.use_gated_handover:
                    if len(self.cov_k_ll) >= self.W_COV and K >= 2 and not any(len(r) != K for r in self.cov_k_ll) and self.pi_route[k_star] < 0.80:
                        mat = np.array(list(self.cov_k_ll), dtype=float)
                        _, cov_bank, j_gap = v24.jensen_stats(mat)
                        mean_s = float(np.mean(list(self.cov_s_ll)))
                        if (j_gap >= self.JENSEN_THR) and (mean_s > cov_bank):
                            self._hand_streak += 1
                        else:
                            self._hand_streak = 0
                        self._gated_handover_active = self._hand_streak >= 2
                    else:
                        self._hand_streak = 0
                        self._gated_handover_active = False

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
                    _, mxm, _ = v24.jensen_stats(mat)
                    mmix = float(np.mean(self.win_mix_ll))
                    ref = max(mmix, mxm)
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

        K_now = len(self.bank)
        head_source = None
        for k, ag in enumerate(self.bank):
            if ag.learning and ag._pending is not None:
                if (not salient_event) or (k < K and self.pi_route[k] >= 0.50) or (K_now == 1 and self.steady_scout is None):
                    ag.learn(obs_before, a, obs_after)
                    head_source = ag
                else:
                    ag._pending = None
                    ag.learning = False
        if self.steady_scout is not None and self.steady_scout._pending is not None:
            self.steady_scout.learn(obs_before, a, obs_after)
            if head_source is None:
                head_source = self.steady_scout
        if self.fast_active:
            if self.fast_scout._pending is not None:
                self.fast_scout.learn(obs_before, a, obs_after)
            if self.fast_steps < self.FAST_BURST_STEPS:
                v22.extra_replay_steps(self.fast_scout, 2)
            self.fast_steps += 1

        if self.is_shared_trunk and self.trunk_frozen:
            self._sync_frozen_and_heads(source_ag=head_source)

        self.step_count += 1
        return pred_ll

    def param_report(self):
        full_p = bob_full_params(self.bank[0])
        if self.arm == "shared_fac_v27":
            ctx_p = 1921
            trunk_p = full_p - ctx_p
        elif self.arm == "shared_own_v27":
            ctx_p = 3457
            trunk_p = full_p - ctx_p
        else:
            ctx_p = full_p
            trunk_p = 0
        scouts = 1 + (1 if self.ever_fast else 0)
        peak_tot = trunk_p + (self.peak_k + scouts) * ctx_p if self.is_shared_trunk else (self.peak_k + scouts) * full_p
        return dict(
            full_params=full_p,
            ctx_params=ctx_p,
            ctx_pct=round(100.0 * ctx_p / full_p, 2),
            peak_k=self.peak_k,
            peak_total_params=peak_tot,
            peak_adam_floats=peak_tot * 2,
            trunk_frozen_step=self.trunk_frozen_step,
        )


def make_learner(arm, w, seed):
    if arm in ("bank_v22", "v25_full", "oracle"):
        return v25.make_learner(arm, w, seed)
    return SharedBobV27Learner(arm, w, seed)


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

    if hasattr(learner, "param_report"):
        pr = learner.param_report()
    else:
        full_p = bob_full_params(learner.bank[0])
        pk = len(learner.bank)
        sc = 1 + (1 if getattr(learner, "triggers", []) else 0)
        pr = dict(full_params=full_p, ctx_params=full_p, ctx_pct=100.0, peak_k=pk, peak_total_params=(pk + sc) * full_p, peak_adam_floats=(pk + sc) * full_p * 2, trunk_frozen_step=-1)

    return dict(
        whole=round(whole, 2), back_20=round(back_20, 2), back_200s=round(back_200s, 2), new_20=round(new_20, 2),
        mean_life=round(float(np.mean(life_lens)) if life_lens else float(total_steps), 1),
        survival_pct=round(surv, 2), n_bites=int((bp >= 1).sum()),
        final_k=len(learner.bank), n_prom=len(learner.promotions),
        handover_steps=int(getattr(learner, "handover_steps", 0)),
        promotions=learner.promotions, ends=ends, sec=round(time.time() - t0, 2),
        **pr,
    )


def selftest():
    # 1. PARAM_BUDGET_CHECK
    for wn, exp_full, exp_fac_pct, exp_own_pct in (("hidden_two", 14317, 13.42, 24.15), ("hidden_four", 16653, 11.54, 20.76)):
        w = v23.make_world(wn)
        lf = SharedBobV27Learner("shared_fac_v27", w, seed=1)
        lo = SharedBobV27Learner("shared_own_v27", w, seed=1)
        pf, po = lf.param_report(), lo.param_report()
        assert pf["full_params"] == exp_full and pf["ctx_params"] == 1921 and abs(pf["ctx_pct"] - exp_fac_pct) < 0.02
        assert po["full_params"] == exp_full and po["ctx_params"] == 3457 and abs(po["ctx_pct"] - exp_own_pct) < 0.02
    print("PARAM_BUDGET_CHECK PASS")

    # 2. ZERO_TRUNK_DRIFT & SHARED_HEADS_IDENTICAL
    for arm in ("shared_fac_v27", "shared_own_v27"):
        w = v23.make_world("hidden_four")
        lrn = SharedBobV27Learner(arm, w, seed=1)
        obs = check_obs(w.reset(10), w)
        for _ in range(30):
            a = lrn.act(obs)
            nxt = check_obs(w.step(a), w)
            lrn.learn(obs, a, nxt)
            obs = check_obs(w.reset(11), w) if nxt.done else nxt
        lrn.steady_scout = v22.clone_fast_agent(lrn.bank[0], w, Config(), seed=2)
        lrn.bank.append(v22.clone_fast_agent(lrn.bank[0], w, Config(), seed=3))
        lrn.occ = np.array([1.0, 1.0])
        lrn.age_info = [100, 100]
        lrn.pi_route = np.array([0.05, 0.90, 0.05])
        lrn._freeze_trunk_now()
        lrn._trigger_fast_scout(lrn.bank[1])

        for _ in range(60):
            a = lrn.act(obs)
            nxt = check_obs(w.step(a), w)
            lrn.learn(obs, a, nxt)
            obs = check_obs(w.reset(12), w) if nxt.done else nxt

        for ag in lrn._all_existing():
            for k, v in lrn.enc_snap["gru"].items():
                assert np.array_equal(ag.encoder.gru.params[k], v)
            b = ag._bundles[ag._attached_id]
            for k, v in lrn.enc_snap["ad"].items():
                assert np.array_equal(b.adapter.params[k], v)
            if lrn.mod_snap is not None:
                for k, (p, _, _) in lrn.mod_snap.items():
                    assert np.array_equal(ag.model.params[k], p)
            for k, v in lrn.shared_heads_snap["action"].items():
                assert np.array_equal(b.heads.action.params[k], v)
            for k, v in lrn.shared_heads_snap["blind"].items():
                assert np.array_equal(b.heads.blind.params[k], v)
    print("ZERO_TRUNK_DRIFT & SHARED_HEADS_IDENTICAL PASS")

    # 3. GATED_HANDOVER_CHECK
    w = v23.make_world("hidden_four")
    lg = SharedBobV27Learner("full_v27_gated", w, seed=1)
    lg.steady_scout = v22.clone_fast_agent(lg.bank[0], w, Config(), seed=2)
    lg.bank.append(v22.clone_fast_agent(lg.bank[0], w, Config(), seed=3))
    lg.occ = np.array([1.0, 1.0])
    lg.age_info = [100, 100]
    for _ in range(10):
        lg.cov_k_ll.append(np.array([-0.5, -2.5]) if len(lg.cov_k_ll) % 2 == 0 else np.array([-2.5, -0.5]))
        lg.cov_s_ll.append(-0.4)
    lg.pi_route = np.array([0.85, 0.10, 0.05])
    obs0 = check_obs(w.reset(20), w)
    a_walk = lg.act(obs0)
    lg.learn(obs0, a_walk, obs0)  # initialize mu_dn = [0.0]
    # High confidence pi[k*] >= 0.80 -> must NOT trigger handover
    lg.pi_route = np.array([0.85, 0.10, 0.05])
    a0 = lg.act(obs0)
    obs_sal = Obs(obs0.senses.copy(), np.clip(obs0.needs - 0.345, 0.0, 1.0), False)
    lg.learn(obs0, a0, obs_sal)
    assert not lg._jensen_handover()
    # Low confidence pi[k*] < 0.80 for 2 salient events -> activates!
    for step_i in range(2):
        # Start confident on the opposite expert so the flip splits posterior ~50/50 (< 0.80)
        lg.pi_route = np.array([0.03, 0.94, 0.03]) if step_i == 0 else np.array([0.94, 0.03, 0.03])
        b_match = lg.bank[step_i % 2]._bundles[lg.bank[step_i % 2]._attached_id]
        b_miss = lg.bank[1 - (step_i % 2)]._bundles[lg.bank[1 - (step_i % 2)]._attached_id]
        b_match.head.params["lin_sn.b"][...] = -0.30
        b_miss.head.params["lin_sn.b"][...] = +0.20
        lg.steady_scout._bundles[lg.steady_scout._attached_id].head.params["lin_sn.b"][...] = -0.30
        a1 = lg.act(obs0)
        lg.learn(obs0, a1, obs_sal)
    assert lg._jensen_handover()
    print("GATED_HANDOVER_CHECK PASS")
    print("SELFTEST ALL PASS")


def cmd_line_a():
    arms = ("full_v27_gated", "shared_fac_v27", "shared_own_v27", "oracle")
    agg_all = {}
    for w in ("hidden_two", "hidden_four"):
        agg_all[w] = {}
        for arm in arms:
            rows = [run_eval_b(w, arm, s) for s in LINE_A_SEEDS]
            d = {k: float(np.mean([r[k] for r in rows])) for k in ("whole", "back_20", "new_20", "survival_pct", "final_k", "handover_steps", "sec")}
            agg_all[w][arm] = d
            print(f"line_a {w:12s} {arm:16s} wh={d['whole']:+6.2f} b20={d['back_20']:+6.2f} n20={d['new_20']:+6.2f} sv={d['survival_pct']:5.1f}% K={d['final_k']:.1f} hand={d['handover_steps']:4.0f} ({d['sec']:.1f}s)", flush=True)

    fg2, so2 = agg_all["hidden_two"]["full_v27_gated"], agg_all["hidden_two"]["shared_own_v27"]
    fg4, so4 = agg_all["hidden_four"]["full_v27_gated"], agg_all["hidden_four"]["shared_own_v27"]
    ok = (
        fg2["back_20"] >= 50.0 and fg2["survival_pct"] >= 60.0
        and so2["back_20"] >= 50.0 and so2["survival_pct"] >= 60.0
        and fg4["survival_pct"] >= 25.0 and fg4["whole"] >= 35.0
        and so4["survival_pct"] >= 25.0 and so4["whole"] >= 35.0
    )
    print(f"V27_LINE_A_PASS: {ok}", flush=True)
    if not ok:
        sys.exit(2)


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


def _lb95(arr):
    rng = np.random.default_rng(20261231)
    idx = rng.integers(0, len(arr), size=(10_000, len(arr)))
    means = arr[idx].mean(axis=1)
    return float(arr.mean()), float(np.percentile(means, 5.0))


def cmd_show():
    for w in WORLDS:
        print(f"\n=== evalB | {w} (32 seeds 980-1011) ===")
        data = {a: [json.loads(res_file(w, a, s).read_text()) for s in RACE_SEEDS] for a in ARMS}
        for a in ARMS:
            rows = data[a]
            print(
                f"  {a:18s}: wh {np.mean([r['whole'] for r in rows]):6.2f} b20 {np.mean([r['back_20'] for r in rows]):6.2f} "
                f"n20 {np.mean([r['new_20'] for r in rows]):6.2f} sv {np.mean([r['survival_pct'] for r in rows]):5.1f}% "
                f"K {np.mean([r['final_k'] for r in rows]):3.1f} ctx% {np.mean([r['ctx_pct'] for r in rows]):6.2f} "
                f"totP {np.mean([r['peak_total_params'] for r in rows]):7.0f} sec {np.mean([r['sec'] for r in rows]):5.1f}"
            )
        for sw in ("shared_fac_v27", "shared_own_v27"):
            mb, lbb = _lb95(np.array([r["back_20"] - o["back_20"] for r, o in zip(data[sw], data["full_v27_gated"])]))
            ms, lbs = _lb95(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data[sw], data["full_v27_gated"])]))
            print(f"    {sw:16s} - full_v27_gated (95% 1s): b20 {mb:+.2f} lb95={lbb:+.2f} {'NI_PASS' if lbb >= -5.0 else 'NI_FAIL'} | sv {ms:+.1f} lb95={lbs:+.1f} {'NI_PASS' if lbs >= -3.0 else 'NI_FAIL'}")
            cw = _ci(np.array([r["whole"] - o["whole"] for r, o in zip(data[sw], data["bank_v22"])]))
            cb = _ci(np.array([r["back_20"] - o["back_20"] for r, o in zip(data[sw], data["bank_v22"])]))
            cs = _ci(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data[sw], data["bank_v22"])]))
            print(f"    {sw:16s} - bank_v22       (99% 2s): wh {cw[0]:+.2f}[{cw[1]:+.2f},{cw[2]:+.2f}]{cw[3]} | b20 {cb[0]:+.2f}[{cb[1]:+.2f},{cb[2]:+.2f}]{cb[3]} | sv {cs[0]:+.1f}[{cs[1]:+.1f},{cs[2]:+.1f}]{cs[3]}")
        for rv in ("v25_full", "bank_v22"):
            cw = _ci(np.array([r["whole"] - o["whole"] for r, o in zip(data["full_v27_gated"], data[rv])]))
            cb = _ci(np.array([r["back_20"] - o["back_20"] for r, o in zip(data["full_v27_gated"], data[rv])]))
            cs = _ci(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data["full_v27_gated"], data[rv])]))
            print(f"    full_v27_gated   - {rv:14s} (99% 2s): wh {cw[0]:+.2f}[{cw[1]:+.2f},{cw[2]:+.2f}]{cw[3]} | b20 {cb[0]:+.2f}[{cb[1]:+.2f},{cb[2]:+.2f}]{cb[3]} | sv {cs[0]:+.1f}[{cs[1]:+.1f},{cs[2]:+.1f}]{cs[3]}")


def cmd_race(workers):
    jobs = [(w, a, s) for w in WORLDS for a in ARMS for s in RACE_SEEDS]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for job, sec in ex.map(run_job, jobs):
            print(f"{job[0]:15s} {job[1]:18s} {job[2]} {sec:5.1f}s", flush=True)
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
