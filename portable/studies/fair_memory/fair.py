"""The fair test of the memory of v27 beside today's Bob (design/fair_memory_v1.md). Nothing of v22 to v27 is changed; every bite and every death is written down.
  python fair.py time | run WORKERS | one WORLD ARM BOB STEPS_SHARE"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "portable/studies/outside")]
import bob_bank_v22 as v22  # noqa: E402
import bob_drar_v23 as v23  # noqa: E402
import bob_shared_v27 as v27  # noqa: E402
from portable.body import check_obs  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

OUT = ROOT / "portable/output/fair_memory"
BOBS = range(71_000_000, 71_000_024)
RULE, STILL, HANDS = ("hidden_two", "hidden_four", "visual_two"), ("snake", "buttons"), ("snake_hands",)
WORLDS = RULE + HANDS + STILL
ARMS = ("today", "today_more", "forgets", "no_keep", "copies", "bank", "shared", "told")
PLAN = {"hidden_two": "HAHAHA", "visual_two": "HAHAHA", "hidden_four": "HABHCABCHA", "snake_hands": "HAHAHA", "snake": "HHHHHH", "buttons": "HHHHHH"}


class TurnedHands(SnakeWorld):
    """Snake whose left and right turns are swapped while `swapped`: nothing he sees or feels says so."""
    swapped = False

    def step(self, a):
        return super().step(2 - a if self.swapped else a)


class More(v22.BobBankLearner):
    """Today's Bob who relives three times as much after every step: as much learning as the memory gets, and nothing else."""

    def learn(self, before, a, after, phase_char="H"):
        x = super().learn(before, a, after, phase_char)
        v22.extra_replay_steps(self.bank[0], 2)
        return x


class NoKeep(v27.SharedBobV27Learner):
    """The whole machine of v27, which notices and starts fresh scouts, but never keeps a second brain."""

    def _promote(self, use_fast_winner):
        self.last_prom_info = self.info_count
        self.promotions.append(self.step_count)


class Copies:
    """The simplest way to keep: today's Bob leaves a still copy of himself every 1,000 steps (the last seven stay). When something he feels surprises him, all of them are
    asked what they would have expected; if one has lately been clearly better than he is, he goes on from that copy. The numbers are those of v27 (.08, .10, .25)."""
    EVERY, MOST, SALIENT, SIGMA, BETTER, NEEDED = 1000, 7, .08, .10, .25, 2

    def __init__(self, w, bob):
        self.w, self.bob, self.step_count, self.mu, self.promotions = w, bob, 0, None, []
        self.me = v22.FastAgent(v22.Config(), np.random.default_rng([bob, 1]))
        self.me.attach(w)
        self.bank, self.late, self.streak = [self.me], [0.0], 0

    def act(self, obs, phase_char="H"):
        for g in self.bank:
            g.learning = g is self.me
            a = g.act(obs)
            if g is self.me:
                mine = a
        for g in self.bank:
            g.prev_action = mine
        return mine

    def learn(self, before, a, after, phase_char="H"):
        d = np.asarray(after.needs, float) - np.asarray(before.needs, float)
        self.mu = d.copy() if self.mu is None else self.mu
        if np.linalg.norm(d - self.mu) >= self.SALIENT and len(self.bank) > 1:
            fit = [max(-.5 * float((((v22.predict_dneeds(g, a) - d) / self.SIGMA) ** 2).sum()), -5.0) for g in self.bank]
            self.late = [.8 * x + .2 * y for x, y in zip(self.late, fit)]
            best = int(np.argmax(self.late))
            self.streak = self.streak + 1 if self.late[best] - self.late[0] >= self.BETTER else 0
        self.mu = .99 * self.mu + .01 * d
        self.me.learn(before, a, after)
        for g in self.bank[1:]:
            g._pending = None
        self.step_count += 1
        if self.streak >= self.NEEDED:
            best = int(np.argmax(self.late))
            self.me = self.bank[0] = self.twin(self.bank[best])
            self.late, self.streak = [self.late[best]] + self.late[1:], 0
            self.promotions.append(self.step_count)
        if self.step_count % self.EVERY == 0:
            self.bank.append(self.twin(self.me)); self.late.append(self.late[0])
            if len(self.bank) > self.MOST + 1:
                del self.bank[1], self.late[1]

    def twin(self, g):
        return v22.clone_fast_agent(g, self.w, v22.Config(), seed=self.bob * 100 + self.step_count)


def make_world(world):
    return {"snake": SnakeWorld, "buttons": ButtonWorld, "snake_hands": TurnedHands}[world]() if world not in RULE else v23.make_world(world)


def make_bob(arm, w, bob):
    if arm in ("today", "today_more"):
        return (v22.BobBankLearner if arm == "today" else More)("today_bob", w, bob)
    if arm == "forgets":
        return v22.BobBankLearner("recent_bob", w, bob)
    if arm == "copies":
        return Copies(w, bob)
    if arm == "no_keep":
        return NoKeep("full_v27_gated", w, bob)
    return v27.make_learner({"bank": "full_v27_gated", "shared": "shared_own_v27", "told": "oracle"}[arm], w, bob)


def live(world, arm, bob, share=1.0):
    t0, w, plan = time.time(), make_world(world), PLAN[world]
    ends = np.cumsum((np.random.default_rng([bob, 55]).integers(1500, 2501, len(plan)) * share).astype(int)).tolist()
    him, phase, life, born = make_bob(arm, w, bob), -1, 0, 0
    bites, deaths, obs, had = [], [], None, 0
    for t in range(ends[-1]):
        now = int(np.searchsorted(ends, t, "right"))
        if now != phase:
            phase = now
            if world in RULE:
                v23.apply_phase_rule(world, w, plan[phase])
            elif world in HANDS:
                w.swapped = plan[phase] == "A"
        if obs is None:
            obs, born, had = check_obs(w.reset(bob * 10000 + life), w), t, 0
        a = him.act(obs, phase_char=plan[phase])
        new = check_obs(w.step(a), w)
        him.learn(obs, a, new, phase_char=plan[phase])
        if world in RULE:
            good = v23.is_good_bite(world, w)
            if good is not None:
                bites.append((t, phase, int(good)))
        elif world == "buttons":
            if new.needs[0] < obs.needs[0] - 1e-9:
                bites.append((t, phase, 1))
        elif w.apples_eaten > had:
            had = w.apples_eaten
            bites.append((t, phase, 1))
        if new.done:
            deaths.append((t, phase, t + 1 - born, int(new.needs[0] >= 1 - 1e-9)))
            life, obs = life + 1, None
        else:
            obs = new
    return dict(world=world, arm=arm, bob=bob, plan=plan, ends=ends, bites=bites, deaths=deaths, brains=len(him.bank), kept_at=[int(x) if np.isscalar(x) else str(x) for x in him.promotions], sec=round(time.time() - t0, 1))


def job(x):
    world, arm, bob = x
    f = OUT / world / arm / f"{bob}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        r = live(world, arm, bob)
        f.write_text(json.dumps(r))
        return x, r["sec"]
    return x, 0


def jobs():
    return [(w, a, b) for b in BOBS for w in WORLDS for a in ARMS if not (a == "told" and w in STILL)]


if __name__ == "__main__":
    if sys.argv[1] == "one":
        r = live(sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]))
        g = [b[2] for b in r["bites"] if b[1] >= 1]
        print(f"{r['world']:12s}{r['arm']:11s} steps {r['ends'][-1]} bites {len(r['bites'])} good {np.mean(g) if g else 0:.2f} deaths {len(r['deaths'])} starved {sum(d[3] for d in r['deaths'])} brains {r['brains']} sec {r['sec']}", flush=True)
    if sys.argv[1] == "run":
        todo, t0 = jobs(), time.time()
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for n, f in enumerate(as_completed([ex.submit(job, x) for x in todo]), 1):
                x, s = f.result()
                if n % 12 == 0 or n == len(todo):
                    print(time.strftime("%H:%M"), n, "of", len(todo), *x, s, flush=True)
        print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)
