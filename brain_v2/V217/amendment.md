# V2-17 amendments (each written before the data it touches were read)

**A1 (12 Dec 2026, committed 09:16 EST by the clock; main runs in progress, no main output analysed or summarised).** The frozen analysis's
secondary "deaths outside winter" read the field `died_outside_winter`, which exists only in V2-17's files; for FROZEN
(V2-15's files) it would have counted as 0 and biased the comparison. Fixed: computed the same way for every arm from
fields all files share (died = not survived; outside winter = the step of death is in no winter [w0, w0 + L)). Found
while writing the blind-recompute prompt (`recompute_prompt.md`). Only this secondary changes; the primaries are
untouched. (A format check of the first-round files was done beforehand: field names and counts only, no outcomes.)
