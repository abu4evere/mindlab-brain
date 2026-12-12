# V2-16: Hunger that remembers (FROZEN PLAN)

**Frozen** 11 Dec 2026 (tag V216-frozen). **Sign-off: the creator, 11 Dec 2026 (received before 23:53 EST, the clock
read when this file was started): "ok go ahead"**, after the assistant's report of the round-table's verdict and the
proposed changes (`roundtable_v216_2026-12-11.md`). The draft (`questions_draft.md`) is the history; **this file is the
binding plan**. Code and the frozen analysis come after this tag and before any data.

## Question
If Bob gets a **slow memory of hunger** (a tiny predictor that learns from his own life how much hungrier than usual he
will be over the next few hundred steps, and whose prediction he feels as hunger now), does he **fill up before a warned
winter**, is it **anticipation** (tied to the warning), and does it **add to plain adult learning**?

## Why (short)
V2-15 (final): adult learning ate a little more everywhere (not anticipation); a longer discount made things worse; a
written rule showed the body can fill up. The wall is credit over a 165-365-step gap. The creator (10 Dec): pain is the
teacher, and people learn to feel hungry ahead of need.

## World, lands, seeds, comparison arms
V2-15's exactly: world W (two winters of L = 165 at random times, each after a 200-step autumn with the season sense a),
world U (the same sense at times unrelated to winter), probes AO and WO, test lands W 996001-050, U 995001-050, home
battery as V2-9. FROZEN, RULE, FREE and FREE-U are V2-15's final outputs (no new runs).

## The new part
- **Predictor input** (Bob's own body, all in [0, 1]): x = (1, s, f, c, a, e) with s the hunger deficit, f fatigue, c
  curiosity, a the season sense, and **e = max(0, E - 150) / 50, fullness** (Gemini; so filling up can lower it).
- **Learning (every step, from birth of adult learning):** V(x) = w . x, w (6 numbers) starting at 0; TD(0) on the hunger
  deficit: delta = s_t + 0.995 V(x_t+1) - V(x_t), w += 0.01 delta x_t; at death the next value is 0.
- **Baseline (unanimous):** Vbar, a running mean of V with time constant 5,000 steps (Vbar += (V - Vbar) / 5000).
- **Felt as hunger:** h = 0.005 max(0, V(x) - Vbar); the brain reads **s_eff = min(1, max(s, h))** in place of s,
  everywhere the brain reads levels (its planner's value map and its actor/critic). **The learning reward is unchanged**
  (the real drive drop).
- At test the predictor and Vbar are frozen with the brain (as the brain's weights are).
- Everything else is V2-15's FREE: BEST's kept copies, Wa (starting at 0), 1M adult steps, discount 0.97, 64-step
  segments bootstrapped from the critic, bump lessons, reflexes on, surprise rule off, BEST's learning rate.

## Arms (16 seeds)
| arm | world while learning |
|---|---|
| **ANTIC** | W |
| **ANTIC-U** | U (the anticipation control) |
Snapshots at 250k / 500k / 750k (brain and predictor), tested on W.

## Measures (as V2-15; per seed mean over 50 test lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples)
- **P1 fill-up:** energy at winter onset, ANTIC - FROZEN, lower end above +10.
- **P2 anticipation:** season signature, ANTIC (W) - ANTIC-U (U), lower end above 0.
- **P3 it matters:** alive past the last winter, ANTIC - FROZEN, lower end above 0.
- **P4 it adds (GPT):** energy at winter onset, ANTIC - FREE (V2-15), lower end above 0.
- **YES = P1, P2, P3 and P4 all pass.**
- **Key secondaries:** probes (AO energy at autumn end and WO energy at winter onset, ANTIC - FROZEN; anticipation by
  probes = AO's gain above 0 and above WO's); the **predictor diagnostics** (the learned weight on a; h with a = 1 minus
  h with a = 0 in calm states s = 0, e = 0, using each arm's saved predictor, ANTIC vs ANTIC-U; mean h in the last 50
  autumn steps before a winter vs at other times, in test lives); ANTIC - FREE on P3; lifespan in W; the no-loss gate vs
  FROZEN (home lower end above -0.03; A5s and R2 above -0.05) and vs FREE; the curve rule (if P1 still rises 750k -> 1M,
  lower end above 0, a NO reads inconclusive).
- **The home battery** runs with the predictor on (at home a = 0; the brain reads s_eff as everywhere).

## Predictions (before data)
The predictor learns a positive weight on a in W: about 75%; in U about 20%. ANTIC fills up (P1): about 45%. P2 given P1:
about 60%. P4: about 50%. Full YES: about 20%.

## Limits recorded now
TD(0) (no eligibility trace) on a linear predictor; gamma_slow 0.995 and the 5,000-step baseline are chosen, not
anchored; the coupling "expected extra hunger is felt as hunger" is built in (the behaviour is not).

## Machines
ANTIC on the Oracle VM (as V2-15's FREE), ANTIC-U on the Google VM (as FREE-U). Never GitHub. Download before ~15 Dec.
