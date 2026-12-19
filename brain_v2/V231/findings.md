# V2-31 findings: learning from another Bob's experience

Frozen plan `questions.md` (tag V231-frozen, the creator's yes, 18 Dec 2026), amendments A1 (build, pilot, check faults)
and A2 (a correction of the plan's rat claim). Run on the Azure VM `mindlab-azure` (checks 6/6 there), 132/132 jobs, 0
failed, 18-19 Dec 2026. Analysis `analyse_v231.py` (committed before data) -> `analysis.json`, `findings_numbers.md`.
Blind recompute `recompute_v231_blind.md`: matches every number and verdict.

## Question
Bob (V2-30d's cautious WARY brain) lives beside a scripted companion that tastes foods at random and cries when one makes
it sick. Bob's planner never sees the companion; only his memory can use what he sees and hears. Does Bob (1) eat less
poison before he has ever been sick himself ("avoid"), and (2) eat more safe new food ("trust"), than a Bob whose memory
ignores the companion (NOWATCH)?

## Answer: avoid YES at both delays; trust NO at both (16 brains per arm, 50 test lives each)
- **Avoid (P1, poison bites before Bob's own first sickness):** WATCH - NOWATCH **-0.485 [-0.573, -0.395]** at delay
  14 and **-0.410 [-0.506, -0.318]** at delay 42; **16 of 16 brains lower at both delays**, exact p 0.00002, Holm
  pass. Not just any cries: WATCH beats SHAM (real cries, scrambled colours) by -0.63 / -0.60 (upper bounds -0.53 /
  -0.50). Guards hold: survival +0.015 / +0.005 (no fall), whole-life poison lower (1.20 vs 1.52; 1.31 vs 1.48 per
  1,000), meals within 2%.
- **Trust (P2, safe food per 1,000 steps):** +0.008 [-0.41, +0.40] and -0.07 [-0.37, +0.25]; p 0.48 / 0.66: **no
  change.** Safe food Bob has never eaten but saw eaten safely is taken when offered 0.119 / 0.120 of the time, about as
  often as without the companion (0.117 / 0.105); HARM-ONLY (no watched trust) eats the same safe food as WATCH.
- The gate passed: in 59% / 61% of WATCH's lives Bob saw a poison taste and heard its cry before his own first sickness.
- Reuse check: the reruns equal V2-30d's WARY brains bit for bit.

## The clearest sign (descriptive, after the data)
**With the companion watched, Bob never eats the poison at all in 31.6% / 30.5% of lives; without it, in 1.3% /
0.5%.** Poison bites per life fall from 4.34 to 3.44 (delay 14) and 4.23 to 3.76 (delay 42). Poison Bob had seen make the
companion sick, but had not yet suffered himself, he took when offered 0.1% of the time (vs 2.5-2.7% for NOWATCH).
The lives in which WATCH still gets sick are those where he ate the poison early, before the companion's cry (median
first poison bite step 56 vs 101): so WATCH reaches a first sickness less often (68% vs 99% of lives) and, when it does,
sooner. This is the competing risk round 1 named; it works against P1 (lives with no sickness count all their poison
bites), so it does not explain the result away. Poison in the first 300 steps is about the same (1.94 vs 2.09; 2.15 vs
2.06): before the first cry, Bob has nothing to learn from.

SHAM (scrambled colours) does worse than NOWATCH: lower survival (0.85 / 0.87 vs 0.92 / 0.93) and more poison. Wrong
second-hand information is harmful, so part of WATCH's margin over SHAM is SHAM's harm; WATCH's lead over NOWATCH stands
on its own (16/16).

## What it means
**For the first time, one Bob's experience passed to another: Bob avoided a poison he had never suffered, because he saw
another Bob fall ill from it.** He did it through memory alone (the planner never saw the companion), with an automatic,
honest cry (the creator's idea) as the signal. This matches birds (red-winged blackbirds avoid a coloured food after
watching another fall ill) and is the opposite of rats, which learn from others what to eat but not what to avoid
(amendment A2).

The trust half failed: seeing a food eaten safely did not make cautious Bob take the first bite. With pi near 0.2, one
seen taste at half weight lowers the caution only a little (the pilot: the planner's reward of the food moves about 30%
of the way to "trusted"), and V2-30f showed his refusal of untried food has more to it than the caution term. So the
first-bite barrier (V2-30e, V2-30f) still stands; avoiding by watching works, trusting by watching does not (yet).

Limits: the companion is a best-case teacher (scripted, always beside Bob, honest cries, never learns); one world, two
delays; the effect needs the companion to taste the poison before Bob does.

Population: 16 brains per arm per delay, 50 test lives each (800 lives per arm per delay).
