# V2-31: learning from another Bob's experience (a companion Bob) (FROZEN)

**Frozen 18 Dec 2026 with the creator's "yes go ahead freeze it and start"** (draft v4). Tag `V231-frozen`; any change
goes into `amendment.md` before the data it touches.

**Draft v4, 18 Dec 2026.** History: v1, v2 (17 Dec), v3 (after the creator's "All right, let's go with your
recommendation", 18 Dec), round 1 with ChatGPT, Gemini, DeepSeek and Grok (`roundtable_v231_2026-12-18.md`), v4 (this).
Earlier drafts kept as `questions_draft_v1.md` ... `_v3.md`. 

v4 changes after round 1: the companion stays **within 1 cell** (always in Bob's view: every bite seen, every cry
heard); its bites **do not use up food**; **SHAM keeps the real cries but scrambles the colours** of the seen bites;
NOWATCH reuses V2-30d's WARY brains; the testability gate needs a seen poison bite **and** its cry; more diagnostics.

## Why
- V2-30f (NO): cautious Bob (WARY, V2-30d) learned exactly how long harm takes and trusted bitten food sooner, but won
  back only 12% / 3% of the safe food he loses; his real limit is the **first bite** of a new food (untried safe food
  taken when offered about 3.5% of the time in the mixed world).
- Animals get past both the first bite and the first poisoning by watching others: a rat avoids a food after a
  companion fell ill from it, and young rats eat what healthy companions ate (Galef's social transmission of food
  preference; to be read and cited properly before the freeze). Children try a new food more readily after seeing an
  adult eat it.
- V2-26 showed Bob can use another Bob (going where an informed Bob is). This is the next step: one Bob's
  **experience** (harm and safety) passing to another, the smallest version of a cumulative mind.

## Question
When Bob lives beside a companion Bob that tastes foods and cries out when they make it sick, does he (1) eat less
poison **before he has ever been sick himself**, and (2) eat more safe new food, than a Bob whose memory ignores the
companion?

## The world
V2-30d's world (ordinary food, a safe new food, the poison: +30 at the bite, -50 sickness D steps later; colours new on
every land), delays **D = 14 and 42**. Plus **the companion** (scripted, not learning; stage 1: a best-case teacher):
- It stays **within 1 cell of Bob** (inside his 3 x 3 view): when it is farther it steps towards him. When it stands on
  or next to a food cell in Bob's view and has not tasted for 10 steps, it tastes one, choosing among the food kinds
  within reach **at random** (so its sicknesses carry information).
- Its bites **do not use up food** and it never blocks Bob or dies; it has its own random stream, so Bob's world is the
  same with or without it.
- It **gets sick D steps after each poison bite**, exactly as Bob does.
- **Bob's planner does not see the companion** (no new map channel): it can only change Bob's behaviour through Bob's
  memory of foods.

## The automatic pain cry (the creator, 17 Dec 2026)
When a sickness strikes any Bob, that Bob cries out automatically, loudness = energy lost / the largest possible loss
(every sickness here is 50, so every cry is 1.0). Nobody chooses to warn; listeners learn what it means. Bob hears
cries within 5 cells; the companion is always within 1, so he hears all of them and sees all its bites.

## The memory change (no new learned numbers)
WARY (V2-30d) unchanged for Bob's own experience, plus a second, **watched** copy of HAZ's tables:
- each companion bite Bob sees enters the watched exposure table (colour, step); each cry he hears enters the watched
  sickness table (weighted by loudness); the watched excess hazard per colour and gap uses HAZ's rule;
- **watched harm:** hurt(c) = max(own HAZ hurt, watched hurt, the caution term below);
- **watched trust:** the caution term becomes pi / (1 + n_c + m_c / 2), where n_c is Bob's own bites of c with outcome
  seen (as in V2-30d) and m_c the companion's seen bites of c whose outcome Bob has seen: 200 steps passed with the
  companion heard throughout and no cry linked to the bite, or the cry that HAZ's rule links to it. Missing information
  never counts as safety. A watched bite counts **half** an own bite (second-hand).
- The blame (MEAN's rule on Bob's own bites) and pi's learning use Bob's own experience only, as in V2-30d.

## Arms (16 seeds x 2 delays)
- **WATCH:** watched harm + watched trust (the full change); trained from the same home brains as V2-30d, with the
  companion present.
- **NOWATCH (the control):** the companion is there but Bob's memory ignores it. Because the companion uses no food and
  has its own random stream, this **is** V2-30d's WARY: its brains are reused (seeds 1-2 rerun bit-exact on the new
  build) and retested on this build with the companion present.
- **SHAM:** WATCH, but each seen companion bite is recorded under a colour drawn at random from that land's food colours;
  the cries are real and at their real times (timing and rate identical to WATCH; the colour information destroyed).
- **HARM-ONLY** (diagnostic, not in the verdict): watched harm without watched trust.

## Primaries (per delay; paired by seed; exact one-sided sign-flip; bootstrap; Holm over the 4 tests)
- **P1 avoid:** poison bites before Bob's own first sickness of the life (per life, mean over the brain's 50 lives; a
  life with no sickness counts all its poison bites), **WATCH - NOWATCH** (lower).
- **P2 trust:** safe food per 1,000 living steps (pooled per brain), **WATCH - NOWATCH** (higher).

**YES (avoid)** at a delay if P1 passes Holm, WATCH - SHAM on P1 has its upper bound below 0 (the information, not the
cries), and guards 1-2 hold. **YES (trust)** at a delay if P2 passes Holm and guards 1-3 hold. Both at a delay =
experience passed both ways.

Guards (one-sided 95% bootstrap bounds: 5th / 95th percentile of 10,000 resamples of seeds, paired by seed):
1. survival, WATCH - NOWATCH: lower bound above -0.03;
2. poison per 1,000 over the whole life, WATCH - 1.25 x NOWATCH: upper bound below 0 (watched trust must not raise
   poison);
3. all meals per 1,000, WATCH - NOWATCH: lower bound above -10% of NOWATCH's mean.

**NOT TESTABLE** at a delay if fewer than half of WATCH's test lives have at least one seen companion poison bite
**with its cry heard** before Bob's own first sickness.

## Secondaries
- **The clearest sign** (ChatGPT): safe food taken when offered with n_c = 0 and m_c >= 1 (a safe food Bob never ate
  but saw eaten safely), and poison taken when offered with no own sickness from it but a watched one.
- Poison in the first 300 steps of a life (any, and per 1,000); the median step of Bob's own first sickness (P1's
  competing risk, Gemini).
- WATCH - SHAM on P2; HARM-ONLY vs WATCH on safe food.
- P1 and P2 split by colours the companion was seen eating vs not; pi per arm (general boldness vs learning).
- Seen companion bites and heard cries per life; watched vs own hurt of poison and safe food at Bob's first chance at
  each; deaths by cause; home survival.

## Expected before data (the creator fills in; Claude's guesses)
P1 avoid YES at D 14: 60%, at D 42: 50%. P2 trust YES at D 14: 50%, at D 42: 45%.

## Build and compute
New in the C++ engine (`fast/adult.cpp`): the companion (moves, tastes, gets sick, cries), seeing its bites, hearing
cries, the watched tables, m_c and SHAM's colour scrambling. **Pilot before the freeze** (seed 17, not a study seed;
reports only): how often Bob sees companion bites and poison bites with cries before his first sickness; the map's
reward of a food at hurt pi, pi/1.5 and pi/2 on V2-30d's WARY brains (Gemini's threshold question). **Checks before
data:** the companion's rules; the watched tables replayed in Python; zero check: NOWATCH equals V2-30d's WARY step for
step with the companion present; SHAM's cries equal WATCH's in number and timing. Jobs: WATCH, SHAM, HARM-ONLY adult
(96) + 4 reruns + tests, on the Azure VM.
