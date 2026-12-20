# Round-table round 2: the council filters the whole design (19 Dec 2026)

Question: `council_filter_q2.txt` (design_draft_v1.md condensed, the same text to each). Opinions, not sign-off;
condensed by Claude from the replies as read in the browser. Grok: out of its free tier.

## Verdicts
All three: **build after changes**, not as is, not rethink. ChatGPT: "freeze the principles and leave the architecture
open to revision."

## Agreed flaws (all three or two of three)
1. **No working memory** (all): the same senses can hide different histories (fog, delayed effects, turned away); give
   the encoder a short recurrent memory of recent senses, actions and body changes from the start.
2. **The code drifts under every memory** (Gemini, ChatGPT): when the encoder learns online, stored transitions, graph
   nodes, meanings, habits and even learning progress silently break. Use a slowly updated reference encoder (or
   frozen-per-phase codes) and keep some raw sense sequences for replay.
3. **The transfer promise is not honest as written** (Gemini, ChatGPT): Mind Lab and Crafter have different senses and
   actions, so nothing concrete can carry over without per-body input/output adapters around a shared core; retention
   and transfer are different achievements; "20% faster" should be an ambition, not the test of portability. Test
   transfer first between worlds with the same interface.
4. **Learning progress is under-specified** (all): a "held-out set per kind of situation" needs categories nobody gave
   and is an oracle; use online error before update, past minus recent, minus what is predictable without the action
   (controllability), statistically sustained.
5. **Death and memory contradict** (DeepSeek): "kept across lives" must apply only to the respawn phase; list what
   survives a collapse and what a final death; and how a cost in lifetime is felt (if unsensed it is a hidden gift).

## Hidden gifts still in the draft
- "Safe boredom", "high stakes", "familiarity", "surprise" must be estimated from experience, never defined by us (all).
- Who decides that two experiences are "the same situation" or "a kind of situation"? (ChatGPT, DeepSeek)
- A convolutional pixel encoder gifts 2D locality; "similar things get similar guesses" gifts a distance metric unless
  similarity is learned from consequences (Gemini).
- Replay "in rest" is a compute gift unless dreaming costs real time and vulnerability (Gemini).
- **Never tell Bob that his body, world or action mapping changed; he must discover it** (ChatGPT).
- "Relief" must be computed only from need signals; "blocked" only a learned outcome (DeepSeek).

## Cut for a first version (buildable in weeks on CPUs)
Keep: a small recurrent encoder, one-step action prediction, 2-3-step imagination, a simple learned value, a small
episodic replay buffer (replay in v1, all three), prediction-error tracking. Postpone: Crafter pixels, social learning,
the full situation graph and long reach, outcome modes, neuron renewal, habits and arbitration (ChatGPT), a separate
meaning memory (the action model does most of it; merge keys: Gemini, ChatGPT).

## Build order and the riskiest assumption
- Riskiest (all): that Bob can build an inner code good enough to predict and control an unfamiliar world (no aliasing,
  no everything-looks-new). Test it first.
- ChatGPT's first experiment: buttons plus a hidden state (a signal appears, disappears; the right button depends on
  it; the relation later changes without warning); then a two-step problem needing a never-executed combination.
- **The decisive experiment (ChatGPT): A -> B -> A, where A and B look identical but obey different action
  consequences, with no announcement; does Bob relearn A faster the second time while keeping B?** Gemini: move such
  cross-world shifts forward, right after short planning.

## Missing pieces
Working memory; context inference (knowing when old knowledge applies again); temporal abstraction (reusable
multi-step skills); attention under a fixed compute budget; uncertainty about ignorance vs true randomness;
controllability detection; affect tagging of memories; body-side signal channels for ACL later; arousal that modulates
learning and search depth.
