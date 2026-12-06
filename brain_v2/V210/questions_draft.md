# V2-10 draft: learning a new world without losing the old one (DRAFT, not frozen)

**Status:** draft, 5 Dec 2026, for the council and the creator. Follows CX3 (`exam_crafter/CX3/findings.md`, tag
CX3-done), where the forgetting wall finally showed. No code or data before the creator's sign-off.

## Why
- V2-9: steady adult learning (FREE) in a hungry version of home works and loses nothing. There, the old skills stayed
  right, so there was no wall to climb.
- CX3: the same rule in Crafter, a truly different world, **failed both ways**:
  - Crafter score 8.9% → 5.3% over 250k steps; Bob learned to sleep (staying 8% → 72% of steps).
  - Home skills erased: fresh-land survival 0.99 → 0.01; A5s 0.82 → 0.00; Bob Profile 0.866 → 0.573. The weights
    moved about 1.0 (V2-9's FREE: 0.87 KL-units at home; different measure, named).
- So two faults: **(1) forgetting**: new learning overwrites the same weights that hold old skills; **(2) a cheap
  need**: staying lowers tiredness at once and surely, so the drive reward pulls towards sleep.
- The creator's principle (adopted from GPT): "keep old abilities." Biology's best-known answer is **replay**: in sleep
  the brain replays old experience while learning the new (complementary learning systems; McClelland et al. 1995;
  hippocampal replay). V2-10 tests whether Bob can do the same.

## The question
Does replaying his own home memories while he learns in Crafter let Bob **keep his home skills**, and does it change
what he learns in Crafter?

## Arms (BEST seeds 1-8, each lives 250k Crafter steps one life after another, exactly CX3's ADAPT otherwise)
| arm | each Crafter update (64 decisions) is followed by | what it tests |
|---|---|---|
| **FREE** | nothing (CX3's ADAPT rule, rerun on the same machine as the others) | the baseline |
| **REPLAY** | one update on a 64-decision segment of **BEST's own home life**, drawn from a fixed memory bank | keeping by rehearsal |
| **MORE** | one extra update on the same Crafter segment again (the same number of updates as REPLAY) | sham: is it just "more updates"? |
| **ANCHOR** (council question) | nothing, but each update pulls the weights back towards BEST's (L2, one strength fixed in this plan) | keeping by stiffness, no memories |

**The memory bank** (built once, before any Crafter data): BEST seed s lives its own home (V2-8's world, fresh lands,
reflexes on) for 50 lives, learning off; every decision is stored (map, levels, action, the drive reward it got, the
return) in 64-decision segments. The replay update is the same A2C update on those stored returns (off-policy, no
correction; a named limit). These are Bob's real memories of his own life, not a teacher's answers.

## Measures
- **Primary (keeping): home survival (BARE body, fresh lands)** of REPLAY − FREE at 250k, paired by seed, bootstrap
  over the 8 seeds; a keep if the lower end > 0 AND REPLAY's own loss from BEST is within −0.10.
- **Sham:** REPLAY − MORE on the same measure (the lower end > 0 means the memories matter, not the update count).
- **Key secondary (learning):** the Crafter reachable score at 250k, each arm vs FREE and vs frozen BEST (CX3's
  checkpoint method, the same 200 eval lives, seeds 300001+).
- **Secondaries:** A5s, R2, the full Bob Profile; weight drift; the sleep share and cells visited (CX3's diagnosis) at
  every checkpoint.

## Expected (the assistant, before data)
- REPLAY keeps home skills much better than FREE: about 65%.
- REPLAY − MORE > 0: about 60%.
- REPLAY does better in Crafter than FREE: about 35%. Replay protects the old; it does not fix the cheap-need fault, so
  sleeping may still win.

## What V2-10 does NOT do (named now)
It does not change the reward. The cheap-need fault (2) is a question about Bob's **value**, not his memory. It is left
for a separate study (V2-11), after the creator decides how Bob should value needs (a longer view, a need that cannot be
bought twice, or curiosity weighed more). Changing both at once would hide which one helped.

## Cost
4 arms × 8 seeds × 250k = 8M Crafter steps, plus 32 frozen evals × 4 checkpoints and the home tests: about 1.5 days on
Oracle + Google. Every result downloaded before ~15 Dec (the credits end ~19-20 Dec).

## Questions for the council
1. Is home replay at 1:1 a fair, non-tuned choice, and is MORE the right sham?
2. Should ANCHOR stay (one fixed strength is a tuning risk), or be dropped to keep the study clean?
3. Is leaving the reward alone right, or should V2-10 test the value fault first, since it also drives the forgetting?

---------------------------------------------------------------------------------------------------------------------
# PROPOSED FINAL PLAN (after the round-table, `roundtable_v210_2026-12-05.md`); becomes questions.md only after the creator's yes

**History found in the check:** V2-3 (28 Nov) already ran the draft's naive REPLAY; it collapsed in 16/16 seeds, and
its findings named the untested fix (corrected replay, or replay into the critic only). V2-10 tests that fix, at the
first real wall (CX3). ANCHOR (EWC) was also tested in V2-3 and is dropped here.

1. **Setting:** exactly CX3's ADAPT (BEST copies 1-8, CX2's bridge, the drive reward unchanged, A2C, 64-decision
   segments, 250k Crafter steps per run, Crafter seeds 400000 + 10,000 s + life; checkpoints 0 / 50k / 150k / 250k).
2. **Arms (8 seeds each), each Crafter update followed by:**
   | arm | then one more update of the same size on | role |
   |---|---|---|
   | **FREE** | nothing | the baseline (CX3's rule, rerun on the same machines) |
   | **REPLAY-IS** | a 64-decision segment of BEST's own **home** life, V-trace targets, actor + critic | the test |
   | **CRAFTER-REPLAY** | a 64-decision segment of the run's own **recent Crafter** experience, V-trace, actor + critic | the content sham |
   | **CRITIC-REPLAY** | the same home segment as REPLAY-IS would use, V-trace targets, **critic only** | secondary |
3. **V-trace** (Espeholt et al. 2018, IMPALA): targets from the stored per-step rewards, BEST's (or the acting
   brain's) stored action probabilities μ, the live brain's π and value; truncation ρ̄ = c̄ = 1 (the published
   defaults, fixed, not tuned); the actor term uses ρ_t (r_t + γ v_{t+1} − V(x_t)); the critic regresses on v_t; a
   segment's tail is bootstrapped with the live value (or 0 at death). The same code for all replay arms.
4. **The home bank** (built once, before any Crafter data): BEST seed s lives 50 home lives (V2-8's world, reflexes on,
   learning off, lands disjoint from every test land); every decision stored with its map, levels, cell, action, the
   full action probabilities, the home learning reward (the one V2-8/V2-9 learn from) and the end-of-life flag.
   Segments start at a uniformly drawn decision of a uniformly drawn life.
   **The Crafter bank:** the run's own last 20,000 decisions (first-in first-out), stored the same way with the
   probabilities at the moment of acting; replay begins once it holds 640 decisions (FREE-like before that, logged).
5. **Primary (keeping):** home fresh-land survival at 250k (V2-7's BARE body, 50 lives per seed, as CX3):
   REPLAY-IS − FREE, paired by seed, bootstrap over 8 seeds (10,000, seed 0): a keep if the lower end > 0 **and** the
   lower end of REPLAY-IS − BEST ≥ −0.10.
6. **Content (is it the home memories?):** REPLAY-IS − CRAFTER-REPLAY on the same measure, lower end > 0.
7. **Key secondary (learning):** Crafter reachable score at each checkpoint (CX3's frozen evals, 200 lives, seeds
   300001+), each arm − FREE and − frozen BEST, two-level bootstrap.
8. **Secondaries:** CRITIC-REPLAY vs FREE and vs REPLAY-IS (home, Crafter); A5s, R2 and the full Bob Profile at 250k;
   weight drift; sleep share and cells visited per checkpoint (mediators); replay diagnostics (mean ρ, clip fraction,
   effective sample size, KL from BEST on the bank, gradient cosine home vs Crafter).
9. **Priority rule (DeepSeek's):** if REPLAY-IS does not lower the sleep share vs FREE at 250k, the value study (V2-11)
   comes next whatever the primary says.
10. **Expected (the assistant, before data):** REPLAY-IS keeps home much better than FREE 65%; beats CRAFTER-REPLAY
    60%; better in Crafter than FREE 35%; CRITIC-REPLAY keeps home 30%.
11. **Cost:** 4 arms × 8 × 250k = 8M Crafter steps + 128 checkpoint evals + home tests: about 1.5 days on Oracle and
    Google. All results downloaded before ~15 Dec.
