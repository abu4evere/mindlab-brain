# V2-24 (DRAFT, not frozen): would a standard AI agent prepare for winter too?

**Status: draft by the assistant, 14 December 2026**, at the creator's word ("yes add the baseline to the plan after
V2-23"), for paper 1 (`D:/mindlab/papers/paper1_winter/outline.md`). It needs the round-table, a frozen plan and the
creator's yes before any code or data.

## Why
Paper 1's claim: a slow, felt memory of hunger lets Bob (a small learned planner) fill up before warned winters
(V2-17), and a longer horizon alone does not (V2-15). Every reviewer will ask: **would an ordinary modern agent, a
recurrent neural network trained by standard reinforcement learning with the same senses and the same reward, learn
to prepare without our memory?**
- If it does not, while Bob does, the felt memory is shown to add something a standard learner lacks.
- If it does, we must know it before a reviewer tells us. The paper then becomes about the mechanism and what each
  agent needs, not about being first.

## The standard agent (proposed; numbers to be set by the council and a pilot, then frozen)
- **Senses:** exactly Bob's.
  - The same 5-channel remembered map (15 × 15).
  - The same body levels: hunger, tiredness, curiosity, the season sense.
  - Its own position.
- **Network:** a small convolutional encoder, a GRU (the standard recurrent memory, so it can hold the warning over
  time), and actor and critic heads. Roughly 20-50k numbers, about 100 times Bob's 281.
- **Learning:** A2C with the same segment length, discount 0.97 (and a 0.995 arm), entropy bonus and gradient clip as
  Bob. PPO as a check arm if A2C fails to learn the home world at all.
- **Reward:** the same drive reward Bob learns from (the fall in hunger² + tiredness², plus 0.05 × curiosity; the
  drive at its maximum at death). It has no hunger memory, nothing felt beyond the body.
- **The same reflexes** (sleep, hunger), so the comparison is about the brain, not the body.

## Arms (proposed; 16 seeds each)
| arm | what | role |
|---|---|---|
| GRU | the standard agent, trained from scratch: first the home world (no seasons) to criterion, then the season world W | the baseline |
| GRU-U | the same in the U world (autumns that predict nothing) | its sham: is any filling up because of the warning? |
| GRU-MEM | GRU given V2-17's felt hunger memory as an extra input and in its drive | does the felt memory help a standard agent too? |
| ANTIC2R | V2-17's saved results, Bob's | the reference |

Budget: the standard agent gets **at least Bob's total experience** (BEST's 4M home steps plus 1M season steps), and
more if its learning curve is still rising (a frozen curve rule, as V2-15's).

## Measures (V2-17's, unchanged)
Energy at winter onset; the season signature (W against U); alive past the last winter; the probes (autumn without
winter, winter without autumn).

## Primary (proposed)
GRU's fill-up against an untrained GRU and its season signature against GRU-U, each paired by seed. Then
**ANTIC2R − GRU** on fill-up and survival: does Bob prepare more than the standard agent?

## Expected (the assistant, before data; to be restated when frozen)
- GRU learns the home world: 70%.
- GRU fills up before winter because of the warning: 30%.
- Bob beats GRU on survival past the last winter: 65%.
- GRU-MEM beats GRU: 50%.

## What is needed
- **Software:** PyTorch (free, CPU version), installed on the PC and the clouds, with the creator's OK. Or a hand-written
  GRU in numpy/C++, which is slower to build.
- **Compute:** the world runs in the C++ engine (step 4 must pass first). PyTorch gives the network; a bridge passes
  observations and actions each step.

## Questions for the round-table
1. Which standard agent would a reviewer accept: A2C-GRU, PPO-LSTM, or both?
2. What budget is fair against Bob's pretraining (BEST's 4M home steps)?
3. Should the standard agent see the whole remembered map (as Bob) or only a local view?
4. Is GRU-MEM worth its cost in this study, or a follow-up?
