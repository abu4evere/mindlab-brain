# CX3 round-table, round 1 (5 Dec 2026). Opinions, not sign-off.
Same text to all (`council_question_r1.txt`; the version sent to GPT, Gemini and DeepSeek mentioned the Bob Profile
addition). **Grok: free-tier limit reached** (not upgraded; no money spent). A slip recorded openly: the first two
attempts to start a new ChatGPT chat sent the question together with an unsent draft another session had left in
ChatGPT's composer (a Celtale question); both replies were stopped at once; the third attempt cleared the composer
first and was sent alone ("CX3 Design Review").
- **GPT:** run it, fix statistics first. Lives sharing a brain are clustered: bootstrap at the brain level (paired by
  environment seeds), not over lives. Keep BEST vs RANDOM. Reward/credit sound (the hand is part of the environment);
  count elapsed steps when the hand acts; check the drive reward does not just reward repeated eating/sleeping. The
  22-achievement score has unreachable achievements: also report reachable achievements, survival, resources. ADAPT:
  frozen evaluations (learning off, fresh seeds) at 0, 50k, 150k, 250k. BEST > MBB 45%, BEST > RANDOM 35%, ADAPT
  improves 50%, keeps skills 45%, both 25%.
- **Gemini:** rotation fair. Primary should be the geometric mean over bridge-reachable achievements (pre-registered),
  the 22-achievement score a key secondary. Credit sound. Check thirst is in the drive, levels normalised to 0-1, and
  segments do not straddle a death. Retention can pass trivially if weights barely move: gate it on drift or gain.
  BEST > MBB 60% (reachable) / 35% (22-score); ADAPT improves 45%; keeps skills 40%.
- **DeepSeek:** the primary is confounded (BEST differs from MBb in the entry filter AND the raising world): add an
  ablation. Bootstrap as specified is wrong (clustered): paired/hierarchical. Credit sound; normalise reward parts;
  last-50k too noisy: use the post-warmup curve or 500k. BEST > MBB 45%, ADAPT improves 50%, keeps 50%.

## Claude's checks in the code
- Thirst is in the drive: `bridge.levels` hunger = (9 − min(food, drink)) / 9; tiredness = (9 − energy) / 9: both 0-1.
- V2-9's loop closes a segment at every life's end (no straddling).
- The ablation exists: V2-8's NOBUMP = MoveVIN raised by the same W3r recipe without the filter's bump lessons
  (kept copies 1-8). So MBB -> NOBUMP isolates the raising world, NOBUMP -> BEST isolates the filter.
