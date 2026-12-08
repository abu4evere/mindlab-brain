# V2-12 draft: curious about getting better (learning-progress curiosity) — DRAFT for the council and the creator

**Status: draft, 8 Dec 2026.** Not frozen. Next: the round-table, then the creator's sign-off, then checks and the frozen
analysis before any data. (Antigravity's earlier "V2-12, a do button" was council round 1 only, no files; the creator
chose this direction instead on 8 Dec: "ok then lets go back to mind lab", after reading Oudeyer's papers.)

## Why
- **Oudeyer and Smith (2016), recommended by Oudeyer himself:** curiosity as **learning progress**, the reward being how
  fast your prediction errors are falling. Too easy or impossible is boring; "progress niches" are interesting. A robot
  with only this drive developed in stages nobody programmed (`D:\acl\docs\research\oudeyer_papers_2026-12-08.md`).
- **Bob's curiosity today is staleness:** a reward of 0.05 x the staleness of the cells that come into view
  (`run_w3.reward`), plus a curiosity level fed to the planner. It pulls him to places he hasn't looked at lately,
  whatever he can or can't learn there.
- **Two failures it may explain:** in Crafter, learning Bob found the cheapest way to feel fine and slept 72% of the
  time (CX3); staleness curiosity can't stop that, and sleep teaches nothing. And no goal of his own ever appeared
  (V2-2, V2-5). Learning progress is the main route in the literature to agents that set their own goals (Colas et al.
  2022, the JAIR survey Oudeyer sent).
- **Bob already has parts that predict:** the meaning table (what each colour does: blocked, fed, rested) and the bump
  filter ("can I enter here?"). Their errors can be watched, so their progress can be measured, without new parts.

## Question
If Bob's curiosity rewards **getting better at predicting** instead of staleness, does he (1) spend his time where
there is something to learn, and not where there is nothing to learn (already known, or pure noise), and (2) learn his
world faster and live better, without losing what he knew?

## The test bed: home, plus things to learn and a "noisy TV"
- **Brain:** BEST's kept copies (V2-8), seeds 1-16, as adults (V2-9 showed steady adult learning works at home).
- **World:** W3r's home (colours dealt anew on every land) with two new kinds of cell, each with its own colour:
  - **Learnable puzzle cells:** stepping on one gives a fixed consequence for that colour on that land (e.g. it
    blocks, or it rests), so the meaning table can learn them.
  - **Noise cells (the "noisy TV"):** stepping on one gives a random consequence each time (blocked or not, 50/50), so
    nothing can be learned there, ever. A novelty- or error-seeking mind gets stuck on these; a progress-seeking mind
    should leave them.
  - Food, shelter, walls and the body are unchanged.

## Arms (16 seeds each, 1M steps of adult learning, then tests; 5 trained arms)
| arm | curiosity reward |
|---|---|
| **FROZEN** | none (BEST, no learning) |
| **STALE** | today's (staleness of newly seen cells), adult learning |
| **LP** | **learning progress**: for each consequence event the table records, the drop in its prediction error for that colour (older window − recent window of its events, positive part); the same for the bump filter on the cell tried; scaled so its mean equals STALE's mean curiosity reward |
| **BOTH** | staleness **and** learning progress together, each at half its scale (the creator, 8 Dec: "curiosity feels like both of going where you have not looked and go where you are getting better") |
| **ERROR** | the size of the prediction error itself (curiosity as surprise, same scaling): the noisy-TV control |
| **SHAM-LP** | LP's reward values, yoked from another seed's LP run: the same amount, unrelated to his own learning |

## Measures (per seed, mean over 50 test lives; paired by seed; 95% bootstrap, 10,000 resamples)
- **Primary 1, "curious about the right things":** share of steps next to noise cells, LP − ERROR (expect below 0)
  and LP − STALE; and, within a life, time near learnable cells falling once they are learned (LP only).
- **Primary 2, "learns his world faster":** steps until the meaning table ranks food, wall, shelter and puzzle colours
  right on a fresh land, LP − STALE (expect fewer).
- **No loss:** fresh-land survival, A5s and R2 against FROZEN, lower ends above −0.03 / −0.05 / −0.05.
- **Is it the progress itself:** LP − SHAM-LP on primaries 1 and 2.
- **Both together:** BOTH − LP and BOTH − STALE on primaries 1 and 2 and survival (the creator's idea: does the mix beat each kind alone?).
- Secondaries: sleep share (does LP avoid "sleeping it off"?); lifespan; where the curiosity reward came from (table vs
  filter, which colours) over a life; the stages, if any: the order in which each life's curiosity moves between
  kinds of cell (Oudeyer's playground signature, descriptive).

## What each result would mean
- **LP avoids noise and learns faster, beating SHAM:** Bob can be curious the way children are; next, let him **pick
  his own goals by progress** (an autotelic Bob, Colas et al.), then Crafter, where sleeping should stop paying.
- **LP no better than STALE:** in a world this small, staleness already does the job; test in a richer world.
- **ERROR stuck on noise, LP not:** the noisy-TV result reproduced in Bob (a clean check that the test works).

## Checks before data (fixed now)
LP and ERROR use only past events; with the curiosity weight 0, every learning arm equals plain adult learning bit
for bit; the noise cells' outcomes are seeded and truly 50/50; the yoked SHAM applies the recorded sequence; the
puzzle and noise colours never coincide with wall, food or shelter colours; determinism; resume.

## Compute and time
5 trained arms x 16 seeds x 1M steps plus tests: about a day and a half on Oracle and Google, **before the cloud credits
end (about 19-20 Dec; must start by about 12 Dec)**. The second PC only for work we can lose.

## Expected (the assistant, before data)
ERROR stuck near noise more than LP: about 75%. LP learns the world faster than STALE: about 40%. LP beats SHAM-LP:
about 35%. No home loss for LP: about 70%.

## Limits (named now)
- Progress is measured on two small predicting parts (the table, the bump filter), not on everything Bob could learn.
- The puzzle cells are simple; real "play" needs richer things to act on (hands, objects), later.
- Bob still has no goals of his own here: this builds the curiosity those goals would need.

## Questions for the council
1. Is this a fair test of learning-progress curiosity in Bob? Biggest weakness?
2. How to compute LP: windows per colour (as drafted), or a smoother running estimate? Count bump-filter progress too?
3. The mix (BOTH): equal halves, or a different balance? Is one BOTH arm enough?
4. Is the noisy-TV world the right first test, or should the payoff be survival in a harder world?
5. Your probability that LP beats STALE on learning the world faster.
