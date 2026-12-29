# Mind Lab: raising Bob, a small brain that learns only from its own life

**Can a mind that thinks for itself grow from simple rules, with no answers written in?**

**Bob** is a small neural network, about ten thousand numbers, with no language model inside. Nobody tells him what
anything means. Only two things are built in: the feelings of his body (like hunger), and a pull toward what he is still
getting better at (curiosity). Everything else he has to learn by living.

![One real moment in one Bob's brain: he is hungry, there is good food one step to his left, and he goes left](design/bob_brain_moment.webp)

*One real moment in one Bob's brain. He is hungry, there is good food one step to his left, and he goes left. This Bob is
from a test; the outer ring of cells, wired like a fly's, is not in the main Bob.*

Mind Lab is part of the [Artificial Civilization Laboratory (ACL)](https://github.com/abu4evere/artificial-civilization-laboratory),
an independent research project by [Abdurashid Khudoyberdiev](https://khudoyberdiev.com/). ACL is a world of early people
where only nature is programmed. Its people survived for centuries but hardly built on what they learned, so since
November 2026 the world is frozen and the mind is being built here.

**In plain words:** [Bob's story](https://khudoyberdiev.com/bob.html) · [be Bob for three minutes](https://khudoyberdiev.com/be-bob.html)

## Where Bob is now (29 December 2026)
He has one shared brain that moves from body to body: a button presser, a snake, a snake in 3D, and a body in a land with
fruits, winters and other Bobs.

### What he can do
| | result | record |
|---|---|---|
| **Go away and come home** | After trips to another world the main Bob lives 164 steps a life in Snake and eats 5.2 apples. The Bob before him: 122 steps and 3.4 apples. 720 new Bobs, plan frozen first, counted twice. Right after a trip he is clumsier than another version we tested | [findings](design/portable_brain/findings_who_lives_best.md) |
| **Find food without eyes** | With only a nose he scores 83 of 100 before living elsewhere and 74 after (0 is guessing). 75 of 96 did every part alone. This is a second Bob, who finds 36% fewer apples in Snake | [worm exam](design/portable_brain/worm_night_2026-12-27.md) |
| **Hold two opposite rules** | With many small cells wired like a fly's, 46% of rooms right in both houses, against 18.5% without them. A test Bob, one small world | [findings](design/portable_brain/findings_fly_cells.md) |
| **Learn Snake from nothing** | 7.83 apples a life; random moves get 0.33. No frozen plan for this one | [findings](portable/studies/candidate_b_validation) |
| **Live as a people, and grow** | Bobs have children and die, and a child gets how its parent's brain is built, with small changes. After about 85 generations brains were 2.6 times as big where a bigger brain costs nothing (more than luck alone makes them), and a third smaller where it costs a lot of food. An early look, counted twice | [the long look](design/portable_brain/long_look_v1.md) |

### What he cannot do yet
| | result | record |
|---|---|---|
| **Keep everything** | About half of his Snake skill (53%) is left after the first trip | [findings](design/portable_brain/findings_who_lives_best.md) |
| **Want something when he needs nothing** | In a land where he is always full he seeks nobody, has no favourite place and goes round in small circles | [stays full](design/portable_brain/stays_full_v1.md) |
| **Use another Bob** | Some fruits are too hard for one body. Two Bobs do open them together, but nothing shows that they learned it | [hard fruit](design/portable_brain/new_acl_v1.md) |
| **Beat luck in Button World** | He survives 97% of lives there. Random presses survive all of them | [findings](portable/studies/curiosity_wake/findings.md) |
| **Survive in Crafter** | In this game made by others he lives only a little longer than random moves | [looks](design/portable_brain/crafter_looks_v1.md) |
| **Carry a skill to a new world** | Practice in flat Snake gave no clear gain in 3D Snake | branch `pilot/snake-3d-transfer` |

### What is happening now
**Did the brains grow because it paid?** They became bigger where that was free. Now newborns with those late brains live
side by side with newborns built like the first parent, in 96 new lands at each price. If the late ones live longer, what
grew was better. If not, we can only say that it grew. Nobody picks the winners, and the plan and the guesses were written
before the first life: [the long look](design/portable_brain/long_look_v1.md).

## The first Bob's results were taken back
In December 2026 an [audit](AUDIT_meanings_2026-12-18.md) found that my own code had been helping the first Bob (November to
mid-December): a parent whose moves I had scripted, reflexes that knew where food was, a view from above, and a sense that
told him winter was coming. His results stay in the record, in `workbench/` and `brain_v2/`, but **they do not count until
they are run again with a clean Bob.** One clean rerun is done (`brain_v2/V234`): without that help he survives 77% of
lives on new lands, and none when what he learned is scrambled.

## How a study is done
1. **A draft**, attacked by several AI models acting as critics (GPT, Gemini, DeepSeek, Grok). Their view is an opinion, never a sign-off.
2. **A frozen plan:** what counts as a "yes" is written down and tagged before there is any data. 110 plans here carry such a tag.
3. **Checks and analysis code**, committed before the first result.
4. **A second count** of the key numbers by a separate AI session that has not seen the first one.
5. **The findings**, with every "no". Corrections are added, never written over.

Small early tests, called *looks*, skip some of these steps. They are hints, and their records say so.
No outside person has repeated these results yet, and nothing here is peer reviewed.

I use AI tools heavily for code, checking and review. The questions, the decisions and the direction are mine.

## Where things are
- `portable/`: the brain Bob has today, his worlds and bodies, and the studies done with them.
- `design/portable_brain/`: his design, the plans, the critics' reviews and the findings.
- `PRIOR_WORK.md`: what others did before, and what is not new here.
- `workbench/`, `brain_v2/`, `exam_crafter/`, `body/`, `levin/`, `scorecard/`: the first Bob's time.

The code is Python with NumPy, and C++ for the growing land. Studies run on my own computers and rented cloud machines, never on GitHub.
