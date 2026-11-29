# V2-5 round-table council (29 Nov 2026). Opinions, not sign-off.

Question text: `council_question_r1.txt` (the same to all four). GPT: the creator's main chat (Instant). Gemini: a new
chat (a suggested prompt was clicked by mistake first and answered; ignored). DeepSeek: new chat. Grok: new chat, Fast.

## Round 1 (summaries in Claude's words; the answers were read from each page)
**GPT:** (1) goal layer first, not both; a varied childhood is its own study. (2) keep the reward unchanged; do NOT
hunger-scale g yet; instead measure how often goal-directed actions lead to positive drive reward, especially when fed;
the set-point reward is "the biggest weakness". (3) 3 arms x 16 seeds; require CHILD-GOAL > CHILD-SHAM before claiming
goal information matters. (4) risks: motivation unresolved (could repeat V2-2), reflex interference, sparse goal
exposure (measure it), success = goal pursuit not goal generation. Estimates: primary 40%, ablation 35%, no-loss 60%,
all criteria 25%; design 93%.
**Gemini:** its reply contained two versions that contradict each other on (1): first "do both at once, or a varied
childhood first" (a single world lets the network memorise the layout and ignore the goal port), then "keep V2-5
isolated to the goal layer" (mixing makes a negative uninterpretable). (2) reward unchanged; gate g by deficit, e.g.
g proportional to max(0, 150 − energy), so the signal fires only when the reward is live. (3) 8 paired seeds per arm
first (1-1.5 days), expand the winner to 16. (4) risks: the goal channel may be suppressed early while the consequence
model is still empty and stay dead; 380 weights is tight. Estimates: 35% with static g, 55% with deficit-gated g.
**DeepSeek:** (1) goal layer first, not both (two changes destroy attribution); varied childhood next if this passes.
(2) reward unchanged; hunger-scaled g, and **the same g in all arms** (only CHILD-GOAL gets the marked place);
GOAL-ABLATE zeroes the place but keeps g; otherwise GOAL − NOGOAL confounds g and place; stratify test lives by
starting hunger. (3) keep 3 x 16; keep SHAM. (4) closest to fatal: goal irrelevance for a fed walker; control confound
if g differs; zero-inflated chains. Estimates: 20% as written, 30-35% with hunger-scaled g in all arms.
**Grok:** (1) goal layer first, cleanly. (2) hunger-scaled g (or a not-sated gate), drive untouched. (3) 16 seeds is the
minimum. (4) no fatal flaw; 55-60% with the scaling fix.

## Round 2 (`council_question_r2.txt`; Claude's facts from the code: hunger s already gates the Ws lens; reward = 10 x
drop in drive s^2 + f^2 + 0.05 x curiosity, death penalty; V2-2's g = experienced goal value / (2 x meal), NOGOAL g = 0;
counts reset every life, ~25% of CW2 lives saw a join. Gemini's first round-2 reply was an error; a shortened resend
added fact (e): a scripted parent forager is copied every 4th step for the first 2.4M steps and knows nothing of things)
**GPT:** keep g unchanged (the architecture can learn the hunger relation itself; scaling would impose it); NOGOAL empty
and g = 0; agrees with DeepSeek that GOAL-ABLATE should remove the place but keep g; 16 seeds; goal layer first; logs:
goal exposure, goal-channel gradient magnitudes. **Question to Claude:** does the parent ever show walking to an
experience-derived goal? Updated: primary 35%, all 20%, design 94%.
**Gemini:** holds the second version (goal layer isolated in CW2; varied childhood as V2-6). Changes its view: no hunger
scaling (fact (a) makes it redundant), NOGOAL g = 0, ablation strips the place and keeps g, **16 seeds** (changed from 8,
given ~25% join exposure). **Question:** with the goal channel silent for 90%+ of the parent-guided steps, are 1.6M free
steps enough, and are the goal-channel weights started at zero or small? Primary ~40%.
**DeepSeek:** withdraws the hunger-scaled g (redundant with s; would make the control non-empty). Diagnostics as GPT's,
made explicit (lives with g > 0, goal moves by hunger, reward fed vs hungry, goal-weight growth). New points: ABLATE as
the empty-goal condition (g = 0) with a separate place-only ablation if wanted; SHAM should carry the same g as GOAL if
it is to test the place. 16 seeds (8 only as a bug/exposure pilot). Updated: primary 25-30%, all 15-20%; the real flaw
is goal exposure and power. **Questions:** can per-life g > 0, joins and starting hunger be logged; can SHAM get matched g?
**Grok:** changes to GPT's view (no extra hunger g; controls g = 0); goal layer isolated; 16 seeds; primary 45-50%.

## Claude's answers to the questions (checked in the code)
- GPT: no. The parent is W3's scripted forager (`W3d/w3d.py`): every 4th step during the first 2.4M steps the child
  takes one supervised copy step toward what the Script would do; the Script knows nothing of things, stations or goals.
  The same parent for every arm (a shared limit); the readings at 2.4M (end of the parent), 3M and 4M show what happens
  once it is gone.
- Gemini: the child's own actor-critic learning runs on every step throughout, also while the parent is present (the
  copy step is an extra), so the goal channel can be learned from the start, not only in the last 1.6M. In V2-2 the new
  goal weights started at exactly 0; here too, so every other weight starts exactly as its RMS sibling's (and a zero
  weight still receives gradient whenever its input is non-zero).
- DeepSeek: yes, per-life logs of g > 0 steps, joins and time spent hungry are planned. Every life starts at energy 150
  (s = 0), so "starting hunger" does not vary; time hungry is logged instead. SHAM already carried the same g in V2-2
  ("a distance-matched wrong place, same g"); kept.

## What survived (consensus after round 2; no round 3 needed)
Goal layer first, isolated in CW2's world (4/4); reward unchanged (4/4); no hunger-scaled g, V2-2's g kept, NOGOAL
g = 0 (4/4, three changed their view after fact (a)); 16 seeds (4/4, Gemini changed from 8); SHAM with the same g;
two test-only ablations (ALL: layer and g = 0 as V2-2; PLACE: layer 0, g kept); explicit goal-exposure diagnostics.
Estimates for the primary: GPT 35%, Gemini 40%, Grok 45-50%, DeepSeek 25-30%.
