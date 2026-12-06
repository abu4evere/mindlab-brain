# V2-10: learning a new world without losing the old one (FROZEN plan)

**Frozen 5 Dec 2026, the creator's "yes"** (after the round-table `roundtable_v210_2026-12-05.md`; the draft and its
history in `questions_draft.md`). Tag `V210-frozen`. Changes after this go into `amendment.md`, never here.

## Why
CX3 (`exam_crafter/CX3/findings.md`) showed the first real forgetting wall: BEST learning in Crafter with its own drive
lost its home skills (fresh-land survival 0.99 → 0.01) and learned to sleep. V2-3 had already tried naive replay of home
memories (1:1, stored returns, no correction): it collapsed in 16/16 seeds; its findings named the untested fix,
corrected replay or replay into the critic only. V2-10 tests that fix at the wall. The reward is left alone (the cheap
need is V2-11's question). Biology's analogue: replay of old experience during sleep while new learning goes on.

## Setting
Exactly CX3's ADAPT (`exam_crafter/cx3.py`): BEST copies 1-8 (V2-8), CX2's bridge, eyes and hand, the drive reward
(10 × the drop in hunger² + tiredness², 0.05 × curiosity, the drive 2 at death), A2C on 64-decision segments, segments
closed at every death and timeout, 250k Crafter steps per run, Crafter seeds 400000 + 10,000 s + life, checkpoints at
0 / 50k / 150k / 250k steps.

## Arms (8 seeds each); after every Crafter update, one more update of the same size:
| arm | the extra update | role |
|---|---|---|
| **FREE** | none | the baseline (CX3's ADAPT rule, rerun on the same machines) |
| **REPLAY-IS** | a 64-decision segment of BEST's own **home** life, V-trace targets, actor + critic | the test |
| **CRAFTER-REPLAY** | a 64-decision segment of the run's own **recent Crafter** experience, V-trace, actor + critic | the content sham |
| **CRITIC-REPLAY** | a home segment as REPLAY-IS, V-trace targets, **critic only** (no actor or entropy term) | secondary |

**V-trace** (Espeholt et al. 2018, IMPALA), with ρ̄ = c̄ = 1, the published defaults, fixed: π and V from the live
brain; μ the stored probability of the stored action; ρ_t = c_t = min(1, π(a_t)/μ(a_t)); δ_t = ρ_t (r_t + γ V_{t+1} −
V_t); v_t − V_t = δ_t + γ c_t (v_{t+1} − V_{t+1}); the actor's advantage ρ_t (r_t + γ v_{t+1} − V_t); the critic
regresses on v_t; the segment's tail is bootstrapped with the live value of the next stored decision of the same life,
or 0 where the life ended. The update is otherwise the brain's own A2C update (the same learning rate, entropy term and
gradient clip). γ is the brain's own.

**The home bank** (built once per seed, before any Crafter data, with learning off): BEST seed s lives whole home lives
(W3r's RM world as V2-8/V2-9 test it, reflexes on, no bump lessons) on lands 87,000,000 + 1,000 s + i (disjoint from
every test land) until at least 20,000 decisions are stored (V2-3's buffer size). Every decision is stored with its
map, levels, cell, the action taken (after the reflexes, as V2-3/V2-9 learn from it), the brain's full action
probabilities, the home learning reward (`R3.reward("D3", ...)`, the one V2-9 learns from) and the end-of-life flag.
Where a reflex overrode the brain, μ is still the brain's probability of the action taken (a named limit: the reflex
was the real behaviour; ρ is clipped at 1).

**The Crafter bank:** the run's own last 20,000 decisions (first in, first out), stored at the moment each decision's
reward is known, with the probabilities at the moment of acting. Replay starts once it holds 640 decisions; until then
the arm updates as FREE (logged).

**Sampling:** a segment starts at a uniformly drawn stored decision (the whole bank) and runs up to 64 decisions,
stopping early at the end of that life. Random numbers from the run's own generator (seed [20261205, s, 9]).

## Measures
1. **Primary (keeping):** home fresh-land survival at 250k (V2-7's BARE battery, body column, 50 lives, as CX3):
   REPLAY-IS − FREE, paired by seed, bootstrap over the 8 seeds (10,000 resamples, seed 0). **A keep if the lower end
   > 0 AND the lower end of REPLAY-IS − BEST ≥ −0.10** (BEST's own battery rerun with this study's code).
2. **Content:** REPLAY-IS − CRAFTER-REPLAY on the same measure; the home memories matter if the lower end > 0.
3. **Key secondary (learning):** the Crafter reachable score (CX3's 8 achievements) at each checkpoint, frozen evals of
   200 lives (Crafter seeds 300001-300200), each arm − FREE and − BEST at 0k, two-level bootstrap (seeds, then lives;
   2,000, seed 0); and the 22-score.
4. **Secondaries:** CRITIC-REPLAY − FREE and − REPLAY-IS (home, Crafter); A5s and R2 (V2-7's battery) and the full
   8-test Bob Profile at 250k for every arm; weight drift; the sleep share and cells visited per checkpoint; replay
   diagnostics: mean ρ, the share of ρ clipped, the effective sample size per segment, KL(BEST ‖ arm) on 2,000 bank
   states, the gradient cosine between the Crafter update and the replay update (every 25th update).
5. **Priority rule:** if REPLAY-IS's sleep share at 250k is not below FREE's (paired, bootstrap lower end of FREE −
   REPLAY-IS > 0), the value study (V2-11) comes next, whatever the primary says.

## Expected (the assistant, before data)
REPLAY-IS keeps home much better than FREE: 65%. REPLAY-IS beats CRAFTER-REPLAY: 60%. REPLAY-IS better in Crafter
than FREE: 35%. CRITIC-REPLAY keeps home: 30%.

## Method
Checks before data; the analysis script committed before data; a blind recompute by a fresh session before the findings
are final; every machine recorded; outputs committed. Runs on Oracle and Google (never GitHub Actions). Cost about 8M
Crafter steps + 128 checkpoint evals + home tests; everything downloaded before ~15 Dec.

## Limits (named now)
One new world (Crafter through CX2's bridge); one replay ratio (1:1); the reward unchanged (sleep may still win);
retention shown is retention while replaying, not proof against forgetting without it; 8 seeds.
