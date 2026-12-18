# V2-31: learning from another Bob's experience (a companion Bob), DRAFT v3

**Draft v3, 18 Dec 2026, after the creator's "All right, let's go with your recommendation"** (v1 and v2 kept as
`questions_draft_v1.md`, `questions_draft_v2.md`). Not frozen. Next: the advisers' round 1, then the creator's yes,
then freeze (tag `V231-frozen`).

What changed from v2, and why (V2-30f's lesson): the cautious Bob of V2-30d (WARY) is the base brain (the one clear YES
of the poison line). V2-30f showed his real limit is the **first bite** of a new food, not the wait after it (he takes
untried safe food when offered only ~3.5% of the time in the mixed world). So the study now asks for both halves of
learning from another: **"that made it sick" (avoid)** and **"that was fine for it" (trust)**. The other Bob becomes a
**companion** that forages near Bob, and Bob's planner does not see it at all, so Bob cannot gain by following it.

## Why
- **Eyes for others** (V2-26): with teaching, Bob found moved food twice as fast by going where an informed Bob was.
- **Memory of harm** (HAZ, V2-29b) and **caution with new food that fades** (WARY, V2-30d): survival back to normal,
  poison cut 76-81%; but the caution costs safe food (V2-30e, V2-30f).
- Animals get past both problems by watching others: a rat avoids a food after a companion fell ill from it, and young
  rats eat what they smelled on the breath of a healthy companion (Galef's social transmission of food preference; to
  be read and cited properly before the freeze). Children try a new food more readily after seeing an adult eat it.
- This is the first time one Bob's experience would pass to another: the smallest version of a **cumulative** mind.

## Question
When Bob lives beside a companion Bob that eats foods and cries out when they make it sick, does he (1) eat less poison
**before he has ever been sick himself**, and (2) eat more safe new food, compared with a Bob whose memory ignores the
companion?

## The world
V2-30d's world (ordinary food, a safe new food, the poison: +30 at the bite, -50 sickness D steps later; colours new on
every land), delays **D = 14 and 42**. Plus **the companion** (scripted, not learning; stage 1):
- It stays near Bob: if it is more than 2 cells from Bob it steps towards him; otherwise it walks to a food cell within
  2 cells of Bob and eats it the way Bob eats, choosing among the food kinds it can reach **at random** (so its
  sicknesses carry information), at most one bite every 10 steps. It never blocks Bob and never dies.
- It **gets sick D steps after each poison bite**, exactly as Bob does.
- **Bob's planner does not see the companion** (no new map channel): it can only change Bob's behaviour through
  Bob's memory of foods. Its bites do use up food, the same in every arm that has it.

## The automatic pain cry (the creator, 17 Dec 2026)
When a sickness strikes any Bob, that Bob cries out automatically, loudness = energy lost / the largest possible loss
(every sickness here is 50, so every cry is 1.0). Nobody chooses to warn; listeners learn what it means.
- **Hearing:** within 5 cells, no direction (the companion is always within 2-3 cells, so Bob hears all its cries).
- **Seeing a bite:** only when the companion is inside Bob's 3 x 3 view (which colour, at which step).

## The memory change (no new learned numbers)
WARY (V2-30d) unchanged for Bob's own experience, plus a second, **watched** copy of HAZ's tables:
- each companion bite Bob *sees* enters the watched exposure table (colour, step); each cry Bob *hears* enters the
  watched sickness table (weighted by loudness); the watched excess hazard per colour and gap uses HAZ's rule;
- **watched harm:** hurt(c) = max(own HAZ hurt, watched hurt, the caution term below);
- **watched trust:** the caution term becomes pi / (1 + n_c + m_c / 2), where n_c is Bob's own bites of c with outcome
  seen (as in V2-30d) and m_c the companion's seen bites of c whose outcome Bob has seen (200 steps passed with no cry
  linked to it, or the cry that HAZ's rule links to it); a watched bite counts **half** an own bite (second-hand).
- The blame (MEAN's rule on Bob's own bites) and pi's learning use Bob's own experience only, as in V2-30d.

## Arms (16 seeds x 2 delays; all trained from the same home brains with the companion present)
- **WATCH:** watched harm + watched trust (the full change).
- **NOWATCH (the control):** the companion is there (same food use, same cries) but Bob's memory ignores it (= WARY).
- **SHAM:** WATCH, but the companion's cries come at random steps, as often as WATCH's (cries carry no information).
- **HARM-ONLY** (diagnostic, not in the verdict): watched harm without watched trust (does the trust half add food?).
- Reference only: V2-30d's WARY tests (Bob alone).

## Primaries (per delay; paired by seed; exact one-sided sign-flip; bootstrap; Holm over the 4 tests)
- **P1 avoid:** poison bites before Bob's own first sickness of the life (per life, mean over the brain's 50 lives;
  a life with no sickness counts all its poison bites), **WATCH - NOWATCH** (lower).
- **P2 trust:** safe food per 1,000 living steps (pooled per brain), **WATCH - NOWATCH** (higher).

**YES (avoid)** at a delay if P1 passes Holm and: WATCH - SHAM on P1 upper bound below 0 (the information, not the
noise), and guards 1-2. **YES (trust)** at a delay if P2 passes Holm and guards 1-3. Both at a delay = experience passed
both ways.

Guards (one-sided 95% bootstrap bounds, paired by seed):
1. survival, WATCH - NOWATCH: lower bound above -0.03;
2. poison per 1,000 over the whole life, WATCH - 1.25 x NOWATCH: upper bound below 0 (watched trust must not raise
   poison);
3. all meals per 1,000, WATCH - NOWATCH: lower bound above -10% of NOWATCH's mean.

**NOT TESTABLE** at a delay if fewer than half of WATCH's test lives have at least one seen companion poison bite
before Bob's own first sickness (the companion gave too little to learn from).

## Secondaries
Seen companion bites and heard cries per life (before Bob's first sickness; all life); watched vs own hurt of poison
and safe food at Bob's first chance at each; safe taken when offered at n_c = 0 (V2-30f's measure); poison after Bob's
own first sickness; HARM-ONLY vs WATCH on safe food; deaths by cause; home survival.

## Expected before data (the creator fills in; Claude's guesses)
P1 avoid YES at D 14: 60%, at D 42: 50%. P2 trust YES at D 14: 50%, at D 42: 45%.

## Build and compute
New in the C++ engine (`fast/adult.cpp`): the companion (moves, eats, gets sick, cries), seeing bites in view,
hearing cries, the watched tables and m_c. A pilot before the freeze (seed 17, not a study seed) reports only how often
Bob sees companion bites and hears cries. Checks before data: the companion's rules; the watched tables replayed in
Python; **zero check:** NOWATCH with the companion removed equals V2-30d's WARY step for step; SHAM's cry count equals
WATCH's. About 128 adult jobs + tests on the Azure VM.

## Questions for the advisers (round 1)
1. Is a companion the planner cannot see the cleanest design, or should Bob also see it (and then may learn to follow)?
2. Should a watched bite count half an own bite, the same, or less? And watched harm in full?
3. Are the two primaries (poison before his own first sickness; safe food per 1,000) right, and is NOWATCH the right
   control (rather than Bob alone)?
4. What could make WATCH win for the wrong reason?
5. Anything that makes the companion's choices or nearness unrealistic or unfair?
