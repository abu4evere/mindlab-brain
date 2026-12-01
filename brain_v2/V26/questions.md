# V2-6: Can Bob learn to use a signal? (FROZEN PLAN)

**Frozen** 1 Dec 2026 (tag V26-frozen) with **the creator's sign-off** in chat: "yes sign off, freeze it and start"
(to "Do you sign off V2-6 as it is, or want changes?"). Council: `../next_after_V25/roundtable_next_2026-12-01.md`
(GPT, Gemini, DeepSeek, Grok; unanimous for this option). Any implementation detail not fixed below is recorded in
`amendment.md` before any study data.

**Why.** Four Brain v2 studies failed the same way (V2-2 to V2-5): a new input (the goal layer) was never used. Two
explanations fit: (A) the walker's brain cannot route a new input into its choices at all, or (B) it can, but the
input never predicted anything worth having (the drive reward pays only when hungry, and the hunger reflex keeps Bob
fed). The round-table (`../next_after_V25/roundtable_next_2026-12-01.md`; GPT, Gemini, DeepSeek, Grok) chose,
unanimously, a small test that separates the two before any reward change or bigger childhood.

**Question.** When the same goal input marks something that really is worth having, and that Bob cannot easily find
without it, does Bob learn to use it?

## The setup (V2-2's code, as close as possible)
- **The brain:** V2-2's GoalVIN on each RMS walker (seeds 1-16): the old walker exactly, plus the goal channel (a sixth
  map layer) and the goal level g, new weights starting at 0 (DeepSeek: the same input channel and format as V2-5).
  Adult fine-tuning as in V2-2: the walker's own actor-critic learning, 64-step segments, the same learning settings,
  **the drive reward unchanged** (no reward for using the signal).
- **The world:** CW2's world as in V2-2 (unchanged), plus one new thing: **flash food**.
  - At a random time (every 150 ± 50 steps), one meal (the normal +30 energy) appears on a random open cell 8 to 14
    steps from Bob, lasts 60 steps or until eaten, then is gone.
  - Bob sees it only as he sees any food: when it comes into his small view. So without help it is mostly missed.
- **The body:** the hunger reflex starts at energy **20** instead of 80, for every arm, in training and test (Gemini),
  so food really matters to Bob's own reward. The sleep reflex is unchanged; no carry reflex (as V2-2's GOAL arms).

## Arms (4 trained x 16 seeds, 1M steps each; plus one test-only arm)
| arm | what the goal channel shows | g |
|---|---|---|
| **SIGNAL** | the flash food's cell, while it exists | 1 while it exists, else 0 |
| **SHAM** | a wrong cell at the same distance from Bob, while flash food exists (the real one unmarked) | the same as SIGNAL |
| **NO-SIGNAL** | nothing | 0 |
| **FOODMARK** (positive control) | nothing; instead the flash food is written into Bob's **food memory**, an input he already uses | 0 |
| SIGNAL-OFF (test only) | SIGNAL's walker tested with the channel and g set to 0 | 0 |

FOODMARK is the key control (DeepSeek's "positive control"): it shows the flash food is reachable and worth eating when
Bob gets the information through a channel he already knows. If FOODMARK gains and SIGNAL does not, the problem is
learning a **new** input (explanation A). If FOODMARK does not gain either, the test itself is too weak and says nothing.

## Measures (per seed the mean over 50 lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples)
Test lands: CW2's test lands 990001-050 (not trained on), and unseen lands 995001-050.
- **Primary: flash meals eaten per 1,000 steps, SIGNAL − NO-SIGNAL**; a gain if the lower end is above 0.
- **"Bob learned to use the signal"** needs all three: the primary, **SIGNAL − SHAM**, and **SIGNAL − SIGNAL-OFF**, each
  lower end above 0 (GPT: beat both controls and lose it when the signal is switched off).
- **The test works:** FOODMARK − NO-SIGNAL lower end above 0. If not, the study reads "inconclusive", whatever SIGNAL does.
- **Inside the brain (Grok):** the value Bob's planner gives the marked cell with the signal on against off, on the same
  states (exploratory).
- Secondaries: moves toward the marked cell (SIGNAL vs SHAM); survival and lifespan; all meals; snapshots at 250k and
  500k steps (Gemini's time-box: a 500k reading is reported beside the 1M one).

## What each result would mean
- **SIGNAL learned (and FOODMARK works):** Bob's brain can learn a new input when it pays. The goal-layer failures were
  a reward problem, so the next step is option 1 (make finishing a goal pay), with this test as its baseline.
- **SIGNAL not learned, FOODMARK works:** the brain cannot learn a new input even when it pays: fix the learning rule or
  the way new inputs enter the brain, before any more Brain v2 parts.
- **FOODMARK does not work:** the test is too weak; it is not evidence either way.

## Checks before data
1. Zero check: with the new weights at 0, the channel empty, g = 0 and no flash food, the code reproduces V2-2's
   FT-NOGOAL training bit for bit (same machine).
2. Flash food follows its rule (timing, distance, lifetime, one meal); the sham cell is at the same distance and never
   the food's cell; FOODMARK writes only the food memory; the hunger reflex starts at 20 in every arm.
3. Determinism and resume.
4. A short pilot (seeds 1-2, test lives only, not reused): RMS walkers with FOODMARK on calibration lands, to confirm the
   flash food can be reached. One fallback fixed now: if they eat fewer than 0.2 flash meals per life, the flash food
   lasts 100 steps instead of 60 (decided before any study data).

## Compute and time
64 fine-tuning runs of 1M steps plus tests: about one day on Oracle (16 at once) and Google (8), as V2-2. Well before
the cloud credits end (about 19-20 Dec).

## Expected (before data)
- The assistant: primary above 0, about 45%; "learned to use the signal" (all three), about 35%; FOODMARK works, about
  80%.
- The council: GPT 75%, Gemini 75% (a clear diagnostic either way), DeepSeek about 45%, Grok about 45%.

## Limits (named now)
- An adult fine-tune, not a new childhood (fast, and the same setting where V2-2's goal went unused); if Bob learns here,
  a childhood version is a later question.
- Weakening the hunger reflex changes Bob's body for this test only; every arm has the same body.
- Success means Bob can learn to *use* a signal, not that he can make his own goals.

