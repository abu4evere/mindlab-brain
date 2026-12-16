# V2-29: the delay wall: does feeling the predicted sickness now make Bob care? (FROZEN)


**Frozen 16 Dec 2026 with the creator's "yes freeze it and start the build"** (draft v3). Tag `V229-frozen`; any change
goes into `amendment.md` before the data it touches.
History: v1 (16 Dec 2026, `questions_draft_v1.md`, after the creator's "lets shelve SHAPE-1b and go with the delay
wall") -> the advisers' round 1 (GPT, Gemini, DeepSeek; Grok missed it: free limit; `roundtable_v229_2026-12-16.md`)
-> v2 -> round 2 (GPT, Gemini, DeepSeek; the creator: "go with B without Grok") -> v3. Frozen only on the creator's
yes. (The two-Bobs study, earlier pencilled as V2-29, becomes V2-30.)

## Why
V2-28 and V2-28b: when a food makes Bob sick 14 or 42 steps after the bite, his meal memory blames the right colour
(poison hurt 0.44 vs safe 0.13 at D 14), the planner sees that blame as a map channel, and still Bob eats the poison as
often as the safe food, even when it truly costs (survival 0.99 -> 0.90-0.94). The brain, not the reflex, takes those
bites. In V2-27 the same channel worked when the harm came at once. So the wall is the delay: actor-critic learning
(discount 0.97) does not tie "stepped onto the blamed colour" to a loss 14-42 steps later. **Knowing is there; caring
is not.** In Paper 1, a forecast felt now worked where looking further did not (V2-17). Animals bridge long
food-to-sickness delays this way: after a sickness the food's taste itself becomes unpleasant (conditioned taste
aversion; Garcia and Koelling 1966).

## Question and the claim it can support
If Bob's body makes him feel his own predicted sickness **at the bite** (sized by what his table expects), does he learn
to eat the poison less? Is it the right, colour-specific knowledge that does it? **Claim if YES (narrow, said in
advance):** a written body link makes learned knowledge of delayed harm motivating; not that Bob learned to care by
himself (the link is written, like V2-17's).

## The world: V2-28b's, unchanged
Bob's home world plus SAFE and POISON food patches (2 x 2 each, fixed, colours dealt per land); a poison bite gives +30
now and costs H = 50 energy exactly D steps later; D = 14 and 42; every other setting from V2-28b's frozen plan and
pilot. Test lands 910001-050, 50 lives per brain, learning off across lives, the table restarting each land and learning
within it. Childhood brains: V2-28b's (same seeds).

## The new piece: a felt-sickness ledger (written body rule; no new free number)
- **At every bite** (any food), the body opens a **liability** l = p(c) x H, where p(c) is the meaning table's current
  hurt for the bitten colour c (read at the bite) and H the sickness size. No fade.
- **Felt energy** = E - (sum of open liabilities). The drive (the reward Bob learns from) and the brain's energy input
  use felt energy, as V2-17's brain read felt hunger; the real energy, the body and the reflexes are unchanged.
- **Every liability closes exactly D steps after its bite**, whether or not a sickness comes (round 2: GPT and
  DeepSeek; Gemini close). A poison bite's sickness lands on that same step and is applied to real energy on its own,
  so for a poison bite the felt loss is l at the bite and H - l at the sickness (total H: the harm is moved, not
  doubled); for any other bite the liability simply ends at t + D. Every bite's prediction lasts equally long, and no
  sickness is matched to the bite that caused it. Declared: the body's rule knows the delay D (the brain is never told
  D). All liabilities close at death.
- With H = 0 every liability is 0 and the arm is MEM exactly (zero check).
- **Exact order (from Gemini's engine map, `agents/results/T003.md`):** p(c) is read before the bite's own provisional
  "not hurt" count enters the table (what the planner saw when choosing); a liability opened at step t closes at t + D,
  never on its own step, on the same step as any sickness due then. **No floor:** felt energy may go below 0 (the drive
  then rises above 2), so no cost is ever hidden; instead **death counts as at least as bad as the felt state just
  before it** (death value = max(2, felt drive before death)), so dying can never look like a gain. Liabilities are
  summed fresh each step in a fixed order (no running total), so C++ and Python agree exactly. "Bites taken with felt
  energy below 150" uses felt energy just before the bite; steps with felt energy below 0 are counted.
- Bob's drive is flat above energy 150 (s = max(0, 150 - E) / 150; drive = s^2 + f^2): a felt cost on a full Bob is not
  felt, exactly as a real sickness on a full Bob is not. The ledger moves the real harm earlier through the same body;
  it does not make it bigger. Reported: the share of bites taken with felt energy below 150.

## Arms (16 seeds; C++ step-6 adult engine, V2-28b's loop: 1M adult steps in this world, then tests)
| arm | the table (planner's map) | felt ledger | discount |
|---|---|---|---|
| **MEM** | meal memory (V2-28b) | none | 0.97 |
| **FELT** | meal memory | l = p(bitten colour) x H | 0.97 |
| **BLIND** (any felt cost) | meal memory | l = mean p over the three food colours x H, the same for every bite | 0.97 |
| **WRONG** (wrong knowledge) | meal memory | l uses the other new food's p (poison and safe swapped; ordinary food its own) | 0.97 |
| **FAR** (look further) | meal memory | none | 0.99 |
Each at D = 14 and 42: 5 x 2 x 16 = 160 jobs. In every arm the planner sees the same, true table; only the felt
ledger differs. V2-27's immediate poison (same body) is the reference ceiling (reused, not rerun).
Named, not added: DRIVE-ONLY (felt energy in the reward but real energy as the brain's input; GPT round 2);
eligibility traces (A2C's 64-step returns already span both delays inside a segment; FAR tests the horizon);
a learned link from table to feeling (later, if FELT works).

## Primary
**The poison share of new-food bites** (poison / (poison + safe), per brain over its 50 test lives), **FELT - MEM**, at
D 14 and at D 42, paired by seed; one-sided p by an **exact paired sign-flip test** over the 16 seeds (all 65,536 sign
assignments; p = share with a mean difference at or below the observed one); intervals by percentile bootstrap (10,000,
default_rng(0)); Holm over the two delays (smaller p <= 0.025, larger <= 0.05). A brain with no new-food bites has no
share: its pair is left out of that delay's test and counted. **A YES at a delay also needs all three guards:**
(1) **poison bites per 1,000 steps fall too** (FELT - MEM, 95% bootstrap upper end below 0: he eats the poison less,
not only relatively less); (2) safe bites per 1,000, FELT - MEM, 95% lower end above -20% of MEM's mean; (3) survival,
FELT - MEM, 95% lower end above -0.03.

## Secondaries
- **Colour-specific:** FELT - BLIND, poison share, each delay. **Right knowledge:** FELT - WRONG, poison share.
  **Looking further:** FAR - MEM, poison share. The same guards reported for every arm.
- Poison and safe bites per 1,000, all meals, survival, sicknesses per 1,000, per arm and delay.
- The table's hurt for poison and safe **at the moments of choice** (mean over bites), and at the end of lives.
- **Learning curves:** the poison share in training, per 100,000 adult steps; an arm whose share still falls over the
  last 200,000 steps (slope's interval below 0) is reported "unconverged".
- The share of bites taken with felt energy below 150; steps with felt energy below 0; mean open liability; **mean
  liability per bite by arm and food** (BLIND's size against FELT's).
- Poison and safe choices given a real opportunity (a full new-food cell next to Bob).
- Home survival vs V2-27's HURT brains (no loss: lower end > -0.03); V2-27's immediate-harm poison share as the ceiling.
- Self-testing pass-up (V2-28's definition), descriptive.

## Checks before data
Zero check (H = 0: every FELT-type arm = MEM bit-identically); the ledger step by step against a Python reference (open
at the bite, closed exactly D steps later or at death; felt energy in the drive and in the brain's input only; the
death value rule); FAR changes only the discount; BLIND's and WRONG's lookups; determinism; a short MEM run equal to V2-28b's
engine path; no liability ever negative; total felt loss over a poison bite's episode equals the real loss.

## Expected (the assistant, before data)
FELT lower poison share than MEM: D 14 65%, D 42 50% (blame is weaker at 42: +0.16). FELT below BLIND: 55%. FELT below
WRONG: 60%. FAR below MEM: 20%. Guards hold: 75%.

## Named limits
The felt link is written, not learned; its size comes from the table and H; one poison and one safe food; Bob alone; D
fixed within a world; FELT can only be as good as the knowing; the drive is flat above 150 (as for real harm); the body's rule knows the
delay D (each prediction lasts D steps), the brain does not.

## Compute
C++ step-6 engine gains the ledger, the lookups and a discount setting. About 10-25 minutes per job: 160 jobs fit the two
clouds' last day (they stop 18 Dec) if frozen by the morning of 17 Dec; otherwise the Uzbekistan PC after V2-24b.
