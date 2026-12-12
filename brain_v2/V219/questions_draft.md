# V2-19 (sketch): Remember the moment that mattered (look-back credit) (DRAFT; contingent on V2-17)

**Status: sketch, 12 Dec 2026**, written while V2-17 runs. It goes forward only if V2-17 fails or is weak, and only after
the council and the creator. Background: `D:\acl\docs\research\long_term_credit_2026-12-12.md`,
`D:\acl\docs\brain_next_options_2026-12-12.md` (route A).

## The idea
V2-16 and V2-17 predict *forward* (from now, how much hunger lies ahead). Published answers to long gaps (Temporal Value
Transport, 2019; RUDDER, 2019) work *backward*: when the outcome arrives, the agent recalls the earlier moments that
resemble its cause and moves the credit there. For Bob: when a winter hurts, recall the notebook moments most similar to
what came before it, and learn from the pain at those moments too.

## Sketch of the mechanism (to be fixed with the council)
- **A notebook:** Bob keeps his last N moments (N about 400: longer than autumn plus the start of winter), each as his
  body levels and their slow traces (V2-17's 11 features) plus the action taken and the state for the actor-critic.
- **Recall by similarity, not by label:** at each step where the drive rises sharply (pain), score every notebook moment
  by how well it predicts this pain (a small learned linear key on the 11 features, trained to predict "pain within the
  next H steps" from the notebook), and pick the top k.
- **Transport:** add a share of the pain (as negative reward) to those recalled moments in the next learning update,
  so the actor-critic learns "what I did then led to this". Nothing names autumn or winter; the recall is learned.

## Arms (sketch)
LOOKBACK (W) and LOOKBACK-U (U); a SHAM that transports to random notebook moments (same amount of extra credit, wrong
moments); comparison arms reused (FROZEN, FREE, V2-17's best arm).

## Measures
As V2-15 to V2-17 (fill-up, signature vs U, survival, beats FREE, probes, no-loss), plus: which moments were recalled
(share in late autumn vs elsewhere), W vs U.

## Feasibility first
A toy check before any Bob: a 1-D corridor where a cue precedes a delayed pain by 200 steps; the mechanism must assign
credit to the cue and the sham must not.

## Open questions
1. Is a learned "recall key" fair, or does training it to predict pain smuggle in the answer?
2. How much compute does a notebook of 400 moments cost per step for a 280-number brain?
3. Should the recall feed the critic only (values) or the actor too?
4. After the cloud credits end, can this run on the two PCs within a week?

## After reading the TVT paper (12 Dec 2026; automated summary of the open full text, PMC6864102)
How Temporal Value Transport actually works (Hung et al. 2019), and what changes in this sketch:
- The agent stores an encoded state every step and **reads its memory by content similarity** (attention weights over
  past rows). When a read is **strong** (read strength above a threshold), the **value estimate at the read time**
  (not the raw pain) is added to the reward of the past steps it read, in proportion to the read weight:
  r_t += alpha x w_t'[t] x V(t'+1).
- Value is **only transported to steps further back than about 1/(1-gamma)** (for Bob's 0.97, about 33 steps): recent
  steps are left to ordinary learning.
- Tested with 30-60 s delays filled with distracting, noisy rewards; agents without it learned only when the distractor
  noise was low. Limits the authors state: it can hurt tasks that need only short-term credit, it learns slowly, and it
  never triggered in one hard game (Montezuma's Revenge).
**Changes to the sketch:** transport the critic's value at the recall moment, not the pain itself; keep the
1/(1-gamma) exclusion window and a read-strength threshold; the recall must come from Bob's own memory reads (his notebook
keyed by his 11 features), not from a key trained on pain. The no-loss gate matters more here (the authors' warning
about short-term tasks).
