# A curiosity that wakes up: FROZEN PLAN

**Frozen 22 Dec 2026** on the creator's yes to draft v3 ("ok good", asked: lock draft 3 with both speeds and 96 Bobs and run the
real test tonight). Nothing below changes after this commit; anything done differently is written in the findings. History: drafts
v1-v3 and `roundtable_curiosity_wake_2026-12-22.md` (council round 1: ChatGPT, DeepSeek, Gemini). Today's curiosity (v1.1) stays as
it is unless this test says otherwise. Runner: `portable/studies/curiosity_wake/run_wake.py`. Analysis, committed with this plan:
`analyse_wake.py`, tested on made-up runs with known answers (`check_analyse.py`).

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
4. **Draft v1's STALE rule was broken, and I found it before building** (`gaps.py`, `gaps_analyse.py`, `shapes.py`: exact reruns
   of 14 saved runs, then a replay of his choices with the new pull added; he does not learn from the pretend tests). Two of the
   council said the pull could be too slow to save him. The opposite is the bigger problem: in settled life his two best buttons
   are often almost equal (median gap 0.05), while the full pull is about 8. v1's pull grew fast at the start, so it would have
   changed 38-56% of his settled choices at the three settings v1 allowed (limit: 5%). In the lives he lost, the gap was larger (median 0.6).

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

- **STALE (C), changed after round 1.** `n` = how many times he has been in this situation since he last tried this button there
  (never tried: fully stale). Pull = the larger of today's pull and `strongest progress felt x min(1, n / T) squared`. One new
  setting, `T`. The pull starts slowly and grows faster later. The worse he thinks a button is, the longer he waits to try it again.
  - *Visits, not steps of life* (ChatGPT): a place he rarely meets does not become fascinating only because he was elsewhere.
  - *Squared, not square root:* on the saved runs, `T` = 300 changes 8% of settled choices, and in 12 of 13 lost lives it would have
    made him try the food button or its switch in time (median 2 tries). With 1,000 that fails in 9 of 13; with 100 it changes 24%.
- **SURPRISE (D).** When his errors over the last 20 known steps are more than `q` standard errors above what he is used to, all
  "tried" marks in this body are wiped (only the marks; nothing he learned). Each button then pulls like a new one until he
  tries it once. The bell needs 20 fresh steps before it can ring again. One new setting, `q`.

**Gift check.** Neither rule names a button, a sense, food or a wall. Nobody tells him that a life began or that jobs changed.
Neither one presses anything. Both are the same in every body. What we do add is a **rule about doubt**: "an old test is
worth less than a fresh one". That is a real addition, of the same kind as curiosity itself, and we should say so openly.

## The pilot (done, 22 Dec; not on survival)
Seeds 800-807, Button World with the **same** jobs every life, where testing is pure cost. Cost = how many of his choices after step
1,500 of a life differ from what today's pull would have chosen. The limit, set before the pilot: 10%.

| STALE | cost | | SURPRISE | cost | alarms per 1,000 steps |
|---|---|---|---|---|---|
| `T` = 100 | 43.0% | | `q` = 3 | 2.4% | 2.41 |
| `T` = 300 | 10.3% | | `q` = 4 | 1.5% | 1.32 |
| `T` = 1,000 | 2.6% | | `q` = 5 | 1.0% | 0.79 |

The rule (the smallest value within the limit) gives **`T` = 1,000** and **`q` = 3**. `T` = 300 missed the limit by 0.3 points.

**My worry, and the answer the creator said yes to.** In the replay of old runs, `T` = 1,000 made him try the food button or its switch in time in only 4 of 13
lost lives; `T` = 300 did in 12 of 13. The pilot picks the cheap one and cannot see whether it is too slow. I do not want to bend the
limit after seeing the numbers, so we **test both speeds openly.** `T` = 1,000 is the pilot's choice; `T` = 300 is extra, and pays for the
third try with a stricter rule 1. Its cost is judged by rules 2 and 3 like everyone's.

## The test (new seeds; the analysis is committed before the runs)
| world | arms | size |
|---|---|---|
| Button World, **new jobs** every life | TODAY, STALE-1000, STALE-300, SURPRISE, a sham of each, RANDOM | seeds 810-905 (96 Bobs), 5 lives |
| Button World, **same jobs** | TODAY, STALE-1000, STALE-300, SURPRISE, RANDOM | the same 96 seeds, 5 lives |
| Snake with eyes | TODAY, STALE-1000, STALE-300, SURPRISE, RANDOM | seeds 1000-1143, 40 lives |

**Why 96 Bobs, not 48:** a version that makes him eat 5% less would fail rule 2 by bad luck 28% of the time with 48 Bobs, and 4% with 96
(`power_rules_out.txt`; without any loss: 3% and 0%).

**The shams** (changed after round 1) ask: does it matter **what** he doubts and **when**, or does any extra push help?
- **STALE-SHAM:** today's pull stays as it is; only the ages of the buttons he already tried in this situation are shuffled.
- **SURPRISE-SHAM:** alarms at random moments, about as many as SURPRISE had with the same seed.

**RANDOM** presses at random.

**Rules** (per seed; new minus TODAY, paired; 10,000-draw bootstrap over seeds, `default_rng(0)`; rule 1 uses
98.33% intervals because three new versions get a try at it, the rest 95%):
1. **It helps:** survival in lives 2-5 with new jobs: interval above 0.
2. **It costs little when nothing changes:** same jobs, lives 3-5: meals per 1,000 steps, lower end above -15%; survival, lower
   end above -5 points.
3. **It costs little in Snake:** apples per life, lives 21-40, lower end above -25%. Wall crashes are reported beside it.

**Adopted only if 1, 2 and 3 all hold.** If several versions do, the one with the best survival in rule 1 wins. Versions within 2 points
of the best count as equal; among equals the order is STALE-1000, STALE-300, SURPRISE (cheapest and simplest first). "Closes the gap" is said only if survival is also at least 95%.
**What the shams decide is the claim:** if a version beats its own sham on rule 1's measure (95% interval above 0), we may say his doubt
points at the right things. If not, we may only say that an extra push helps, nothing is adopted automatically, and it goes back to
the creator. I expect this outcome for STALE, because here almost any push helps (one random press in ten gives 99%).

**Has he relearned, or is he only more random?** (ChatGPT) Reported for every version: after a change, how often his own scores
**without** the pull put the new food button first when it can work, early and late in the life.

**Reported beside:** life 1; felt hunger; meals; how long until the first meal after a change; how often each rule changed his
choice, and what he then pressed; one-button ruts; alarms with new and same jobs.

## My guesses before the data
| | passes rule 1 | passes all three | reaches 95% survival | beats its sham |
|---|---|---|---|---|
| STALE-1000 | 35% | 30% | 5% | 15% |
| STALE-300 | 65% | 30% | 25% | 20% |
| SURPRISE | 45% | 30% | 10% | 40% |

## What can go wrong
- **The pull can shout louder than hunger.** At full strength it is about 7-9 in Button World. A meal is worth 2.1 when he is
  half hungry and 4.5 when he is nearly starving. Under STALE it takes `T` visits to get that strong.
- **He may test walls again.** In Snake the full pull was 3.8-7.5 (7 Bobs), and a wall looks about 8.2 bad to him. For some Bobs
  these are close. That is what rule 3 is for; SURPRISE is the riskier one.
- **He may wake at a birth by luck.** The ages carry over from the last life (nobody tells him a new one began), so some old buttons
  are already stale when the jobs change (Gemini). It is his own memory, so it is allowed; we report how much of the effect it is.
- **A test can be wasted.** His situations do not tell "lamp on" from "lamp off", so he may test the food button when it cannot work.
- **Newborns get nothing from this.** Before his first progress the pull is 0. 4 of the 33 lost lives were first lives.

## What this test cannot show
- **That Bob beats random here.** Random already survives 100%, so the best he can do is tie. This repairs a weakness; it is
  not proof of a strength.
- Small losses in Snake. A pass means "no big loss", not "no loss". Apples differ a lot between Bobs (6.5 per life, spread 4.4), so even 144 seeds cannot rule out a
  loss under about 15% (my estimate).
- Anything about changes in the middle of a life, or a new body. Those need their own tests.

## Council ideas not taken now
- **Scale the pull by hunger** (Gemini). It ties curiosity to a need and is a second change at once. It would also make him doubt least
  at the start of a life, when he has the least time. A good next step if STALE costs too much in Snake.
- **Simply forget the "tried" mark after N visits** (DeepSeek). It costs less than v1's rule and rescues about as well, but the full
  pull then nearly always wins, so it is close to a press on a timer. The squared pull lets him weigh it.

## Prior work
**The idea is not new, and STALE is the old one.** What may be new is testing it in a learner with one body need, no task
reward and learned situations, against a sham and random moves. In brackets: how much of each paper I have read so far.
- **Sutton 1990**, *Integrated Modeling and Control Based on Reinforcement Learning* (NIPS 3) [read in part]: Dyna-Q+ adds a bonus
  that grows with the square root of the time since an action was last tried, for changing worlds. STALE follows the
  idea, with four differences: visits instead of time, a slow start instead of a fast one, a cap at the strongest progress he has
  felt, and it only sways the choice, never the values.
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
- **Yu & Dayan 2005** (Neuron, 10.1016/j.neuron.2005.04.026) [abstract]: they propose two signals in the brain: one for uncertainty it expects,
  one for surprise when the world has changed without warning. SURPRISE is a crude version of the second one.
- **Behrens et al. 2007** (Nature Neuroscience, 10.1038/nn1954) [abstract]: people track how fast the world is changing and lean on new
  results accordingly. STALE does not: its `T` is fixed. A `T` that Bob learns himself would be the natural next step.
- **Our own:** curiosity v1.1 and v1.2 (off), `button_random`, `random_floor`, `look_inside`.

## How it runs
**The brain's arithmetic runs in C++** (`portable/fast`; the creator's idea). Nothing else moved: curiosity, situations, worlds and
random draws are the same Python code. Rerun with it, 64 finished runs were the same in every choice of every life on this PC, and
12 of 12 on Azure. (Four of the pilot's 48 runs used the C++ engine because I switched it on before the pilot ended. The Python engine
gave exactly the same steps for those too.)

All versions of one seed run on one machine: Button World 810-857 and Snake 1000-1071 on this PC, 858-905 and 1072-1143 on Azure.
Before the results are read, one seed per world from Azure is run again here and must be the same at every step.
SURPRISE runs before its sham, because the sham needs its number of alarms. Nobody looks at results before all runs are in. About an hour.
After the analysis, a fresh recompute from the raw files, without seeing my numbers, before the findings are final.
