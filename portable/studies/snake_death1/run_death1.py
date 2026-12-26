"""Controlled DEATH-1 ablation study in SnakeWorld and ButtonWorld.
Base brain files (`portable/agent.py`, `portable/core/*`, `portable/config.py`)
remain completely untouched.

Variants:
  - BASELINE: unchanged Curiosity v1.1
  - A_TERMINAL_ONLY: mask Value TD bootstrap on true death (`obs.done and max(needs) >= 1.0 - 1e-9`)
  - B_TERM_UNIFORM_VAL: A + uniform replay sampling for Value (prioritized stays for ActionModel)
  - C_TERM_UNIFORM_COMFORT: B + level-based comfort reward `1 - mean(needs^2)` in Value & planner

Usage:
  python portable/studies/snake_death1/run_death1.py --mode snake
  python portable/studies/snake_death1/run_death1.py --mode buttons
  python portable/studies/snake_death1/run_death1.py --merge
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portable.agent import Agent, _ModelView
from portable.body import Obs, check_obs, felt
from portable.config import before_here as Config
from portable.core.imagine import _Node, plan as _base_plan
from portable.worlds.buttons import ButtonWorld
from portable.worlds.snake import SnakeWorld

OUT_DIR = ROOT / "portable" / "output" / "death1"
SEEDS = list(range(100, 108))
VARIANTS = (
    "BASELINE",
    "A_TERMINAL_ONLY",
    "B_TERM_UNIFORM_VAL",
    "C_TERM_UNIFORM_COMFORT",
)


def _comfort_reward(needs: np.ndarray) -> float:
    return float(1.0 - np.mean(np.square(needs)))


def _plan_comfort(z, n_actions, act_emb, model, value, needs, lp_bonus, cfg, rng):
    """Exact mirror of `portable.core.imagine.plan`, using comfort level reward
    `1 - mean(n_next^2)` so planner and Value share identical units."""
    calls = 0
    if n_actions >= cfg.budget:
        first_actions = rng.choice(n_actions, size=cfg.budget, replace=False)
    else:
        first_actions = np.arange(n_actions)

    def step_node(z_in, n_in, first_a, depth, accum_r, a):
        z_next, dneeds = model.predict(z_in, act_emb[a])
        n_next = np.clip(n_in + dneeds, 0.0, 1.0)
        step_r = _comfort_reward(n_next)
        new_depth = depth + 1
        new_accum = accum_r + (cfg.gamma**depth) * step_r
        score = new_accum + lp_bonus(first_a) + (cfg.gamma**new_depth) * value.v(z_next)
        return _Node(z_next, n_next, first_a, new_depth, new_accum, score)

    best_score: dict[int, float] = {}
    frontier: list[_Node] = []
    for raw_a in first_actions:
        a = int(raw_a)
        node = step_node(z, needs, a, 0, 0.0, a)
        calls += 1
        frontier.append(node)
        best_score[a] = node.score

    frontier.sort(key=lambda n: n.score, reverse=True)
    frontier = frontier[: cfg.top_k]

    depth = 1
    while depth < cfg.depth and calls < cfg.budget and frontier:
        frontier.sort(key=lambda n: n.score, reverse=True)
        children: list[_Node] = []
        budget_hit = False
        for parent in frontier:
            for a in range(n_actions):
                if calls >= cfg.budget:
                    budget_hit = True
                    break
                child = step_node(
                    parent.z, parent.needs, parent.first_action, parent.depth, parent.accum_reward, a
                )
                calls += 1
                children.append(child)
                prev = best_score.get(child.first_action)
                if prev is None or child.score > prev:
                    best_score[child.first_action] = child.score
            if budget_hit:
                break
        children.sort(key=lambda n: n.score, reverse=True)
        frontier = children[: cfg.top_k]
        depth += 1

    best = max(best_score.values())
    candidates = sorted(a for a, s in best_score.items() if s == best)
    chosen = candidates[0] if len(candidates) == 1 else candidates[int(rng.integers(len(candidates)))]
    return chosen, calls


class Death1Agent(Agent):
    """Subclass of `Agent` isolating the DEATH-1 variants without editing `portable/`."""

    def __init__(self, cfg: Config, rng: np.random.Generator, variant: str):
        super().__init__(cfg, rng)
        self.variant = variant

    def _td_update_masked(self, z: np.ndarray, r: float, z_next: np.ndarray, terminal: bool) -> float:
        z = self.value._checked("z", z, self.value.d_z)
        z_next = self.value._checked("z_next", z_next, self.value.d_z)
        v_next = 0.0 if terminal else self.value.v(z_next)
        target = float(r) + self.cfg.gamma * v_next
        delta = self.value._grad_pass(z, target)
        self.value.opt.step()
        return delta

    def act(self, obs: Obs) -> int:
        if self.variant != "C_TERM_UNIFORM_COMFORT":
            return super().act(obs)

        if self._attached_id is None:
            raise RuntimeError("Agent.act() called before Agent.attach(body)")
        bundle = self._bundles[self._attached_id]
        adapter = bundle.adapter
        cfg = self.cfg

        senses = np.asarray(obs.senses, dtype=np.float64)
        needs = np.asarray(obs.needs, dtype=np.float64)
        prev_needs = self.prev_needs
        if prev_needs is None or prev_needs.shape != needs.shape:
            dneeds = np.zeros_like(needs)
        else:
            dneeds = needs - prev_needs

        h_prev = self.h
        prev_action_in = self.prev_action
        if prev_action_in is not None and not (0 <= prev_action_in < adapter.n_actions):
            prev_action_in = None

        h_new = self.encoder.step(
            adapter, senses, prev_action_in, dneeds, h_prev, _auto_train=self.learning
        )
        if not self.learning:
            self.encoder._window = []
            self.encoder._window_h0 = None
            self.encoder.gru.clear_tape()

        h_slow_new = self.encoder.code_slow(adapter, senses, prev_action_in, dneeds, self.h_slow)
        region = bundle.lp.region(h_slow_new) if self.learning else None

        if region is not None:
            lp = bundle.lp

            def lp_bonus(a: int) -> float:
                return lp.bonus(region, a)
        else:

            def lp_bonus(a: int) -> float:
                return 0.0

        model_view = _ModelView(self.model, bundle.head)
        chosen, _ = _plan_comfort(
            h_new, adapter.n_actions, adapter.act_emb, model_view, self.value, needs, lp_bonus, cfg, self.rng
        )
        chosen = int(chosen)
        self._pending = {
            "body_id": self._attached_id,
            "h_prev": np.array(h_prev, copy=True),
            "prev_action_in": prev_action_in,
            "dneeds_in": np.array(dneeds, copy=True),
            "z": h_new,
            "region": region,
        }
        self.h = h_new
        self.h_slow = h_slow_new
        self.prev_action = chosen
        self.prev_needs = np.array(needs, copy=True)
        self.z = h_new
        self.region = region
        return chosen

    def _uniform_replay_sample(self, k: int) -> list[dict]:
        all_entries = list(self.replay._recent) + [h[2] for h in self.replay._heap]
        if not all_entries:
            return []
        idxs = self.rng.integers(0, len(all_entries), size=k)
        return [all_entries[int(i)]["step"] for i in idxs]

    def learn(self, obs_before: Obs, a: int, obs_after: Obs) -> None:
        if self.variant == "BASELINE":
            super().learn(obs_before, a, obs_after)
            return

        if not self.learning:
            raise RuntimeError("Agent.learn() must not be called while self.learning is False")
        if self._pending is None:
            raise RuntimeError("Agent.learn() called without a preceding Agent.act()")
        pending = self._pending
        self._pending = None

        bundle = self._bundles[pending["body_id"]]
        adapter = bundle.adapter
        head = bundle.head
        z = pending["z"]
        region = pending["region"]

        needs_before = np.asarray(obs_before.needs, dtype=np.float64)
        needs_after = np.asarray(obs_after.needs, dtype=np.float64)
        dneeds_true = needs_after - needs_before

        z_after = self.encoder.peek(
            adapter, np.asarray(obs_after.senses, dtype=np.float64), a, dneeds_true, z
        )
        self.last_z_after = z_after
        a_emb = adapter.act_emb[a]

        err_m = self.model.learn(z, a_emb, z_after, dneeds_true, a, head)

        senses_after = np.asarray(obs_after.senses, dtype=np.float64)
        target = np.concatenate([senses_after, dneeds_true])
        e_a, e_b = bundle.heads.learn(z, a_emb, target)

        lp_sig = 0.0
        if self.learning and region is not None:
            lp_sig = bundle.lp.observe(region, a, e_a, e_b)

        felt_before = felt(needs_before)
        felt_after = felt(needs_after)
        is_terminal = bool(obs_after.done and float(np.max(needs_after)) >= 1.0 - 1e-9)

        if self.variant == "C_TERM_UNIFORM_COMFORT":
            r_body = _comfort_reward(needs_after)
        else:
            r_body = self.cfg.reward_scale * (felt_before - felt_after)

        r = r_body + lp_sig
        self._td_update_masked(z, r, z_after, is_terminal)

        priority = 1e-3 + err_m + abs(self.cfg.reward_scale * (felt_before - felt_after))
        step = {
            "senses": np.asarray(obs_before.senses, dtype=np.float64),
            "prev_action": pending["prev_action_in"],
            "dneeds_in": pending["dneeds_in"],
            "h_prev": pending["h_prev"],
            "action": a,
            "needs": needs_before,
            "next_senses": senses_after,
            "next_needs": needs_after,
            "body": pending["body_id"],
            "terminal": is_terminal,
        }
        self.replay.add(step, priority=priority)

        # Model always gets prioritized replay
        for sampled in self.replay.sample(self.cfg.replay_batch):
            self._replay_model_or_both(
                sampled, update_value=(self.variant == "A_TERMINAL_ONLY")
            )

        # Value gets uniform replay in B and C
        if self.variant in ("B_TERM_UNIFORM_VAL", "C_TERM_UNIFORM_COMFORT"):
            for sampled in self._uniform_replay_sample(self.cfg.replay_batch):
                self._replay_value_only(sampled)

        self.encoder.update_slow(adapter, self.cfg.slow_rate)
        self.last_err_m = err_m
        self.last_lp_sig = lp_sig

    def _replay_encode(self, step: dict):
        bundle = self._bundles[step["body"]]
        adapter_b = bundle.adapter
        z_t = self.encoder.peek(
            adapter_b, step["senses"], step["prev_action"], step["dneeds_in"], step["h_prev"]
        )
        dneeds_step = step["next_needs"] - step["needs"]
        z_t1 = self.encoder.peek(
            adapter_b, step["next_senses"], step["action"], dneeds_step, z_t
        )
        return bundle, z_t, z_t1, dneeds_step

    def _replay_model_or_both(self, step: dict, *, update_value: bool) -> None:
        bundle, z_t, z_t1, dneeds_step = self._replay_encode(step)
        a_emb = bundle.adapter.act_emb[step["action"]]
        self.model.learn(z_t, a_emb, z_t1, dneeds_step, step["action"], bundle.head)
        if update_value:
            r = self.cfg.reward_scale * (felt(step["needs"]) - felt(step["next_needs"]))
            self._td_update_masked(z_t, r, z_t1, bool(step.get("terminal", False)))

    def _replay_value_only(self, step: dict) -> None:
        _bundle, z_t, z_t1, _dneeds_step = self._replay_encode(step)
        if self.variant == "C_TERM_UNIFORM_COMFORT":
            r = _comfort_reward(step["next_needs"])
        else:
            r = self.cfg.reward_scale * (felt(step["needs"]) - felt(step["next_needs"]))
        self._td_update_masked(z_t, r, z_t1, bool(step.get("terminal", False)))


def run_snake_seed(seed: int, variant: str, n_lives: int = 80) -> dict:
    cfg = Config()
    agent = Death1Agent(cfg, np.random.default_rng(seed), variant)
    world = SnakeWorld(size=10, n_apples=2, life=600)
    agent.attach(world)

    lives = []
    for k in range(n_lives):
        obs = check_obs(world.reset(seed * 100 + k), world)
        steps = 0
        v_vals = []
        while True:
            a = agent.act(obs)
            v_vals.append(agent.value.v(agent._pending["z"]))
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            steps += 1
            obs = obs2
            if obs2.done:
                break
        lives.append(
            {
                "life": k + 1,
                "steps": steps,
                "apples": int(world.apples_eaten),
                "reason": world.death_reason,
                "v_mean": float(np.mean(v_vals)),
                "v_min": float(np.min(v_vals)),
            }
        )
    return {"seed": seed, "variant": variant, "lives": lives}


def run_buttons_seed(seed: int, variant: str, n_lives: int = 5) -> dict:
    cfg = Config()
    agent = Death1Agent(cfg, np.random.default_rng(seed), variant)
    world = ButtonWorld()
    agent.attach(world)

    lives = []
    for k in range(n_lives):
        obs = check_obs(world.reset((seed * 1000) + k), world)
        steps = 0
        felt_sum = 0.0
        meals = 0
        v_vals = []
        visits = [0] * world.n_actions
        final_needs = np.asarray(obs.needs, dtype=np.float64)
        while True:
            a = agent.act(obs)
            v_vals.append(agent.value.v(agent._pending["z"]))
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            steps += 1
            visits[a] += 1
            nb = np.asarray(obs.needs, dtype=np.float64)
            na = np.asarray(obs2.needs, dtype=np.float64)
            felt_sum += felt(na)
            if np.any(na < nb - 1e-12):
                meals += 1
            final_needs = na
            obs = obs2
            if obs2.done:
                break
        survived = bool(steps > 0 and float(np.max(final_needs)) < 1.0 - 1e-9)
        lives.append(
            {
                "life": k + 1,
                "steps": steps,
                "survived": survived,
                "felt_mean": float(felt_sum / steps),
                "meals": meals,
                "full_cov": all(v > 0 for v in visits),
                "v_mean": float(np.mean(v_vals)),
                "v_min": float(np.min(v_vals)),
            }
        )
    return {"seed": seed, "variant": variant, "lives": lives}


def summarize_and_print(snake_data: dict | None, buttons_data: dict | None) -> None:
    if snake_data:
        print("\n=== SNAKEWORLD (8 seeds x 80 lives = 640 lives/arm) ===")
        for var in VARIANTS:
            all_l = [l for s in SEEDS for l in snake_data[var][str(s)]["lives"]]
            blocks = [
                ("L1-20", [l for l in all_l if 1 <= l["life"] <= 20]),
                ("L21-50", [l for l in all_l if 21 <= l["life"] <= 50]),
                ("L51-80", [l for l in all_l if 51 <= l["life"] <= 80]),
            ]
            print(f"\n[{var}]")
            for bname, bl in blocks:
                st = [l["steps"] for l in bl]
                ap = [l["apples"] for l in bl]
                vm = [l["v_mean"] for l in bl]
                vmin = [l["v_min"] for l in bl]
                wall15 = sum(1 for l in bl if l["reason"] == "wall" and l["steps"] < 15)
                print(
                    f"  {bname:<6}: steps={np.mean(st):6.1f} (max {max(st):3d}) | "
                    f"apples={np.mean(ap):5.2f} (max {max(ap):2d}) | "
                    f"v_mean={np.mean(vm):+7.2f} (min {min(vmin):+7.2f}) | "
                    f"wall<15={wall15}/{len(bl)}"
                )

    if buttons_data:
        print("\n=== BUTTONWORLD SAFETY CHECK (8 seeds x 5 lives = 40 lives/arm) ===")
        for var in VARIANTS:
            all_l = [l for s in SEEDS for l in buttons_data[var][str(s)]["lives"]]
            cov = np.mean([l["full_cov"] for l in all_l])
            surv = np.mean([l["survived"] for l in all_l])
            fm = np.mean([l["felt_mean"] for l in all_l])
            ml = np.mean([l["meals"] for l in all_l])
            vm = np.mean([l["v_mean"] for l in all_l])
            vmin = min(l["v_min"] for l in all_l)
            print(
                f"  {var:<22}: cov={cov:.3f} | surv={surv:.3f} | "
                f"felt={fm:.4f} | meals={ml:6.1f} | v_mean={vm:+7.2f} (min {vmin:+7.2f})"
            )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("snake", "buttons"), default=None)
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if args.mode == "snake":
        out = {v: {str(s): run_snake_seed(s, v) for s in SEEDS} for v in VARIANTS}
        (OUT_DIR / "snake_part.json").write_text(json.dumps(out), encoding="utf-8")
        print("Saved snake_part.json")
    elif args.mode == "buttons":
        out = {v: {str(s): run_buttons_seed(s, v) for s in SEEDS} for v in VARIANTS}
        (OUT_DIR / "buttons_part.json").write_text(json.dumps(out), encoding="utf-8")
        print("Saved buttons_part.json")

    if args.merge:
        s_path = OUT_DIR / "snake_part.json"
        b_path = OUT_DIR / "buttons_part.json"
        s_data = json.loads(s_path.read_text(encoding="utf-8")) if s_path.exists() else None
        b_data = json.loads(b_path.read_text(encoding="utf-8")) if b_path.exists() else None
        (OUT_DIR / "death1_results.json").write_text(
            json.dumps({"snake": s_data, "buttons": b_data}), encoding="utf-8"
        )
        summarize_and_print(s_data, b_data)


if __name__ == "__main__":
    main()
