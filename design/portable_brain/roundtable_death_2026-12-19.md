# Round-table: what should death be for Bob? (19 Dec 2026)

Question: `council_death_q1.txt` (the same text to each). Every answer below is that model's **opinion, not sign-off**;
the creator decides. Condensed by Claude from the replies as read in the browser. Sources the models cite were not read
by Claude (record only) unless marked.

## ChatGPT ("Audit Bob's Learning Rules" chat)
- **C, with one change: one continuous, finite life in which some failures are recoverable;** C now, moving toward B in
  ACL ("whether knowledge can become older than any individual who possesses it").
- Bob cannot learn from his own final death, only from approaching it, escaping it and seeing it happen to others. Let
  fear, urgency, caution, self-preservation emerge; **do not program a fear of death or a wish to survive.**
- If every danger is recoverable and mortality is invisible, final death will barely shape decisions.
- Collapse: lost = time and chances, current plans, place if moved, some body resources; kept = learned weights,
  knowledge, memories of what happened, associations, goals. **Keep the map if he wakes in the same world** (fainting
  does not erase geography). Collapse should cost irreversible lifetime and never be a profitable way to restore energy.
- Lifetime: 6-10M steps (2,000-3,333 Mind Lab days) as a start.
- Risks: A reckless retries, no pressure to pass knowledge on; B dying before becoming intelligent; C exploiting recovery.
  All long lives risk catastrophic forgetting. **Bob's discount 0.97: a consequence 100 steps away has ~4.8% weight**, so
  a death millions of steps away needs longer-term prediction to matter.
- **Keep mortality outside the brain:** each body sets its vulnerabilities, recovery and lifespan; the brain learns what
  they mean. A dead Bob is never restored into the continuing population.
- Cited: Mery & Kawecki 2002 (learning ability evolves in flies); Carstensen (time horizons shape goals); Kirkpatrick
  et al. 2017 (keeping old skills); a 2023 Nature Communications study of agents learning by observation.

## Gemini
- **C, with collapse carrying real existential weight; C evolving into B in ACL.** B stalls accumulation in a solo
  world; A makes goals cheap (nothing is ever lost).
- Without real death, a mind learns to exploit resets (e.g. starving on purpose to teleport back).
- Don't hard-code "wipe the map" (that is world-specific): **lose the body/world state and the brain's fast working
  context (sub-goals, short-term traces); keep slow consolidated weights.**
- **Couple each collapse to irreversible wear** (a felt, finite vitality, or a collapse limit that brings final death
  closer), so early life is not invulnerable.
- Lifetime: ~50-150 days (150k-450k steps), tuned to when learning plateaus.
- Risks: A loss of plasticity, ossified habits, reset hacking; B most Bobs die in infancy; C reset-gaming and a
  lifetime too short (acts like B) or too long (acts like A); a grown-up moved into a new body must carry his age.
- Cited: loss of plasticity in long-running networks (Dohare et al., Nature); born-again networks; hippocampal vs
  neocortical memory; terminal states and risk aversion (Sutton & Barto); life-history theory; Carstensen; the Baldwin
  effect; Terror Management Theory (contested).

## DeepSeek (searched the web)
- **C.** A becomes a "museum" of old solutions and forgetting grows with length; B too little time.
- Collapse = a strongly felt, regret-like signal that drives consolidation and caution, not so strong it paralyses.
  Mortality salience has mixed effects (can raise risk-taking).
- Collapse: lose episodic memory of the place, the map, the goals, unconsolidated recent learning; keep semantic
  knowledge, skills, valuations.
- Lifetime: tens to low hundreds of days (10^4-10^5 steps).
- Cited: a 2025 continual-learning paper; mortality-salience studies; cumulative-culture simulations (teaching vs
  individual learning); a "death pedagogy" preprint.

## Grok (Fast)
- **C:** one brain accumulates across days while each stretch is finite and high-stakes.
- Without terminal risk the agent never learns that some losses are irreversible.
- Collapse: lose map/place, short-term goals, body state; keep skills, values, abstract models; strongly negative.
- Lifetime: tens to low hundreds of days.

## Claude's summary (checked against the code)
- **All four choose C.** Three (ChatGPT, Gemini, Grok) insist a collapse must cost something irreversible, or Bob will
  learn to use it. **Checked: today a new life starts with energy 150** (`E0` in `fast/life.cpp` / `adult.cpp`), so
  dying hungry does refill him: the reset-exploit is real in the current engine.
- **Agreed:** mortality belongs to the body, not the brain (ChatGPT), which fits the portability rule; fear of death
  should not be written in (ChatGPT); C now, B in ACL (ChatGPT, Gemini).
- **Disputed:** the map at a collapse (keep if same world: ChatGPT; lose only fast working context: Gemini; lose it:
  DeepSeek, Grok) and the lifetime (6-10M steps ChatGPT; 150k-450k Gemini; 10^4-10^5 DeepSeek, Grok).
- **A real catch (ChatGPT):** with discount 0.97, Bob cannot feel a death far ahead; whatever death is, he will only
  learn from collapses close in time and from seeing others die.

## The creator's decision (19 Dec 2026)
"i think until we create that base brain it should keep spawning but after death should mean death like ending death
should mean something later" ... "I love this sentence 'Death belongs to the body, not the brain'" ... "i like gpt's
answers and i like their way". So: while the base brain is being built, Bob respawns as now; once the base exists, death
becomes final, ChatGPT's way (one continuous finite life with recoverable failures that cost irreversible lifetime;
mortality set by the body; no written fear of death; real generations in ACL).
