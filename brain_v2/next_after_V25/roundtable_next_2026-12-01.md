# Round-table: the next Brain v2 step after V2-5 (1 December 2026, round 1)

The creator: "give these choices to council and lmk which one they going with". The same question
(`council_question_r1.txt`, neutral; the assistant's own preference not given) went to GPT (chatgpt.com, Instant),
Gemini (gemini.google.com), DeepSeek (chat.deepseek.com) and Grok (grok.com, Fast). Each answer is an opinion, not
sign-off. One round was enough: all four chose the same option, so no round 2 was needed to settle the choice.

Options: (1) make finishing a goal pay off (a reward change); (2) a varied childhood; (3) a smaller signal-learning
step first (can this learner use a new input at all when it predicts reward?).

## Votes
| member | choice | rejects | P(clear positive) |
|---|---|---|---|
| GPT | **3** | 1 postponed (task-specific behaviour), 2 premature | 75% |
| Gemini | **3** | 2 rejected (adds noise), 1 deferred (would mask an architecture flaw) | 75% (a clean diagnostic either way) |
| DeepSeek | **3** | 2 (expensive, does not explain the ignored input), 1 premature | about 45% |
| Grok | **3** | 1 for now (writes the behaviour into the reward), 2 (orthogonal) | about 45% |

**Unanimous: option 3.** Shared reasoning: four nulls in a row could come from the architecture failing to route a new
input into its choices, or from the reward never making the input matter; a small test separates the two before any
reward change or bigger childhood.

## Design points they insisted on
- **GPT:** keep the real walker, learning rule and goal-input pathway (simplify the task, not the brain); three arms with
  the same reward: informative signal, shuffled signal, no signal; unseen layouts; the informative arm must beat both and
  lose when its signal is switched off.
- **Gemini:** inside the real world, time-boxed (about 500k steps, 8 seeds) with a go/no-go gate set in advance;
  **weaken the hunger reflex during the test** (e.g. from energy 80 to 20) so that reward truly depends on the cue.
- **DeepSeek:** the same input channel and format as V2-5's goal layer; a positive-control cue and a sham cue; at least
  16 seeds; a criterion stronger than "moved toward" (reward obtained above sham and above signal-off).
- **Grok:** a low-dimensional signal present from the first step that nearly perfectly predicts a sparse, reachable
  reward the reflexes do not already deliver; measure behaviour (approach vs sham) and inside the brain (value with the
  signal on vs off); if both stay near zero, revise the learning rule before adding parts.

## What follows from each outcome (their shared reading)
- **Passes:** the learner can use a new signal; the goal nulls were an incentive problem, so option 1 (a goal payoff)
  becomes the next step, with better diagnostics.
- **Fails:** the problem is in the architecture or learning rule; fix that before any more Brain v2 parts.

Next: a draft plan for option 3 with these points, then the creator's sign-off (brain work is decided together).
