# V2-4 round-table, 28 Nov 2026 — each answer is that model's opinion, not sign-off

Asked at the creator's request ("yes turn it into a plan and ask council"), creator present in chat. Same text to GPT,
Gemini and DeepSeek (`round1_prompt.txt`, `round2_prompt.txt`); Grok at its free limit, not asked. Summaries, close to
the models' own words.

## Round 1 (the draft, `questions_draft.md`)
**GPT (94%).** 1 distillation, yes: cleaner than CLEAR; keep the critic part but watch whether old values block B; the
old choices at reflex-overridden states are kept, not made correct. 2 surprise: more general, fewer designer
assumptions; SHAM-TAG right; record how much reflex steps make up the top tags. 3 strongest objection: matching FREE
when FREE did not learn does not show lifelong learning, a frozen brain could pass; keep it as a retention test but
require improvement over FROZEN for the learning claim; two separate conclusions. 4 keep B250. 5 keep NOISE; equal
distance is not equal function; keep the gate. 6 one dose; log gradient norms, policy divergence, consecutive updates;
no claim that sleep helps without a timing-matched control. 7 audit that the notebook holds R2/A5s situations; measure
retention on independent home states; report compute; handle multiplicity for "SLEEP or SLEEP-TAG"; call it selective
consolidation, not selective forgetting.

**Gemini (91%).** 1 distillation, yes; critic-only leaves the policy free, V-trace adds variance. 2 danger: in a well-fed
world |TD error| favours routine meals; SHAM-TAG right. 3 no: a frozen walker passes; require B − FROZEN lower end > 0
(or dominance over SLOW). 4 keep B250 (credits). 5 NOISE worth it, gate unchanged. 6 one dose; use the snapshots for the
dose trajectory. 7 stratify the notebook (at least 20-30% reflex-overridden states); batch owed updates.

**DeepSeek (72%).** 1 distillation, yes. 2 surprise: dense, fits the story; danger sparse and tied to death; SHAM right;
one tag. 3 yes, "not worse than FREE" + no home loss is the honest question, but state the margin and do not read a null
learning result as success. 4 keep B250. 5 keep NOISE; if fragile, report R2/A5s as non-diagnostic; no gate change.
6 one dose; log backlog and sleep fraction. 7 fix the SHAM permutation seed; check near-zero gradient with a notebook
from current weights mid-learning; YES against the same frozen FREE/FROZEN.

## Round 2 (settlements A-E, `round2_prompt.txt`)
A surprise by majority, top-10% make-up reported. B two conclusions (B1 = V2-3's primary, the YES; B2 reported only),
97.5% for two arms. C stratified notebook, at least 25% hard states. D retention KL on 2,000 independent home states;
consolidation logs; SHAM seed; mid-learning zero-gradient check. E "selective consolidation", no sleep-timing claim.

**GPT (96%).** Accepts A, B, D, E. A: also report the effective sampling concentration. B: B2's positive mean is
descriptive only. C: hard states are not R2's detour situations; audit detour-like states separately (not on test
lands) and freeze the sampling before training. D: fix a numerical tolerance and test policy and critic gradients.
Approve after C and D's tolerance. Remaining limit: success would show protection, not that Bob knows what to keep.

**Gemini (94%).** Accepts A-E, no blocking objection, freeze now. Add a cap on owed updates paid at once.

**DeepSeek (78%).** Accepts A-E, no blocking objection. A: give the danger-tag make-up as a footnote. B: add B − FREE
lower end > −0.03 to B1 as well. C: seeded stratification rule, exact criteria, realised share reported, no redraws.
D: state the retention states' seed and that they are on no test land. E: "selective consolidation (no deletion)" up
front.

## Adopted in `questions.md`
All of the above: surprise tag (danger make-up as a footnote; effective sample size); B1 with B − FROZEN > 0 and
B − FREE > −0.03 at 97.5%, B2 descriptive; stratified notebook by a seeded rule (20261204), R2-like states audited from
stored maps; retention KL on lands 85,000,000+; tolerance 1e-9 for policy and critic gradient checks; backlog cap 64 per
payment; NOISE seeded 20261205; claim wording. Not adopted: Gemini's danger tag (majority surprise) and dropping the
snapshots (DeepSeek, optional; they cost little).
