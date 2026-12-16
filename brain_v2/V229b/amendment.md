# V2-29b amendments and build notes

## Build notes (16 Dec 2026, before any brain data; stage 1 was run before the freeze, as the plan says)
- Engine (`fast/adult.cpp`): rule HAZ = 3 (`haz_hurt`, `haz_step`, `haz_gap`; the planner's hurt channel, the felt
  lookup and the test measures read HAZ's hurt when the rule is HAZ); two measures added for every rule (the separation
  at new-food bites and the ordinary food's hurt there; `vst` 18 -> 20). MEM, SHUF and NOW paths unchanged (V2-29's 12
  and V2-28b's 9 checks re-run on this build). `haz_gap` reports the gap HAZ finds for the poison (test files,
  `haz_gap_poison`).
- `v229b.py`: the Python reference world `HazWorld` uses `score_memory.Haz`, the exact rule replayed in stage 1; the
  study runs on the C++ engine through V2-29's runner (adult lands 88,000,000 as V2-29: every arm on the same lands).
- **Reuse of V2-29's arms, made precise:** V2-29's test files lack the separation measure (added in this build), so
  V2-29's MEM and FELT **brains** (`../V229/output/adult`, 64 of them) are re-tested on this build, unchanged. The plan's
  reuse condition is checked twice in `analyse_v229b.py`: (1) the adult phases of MEM and FELT seeds 1-2 at both delays
  are rerun on this build (`output/repro`) and must equal V2-29's brains bit for bit; (2) every field of every re-tested
  life that V2-29's files also have must be identical. If either fails, every primary reads "not testable" and all 16
  seeds of MEM and FELT are rerun (an amendment before reading anything else).
- Ordinary meals per 1,000 (a guard) = (meals - poison bites - safe bites) per 1,000 steps, the mean over lives.
