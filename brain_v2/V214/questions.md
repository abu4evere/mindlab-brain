# V2-14: does Bob keep closing the gap? (longer adult learning in the hungry world) — FROZEN PLAN

**Frozen** 10 Dec 2026 (tag V214-frozen). The creator: "what will come next now ... we gotta run something then wrap up
everything to another claude"; the assistant proposed this study in chat and started it on that go-ahead. No council
(a continuation of V2-9's FREE arm with nothing new in Bob).

**Why.** CC2: in V2-9's hungry world (H) an oracle forager survives every life; Bob after 1M steps of adult learning
(V2-9's FREE) survives 0.698, 70% of the gap from random moves. Does more of the same learning keep closing the gap, or
has his brain reached its limit there?

## Design
- **Start:** V2-9's FREE nets after 1M steps in H (`../V29/output/net_FREE_{seed}.npz`), seeds 1-16.
- **Continue** V2-9's adult loop unchanged (A2C on 64-step segments, the drive reward with staleness curiosity, the
  reflexes acting, bump lessons on, constant rate) for **2M more steps** in H; training lives on new lands
  (81,000,000 + 1000 x seed + i, never used before); a kept net at +1M (2M total) and +2M (3M total).
- **Tests** (V2-9's, unchanged): H survival on lands 997001-050, reflexes on; home: V2-7's BARE (fresh-land survival,
  A5s) and R2, at 3M.
- **Machine:** Oracle (V2-9's FREE ran on Google; the continuation is on another machine, named here).

## Measures (per seed, mean over 50 lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples, seed 20261210)
1. **Primary, still learning:** H survival at 3M − at 1M (V2-9's FREE): lower end > 0 means he keeps improving.
2. **Brain share** at 1M, 2M, 3M = survival / the oracle's 1.000 (RAND 0.000 in H), descriptive.
3. **No loss at home** at 3M vs FROZEN BEST (V2-9's FROZEN files): home lower > −0.03, A5s and R2 lower > −0.05.
4. Descriptive: lifespan; the 2M step.

## Expected (the assistant)
Survival rises at 3M: 55%. Reaches a share of 0.8: 30%. No home loss: 75%.
