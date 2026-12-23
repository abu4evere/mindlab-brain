# A curiosity that wakes up: DRAFT v1

**22 Dec 2026.** Not built, not frozen. Order: the creator reads this, then the AI council, then his yes, then the build,
a small pilot, the freeze, and the runs. Today's curiosity (v1.1) stays as it is until a frozen test says otherwise.

## The question
When what Bob knows stops being true, can a pull of his own make him test it again, so that he stays alive, without anyone
pressing a button for him?

## Why
In Button World random presses survive 100% of lives and Bob about 80%. He does learn what the buttons do. He fails when
their jobs change between lives, because nothing makes him test an old belief (`portable/studies/button_random/findings.md`).
One forced random press in ten closes the gap, but that acts for him, so it is not allowed as a real part of him.

**In the code today** (`portable/core/progress.py`): a button never tried in a situation pulls him as strongly as the best
progress he has ever felt. Press it once, and that pull is gone **for life**, also in later lives. Relearning pays nothing.

## What his saved runs say (read-only, before any design was fixed)
`portable/studies/curiosity_wake/` (32 seeds of v1.1; the control is new: 14 seeds, 3 lives, same buttons every life).

1. **Paying him for relearning comes too late and pulls the wrong way.** Progress needs 40 presses of one button in one
   situation. He starves after 210 steps without food. In that time about 1 pair (1.4) gets there, and it is a button he
   already keeps pressing. What he needs is a pull toward the **other** buttons.
2. **Surprise reaches only part of the problem.** I measured how far his errors rise above what he is used to (last 20 known
   steps, alarm above 3 standard errors). Of the 29 lives he lost after a change, 11 had **no alarm** in the time that
   mattered (210 to 60 steps before death). In 5 of them he pressed one button at least 96 times in his last 100 presses.
   My reading: he expected nothing from it and got nothing, so nothing surprised him.
3. **A new life surprises him even when nothing changed.** Alarm in steps 21-150: 68% of new lives with new jobs, 43% with the
   same jobs (at 5 standard errors: 54% and 18%). So surprise carries some news about a changed world, but it is a noisy bell.

## The choices
| way | what it does | my view |
|---|---|---|
| A. Pay for relearning | drop the old best score after a surprise | no: too slow, and it rewards the rut (point 1) |
| B. Absolute progress | getting worse is as interesting as getting better | no: the same problem, and it pays him for forgetting |
| **C. Old tests go stale** | the longer since he tried a button here, the more it pulls again | **my pick**: it also works when nothing surprises him |
| **D. Surprise wakes it** | after a surprise, every button here and elsewhere counts as untested | the original idea; keep it as a second arm |

**My pushback on our own idea:** "wakes up when surprised" sounded right, and it is how we first wrote it. His data say
surprise alone would miss more than a third of the lives he loses. Time should reach those too (not tested yet), and it is simpler.

## The two rules, exactly
Same situations, planner, body and learning as today. In both, the pull is only **one number the planner weighs** against food
and danger. It is never paid as a reward, so forgetting and relearning still earn nothing.

- **STALE (C).** `n` = his own steps in this body since he last tried this button in this situation (never tried: fully stale).
  Pull = the larger of today's pull and `strongest progress felt x sqrt(min(1, n / T))`. One new setting, `T`.
  The worse he thinks a button is, the longer he waits before trying it again.
- **SURPRISE (D).** When his errors over the last 20 known steps are more than `q` standard errors above what he is used to, all
  "tried" marks in this body are wiped (only the marks; nothing he learned). Each button then pulls like a new one until he
  tries it once. The bell needs 20 fresh steps before it can ring again. One new setting, `q`.

**Gift check.** Neither rule names a button, a sense, food or a wall. Nobody tells him that a life began or that jobs changed.
Neither one presses anything. Both are the same in every body. What we do add is a **rule about doubt**: "an old test is
worth less than a fresh one". That is a real addition, of the same kind as curiosity itself, and we should say so openly.

## Setting T and q (pilot; not on survival)
Seeds 800-807, Button World with the **same** jobs every life, where testing is pure cost. This keeps both numbers from being
fitted to how fast he starves.
- `T`: the smallest of 1,000 / 3,000 / 10,000 where at most 5% of his presses after step 1,500 differ from what today's pull
  would have chosen at that moment.
- `q`: the smallest of 3 / 4 / 5 with at most 1 alarm per 1,000 steps after step 1,500. (The saved runs point to 5.)
- If no value fits, that arm stops and comes back to the creator.

## The test (new seeds; the analysis is committed before the runs)
| world | arms | size |
|---|---|---|
| Button World, **new jobs** every life | TODAY, STALE, SURPRISE, SHAM, RANDOM | seeds 810-857, 5 lives |
| Button World, **same jobs** | TODAY, STALE, SURPRISE, RANDOM | the same 48 seeds, 5 lives |
| Snake with eyes | TODAY, STALE, SURPRISE, RANDOM | seeds 1000-1143, 40 lives |

**SHAM** has STALE's pulls, but at every step they are handed to the buttons in random order. It asks: does it matter **which**
belief he doubts, or does any extra push help? **RANDOM** presses at random.

**Rules** (per seed; new minus TODAY, paired; 10,000-draw bootstrap over seeds, `default_rng(0)`; rule 1 uses
97.5% intervals because two new versions get a try at it, the rest 95%):
1. **It helps:** survival in lives 2-5 with new jobs: interval above 0.
2. **It costs little when nothing changes:** same jobs, lives 3-5: meals per 1,000 steps, lower end above -15%; survival, lower
   end above -5 points.
3. **It costs little in Snake:** apples per life, lives 21-40, lower end above -25%. Wall crashes are reported beside it.

**Adopted only if 1, 2 and 3 all hold.** If both versions do, the one with better survival in rule 1 wins; within 2 points, STALE,
because it is simpler. "Closes the gap" is said only if survival is also at least 95%.
**What SHAM decides is the claim:** if STALE - SHAM is above 0, we may say his doubt points at the right things. If not, we may
only say that an extra push helps, nothing is adopted automatically, and it goes back to the creator.

**Reported beside:** life 1; felt hunger; meals; how long until the first meal after a change; how often each rule changed his
choice, and what he then pressed; one-button ruts; alarms with new and same jobs.

## My guesses before the data
STALE passes rule 1: 70%. SURPRISE passes rule 1: 45%. STALE reaches 95% survival: 35%; SURPRISE: 10%. STALE beats SHAM: 25%.
STALE passes all three and is adopted: 35%.

## What can go wrong
- **The pull can shout louder than hunger.** At full strength it is about 7-9 in Button World. A meal is worth 2.1 when he is
  half hungry and 4.5 when he is nearly starving. Under STALE it takes `T` steps to get that strong.
- **He may test walls again.** In Snake the full pull was 3.8-7.5 (7 Bobs), and a wall looks about 8.2 bad to him. For some Bobs
  these are close. That is what rule 3 is for; SURPRISE is the riskier one.
- **A test can be wasted.** His situations do not tell "lamp on" from "lamp off", so he may test the food button when it cannot work.
- **Newborns get nothing from this.** Before his first progress the pull is 0. 4 of the 33 lost lives were first lives.

## What this test cannot show
- **That Bob beats random here.** Random already survives 100%, so the best he can do is tie. This repairs a weakness; it is
  not proof of a strength.
- Small losses in Snake. Apples differ a lot between Bobs (6.5 per life, spread 4.4), so even 144 seeds cannot rule out a
  loss under about 15% (my estimate).
- Anything about changes in the middle of a life, or a new body. Those need their own tests.

## Prior work
**The idea is not new, and STALE is the old one.** What may be new is testing it in a learner with one body need, no task
reward and learned situations, against a sham and random moves. In brackets: how much of each paper I have read so far.
- **Sutton 1990**, *Integrated Modeling and Control Based on Reinforcement Learning* (NIPS 3) [read in part]: Dyna-Q+ adds a bonus
  that grows with the square root of the time since an action was last tried, for changing worlds. STALE follows it, with
  two differences: the bonus is capped at the strongest progress he has felt, and it only sways the choice, never the values.
  He also warns that in a world that never changes the bonus ends up costing reward; that is our rule 2.
- **Lopes, Lang, Toussaint & Oudeyer 2012** (NIPS 25) [read in part]: exploring by learning progress copes when the world's
  rules change mid-run, where counting visits does not.
- **Colas et al. 2019**, *CURIOUS* (ICML, arXiv 1810.06284) [read in part]: absolute learning progress sends a robot back to skills
  it is losing. They also keep a share of random choices.
- **Steinparz et al. 2022**, *Reactive Exploration* (CoLLAs, arXiv 2207.05742) [summary]: prediction error as a bonus after a change;
  close to SURPRISE, but paid as a reward. They report that the size of the bonus is hard to balance.
- **Chartouny, Girard & Khamassi 2025** (Eur J Neurosci, 10.1111/ejn.16635) [summary]: why progress should count in both directions (way B).
- **Collins & Koechlin 2012** (PLoS Biology, PMC3313946) [summary]: after an unannounced rule change, people first repeat the old
  answer; exploring then rises from about 5% to about 40% within a few trials and fades again.
- **Gerogiannis et al. 2026**, *DARLING* (arXiv 2604.16684) [abstract]: change detection for learners in worlds that change.
- **Still to read before the freeze:** Yu & Dayan 2005 (Neuron) and Behrens et al. 2007 (Nature Neuroscience), on how brains tell
  a changed world from a noisy one.
- **Our own:** curiosity v1.1 and v1.2 (off), `button_random`, `random_floor`, `look_inside`.

## Computer time
Pilot about an hour. Test about 8 hours on this PC (Button World 5.5, Snake 2.5), 7 runs at a time: one night.
