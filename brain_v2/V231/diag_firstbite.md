# The first-bite barrier: a read-only check (19 Dec 2026)

Not a study (no new runs, no verdict): existing test files only. Numbers from the scripts' printed output in this
session (the per-brain values are saved in `diag_firstbite_pi.json`). Question: why does cautious Bob (WARY) so rarely
take a safe food he has not yet eaten (V2-30e, V2-30f, V2-31)?

**Food taken when it is right next to Bob** (taken / offered, pooled over 800 test lives, delay 14):

| brain, world | ordinary food | safe, untried | safe, all | poison |
|---|---|---|---|---|
| HAZ (no caution), MIX (V2-30e) | 0.356 | - | 0.350 | 0.181 |
| WARY, one-poison (V2-31 NOWATCH) | 0.420 | 0.164 | 0.290 | 0.028 |
| WARY + watching (V2-31 WATCH) | 0.402 | 0.201 | 0.284 | 0.021 |
| WARY, MIX (V2-30f retest) | 0.406 | 0.032 | 0.156 | 0.018 |

**Per brain, the first-bite rate falls as the learned caution pi rises:** one-poison pi 0.233 / 0.238 (delay 14 / 42),
untried safe taken 0.170 / 0.165; MIX pi 0.394 / 0.407, taken 0.034 / 0.035. Within each condition across the 16
brains, the correlation of pi with the untried-safe take rate is -0.73, -0.51 (one-poison) and -0.71, -0.33 (MIX).

**Reading (the assistant's, not tested):** the barrier is the caution term itself, scaled by pi, and pi tracks how
dangerous new foods are in Bob's world: in the one-poison world 1 of 2 new foods is harmful, in MIX 2 of 3 (poison and
bad food against one safe food). A Bob who rarely tries new food in MIX is doing roughly the right thing for that world.
So "fixing" the first bite by making Bob braver would be tuning against his own learning. Ways to get the safe food
without the risk are the ones animals use: others' experience (V2-31's watched trust was too weak: a seen taste at half
weight moves pi/(1+n) only a little), small sampling bites, or more risk when hungry (the energy-band measures of
earlier studies). Noted for the next designs, nothing changed.
