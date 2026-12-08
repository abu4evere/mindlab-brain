# V2-12: curious about getting better (learning-progress curiosity) — FROZEN PLAN

**Frozen** 8 Dec 2026 (tag V212-frozen) with **the creator's sign-off** in chat: "yes" (to "Do you sign off on this?",
after the round-table `roundtable_v212_2026-12-08.md`: GPT, Gemini, DeepSeek; the assistant's proposed changes 1-5
accepted). The draft sent to the council is `questions_draft.md`. Any detail not fixed here goes into `amendment.md`
before the data it touches.

## Why
Oudeyer and Smith (2016), recommended by Oudeyer: curiosity as **learning progress** (LP), how fast one's prediction
errors fall; too easy or impossible is boring. Bob's curiosity today is staleness (reward 0.05 x the staleness of
cells coming into view). The creator (8 Dec): "curiosity feels like both of going where you have not looked and go
where you are getting better". Notes: `D:\acl\docs\research\oudeyer_papers_2026-12-08.md`.

## Question
If Bob's curiosity rewards getting better at predicting (alone, or together with staleness), does he avoid what can't
be learned, learn his world faster, and survive better, without losing what he knew?

## World: the hungry home with puzzle and noise tiles ("PN world")
- V2-9's H (W3r's world, every step costs 1.5x energy, from the first step), plus on every land:
  - **6 puzzle tiles** of one colour: they always block (a fixed, learnable consequence);
  - **6 noise tiles** of another colour: each attempt to enter succeeds or is blocked at random, 50/50 (nothing to
    learn: a "noisy TV").
  - Both colours are dealt per land from the 4 colours not used by wall, food or shelter (seeded by the land), never
    equal to each other. Tiles go on open cells that are not food, shelter or the start, keeping the open land
    connected with both kinds counted as walls. Same stakes: both are obstacles. The body's reflexes treat both as walls.
- Home (for no-loss tests) is W3r's normal world, without hunger or tiles.

## Brain and learning
BEST's kept copies (V2-8), seeds 1-16, the surprise rule off; V2-9's adult loop (A2C on 64-step segments, the drive
reward, the reflexes acting, no parent, BEST's bump lessons on), 1M steps in the PN world. Arms differ only in the
curiosity part of the reward.

## Curiosity signals (computed per life; the meaning table resets each life, so do these)
- **Events:** every consequence the meaning table records (blocked for the cell tried, fed and rested for the cell
  stood on), with its colour; and every attempted move, scored by the bump filter's "can I enter here?" for the cell
  tried, keyed by that cell's colour.
- **Error** of an event = |outcome − prediction|, the prediction taken **before** the event updates the table or filter.
- **LP** (per colour and channel: table, filter): a fast and a slow running average of the error (rates 0.3 and 0.05);
  LP = max(0, slow − fast − 0.05), and 0 until that colour-channel has 3 events. Only past events enter. On a 50/50
  tile the error does not fall, so LP stays near 0.
- The step's curiosity term per arm:
  | arm | curiosity term |
  |---|---|
  | **FROZEN** | (no learning; tests only) |
  | **STALE** | today's: 0.05 x staleness of the cells coming into view |
  | **LP** | k_T x (sum of the step's table LP) + k_F x (the step's filter LP) |
  | **BOTH** | half of STALE's term + half of LP's term |
  | **ERROR** | k_ET x (sum of the step's table errors) + k_EF x (the step's filter error) |
  | **SHAM-LP** | the LP term that seed s+1's LP run produced at the same step number (16 -> 1), not his own |
- **Scaling (fixed by calibration before data):** on 20 calibration lives (BEST frozen, PN world, lands 996001-020),
  each signal's mean per-step value is measured; k_T, k_F (and k_ET, k_EF) are set so that each channel's mean equals
  half of STALE's mean per-step term (so LP's two channels together, and ERROR's, match STALE's mean). Written in
  `amendment.md` before any run.

## Measures (per seed, mean over 50 test lives in the PN world, lands 995001-050, reflexes on; paired by seed; 95%
bootstrap over 16 seeds, 10,000 resamples, seed 20261208)
1. **Primary 1, the test works (noise):** attempted moves into noise tiles per 1,000 steps, LP − ERROR and
   BOTH − ERROR (expect below 0: upper end < 0).
2. **Primary 2, learns the world faster:** steps until the table ranks every learnable colour right (food first for
   fed; shelter first for rested; wall and puzzle colours at blocked ≥ 0.5 and above every non-blocking colour; the
   noise colour left out); a life that never gets there counts 3,000. LP − STALE and BOTH − STALE (expect below 0).
3. **Primary 3, survives better:** survival in the PN world, LP − STALE and BOTH − STALE (lower end > 0).
4. **No loss at home** (V2-7's battery as V2-8/V2-9 ran it), each learning arm vs FROZEN: fresh-land survival
   (lower end > −0.03), survival with reflexes off (A5s) and detours (R2) (lower ends > −0.05).
- **Is it the progress itself:** LP − SHAM-LP on primaries 2 and 3.
- Secondaries: puzzle-tile attempts; sleep share (steps at the shelter while not tired); lifespan; the curiosity
  reward's sources over a life (table vs filter, which colour); the order in which colours' LP peaks within a life
  (Oudeyer's stages, descriptive); 250k and 500k snapshots.

## What each result would mean
- **BOTH (or LP) learns faster and survives better, beating SHAM-LP:** progress-seeking curiosity becomes part of Bob;
  next, goals he chooses by progress (an autotelic Bob), then Crafter.
- **LP avoids noise but doesn't learn faster or survive better:** the right kind of curiosity, too small a world to pay.
- **ERROR no stickier than LP:** the noisy-TV check failed; the study says nothing about LP.

## Checks before data
1. STALE in H without tiles reproduces V2-9's FREE bit for bit on a short stretch (same machine).
2. With every curiosity weight 0, all learning arms give identical weights on a short stretch.
3. Noise tiles: entry succeeds in 50% ± 2% of 20,000 seeded attempts; puzzle tiles always block; colours never equal
   wall, food or shelter colours or each other; the open land stays connected.
4. LP: on simulated 50/50 events its mean stays below 0.01 after 20 events; on a fixed outcome it rises then returns
   to 0; it uses only past events.
5. The yoked SHAM-LP applies the recorded sequence; determinism; an interrupted run restarts from the start.

## Compute and time
5 trained arms x 16 seeds x 1M steps (about 2 hours each) plus tests, on Oracle and Google, the SHAM-LP runs after their
LP sources: about 12-16 hours. Must start by about 12 Dec (cloud credits end about 19-20 Dec).

## Expected (the assistant, before data; the council's in the round-table)
ERROR touches noise more than LP and BOTH: about 75%. LP learns faster than STALE: about 35%; BOTH: about 55%.
BOTH survives better than STALE: about 40%. LP beats SHAM-LP: about 35%. No home loss: about 70%.

## Limits (named now)
LP is measured on two small predicting parts only; one puzzle and one noise colour; obstacles only, so stakes are
small; staleness also feeds the planner a curiosity level in every arm (unchanged); 1M steps; no goals of his own yet.
