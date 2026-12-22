# Round 1 on "Bob without eyes" (22 Dec 2026): ChatGPT (6.3 Astra Extra High), DeepSeek (default web)

Question: `council_smell_snake_r1.txt`. Opinions only; the creator decides. **Gemini did not answer:** its tab froze
twice while the PC was busy with the curiosity pilot (6 runs at once); the round went on without it. Grok not asked.

## ChatGPT: approve, with two revisions (the sham and the self-collision measure)
1. Keep `1/(1+d)`: gives information even when food is far; exp could make early learning harder. One receptor is
   the interesting part (Bob must use movement and memory). Keep the two-apple ambiguity.
2. The moving sham has a predictability confound (real sources stay still). Use **two invisible "ghost apples"**: same
   placement rules as real apples, stay still until Bob reaches them, respawn normally on contact, give no food or
   growth. If compute allows, add a **constant NO-SMELL arm** (useful smell vs harmful distraction).
3. Joint sense: approve; **keep length in NO-JOINT** (else two things are removed at once). Joints are also a record of
   recent turns; interpret gains accordingly.
4. Self-collision exposure: better feeders grow longer and meet more chances to collide; report **self-collisions per
   1,000 steps, by body length**. Worm-like turning: measure the next turn after a smell change, leaving out eating and
   respawn steps, and account for wall nearness. Bootstrap paired seed-level differences, each seed's lives together.
   Most compelling: Bob finding on his own that falling smell is a time to turn. Freeze the smell function first.

## DeepSeek
1. `1/(1+d)` fair and learnable on 10 x 10; exp may vanish too early without eyes; treat the kernel as a robustness
   check, not the primary.
2. Fair in spirit, not exact: moving sources differ from still apples in time structure and predictability; match
   them, or use still random source pairs as the main sham.
3. Sensible as **local** proprioception, not the full body shape; keep length in NO-JOINT.
4. Misleading positives: sham mismatch; smell passing through walls and body is a global beacon unlike real smell; the
   two-apple sum is ambiguous; an extra input could help by itself (regularisation) rather than by meaning;
   survival/activity trade-offs in self-collisions; cherry-picking among secondaries.

## Agreed for draft v2
1. Smell stays `1/(1+d)` summed over apples, frozen before running.
2. **SMELL-SHAM = ghost apples** (ChatGPT's design, which also answers DeepSeek: still, same placement and respawn).
3. **A fourth arm, NO-SMELL** (smell always 0): the same body otherwise.
4. NO-JOINT zeros only the 10 bends; length stays.
5. Second primary: **self-collision deaths per 1,000 living steps** (exposure-adjusted), with a breakdown by body length.
6. Worm-like turning: next turn after a smell rise vs fall, leaving out eating and respawn steps, split by wall nearness.
7. Limits written down: smell passes through walls (a global beacon, unlike real diffusion around obstacles); the joint
   sense is local (first 10 joints), not the whole body.
