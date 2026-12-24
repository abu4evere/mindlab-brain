# The cure for forgetting: one change to the locked plan (point 8, where it runs)

**24 Dec 2026, on the creator's yes ("run the big test on Azure"). Written and committed before any test Bob (3000-3959) is born.**
The locked plan (`study_forgetting_cure_frozen.md`, 23 Dec 2026) stays as it is. Only its point 8 is replaced by the text below.

**Point 8 said:** on this PC with 6 workers; a rented machine may help if all arms of a Bob run on one machine **and it first gives the same moves as this PC**.

**Why it is changed.** The rented machine (Azure, an ARM processor) was tried on 24 Dec with three practice Bobs, all eight arms (`portable/studies/forgetting_cure/build_report.md`). 23 of 24 lives were the same move for move; one took another move at step 16,731. The two processors round the last digits differently (by less than 0.000000001 in the run looked at closely), and in a long life one such digit can tip one choice. That is another equally good life of the same Bob, not a mistake. The PC had a memory error on 23 Dec, so it is not the safer place either.

**Point 8 now:**
1. **The whole test runs on the one rented machine:** all 960 Bobs, all eight arms, 4 workers. No life of the test is lived on the PC, so every comparison is between lives of one machine.
2. The code is the committed code; its files are compared by their fingerprints (sha256) before the start, and the engine is built there.
3. The 24 Bobs of point 7b live again on the same machine, and every move and the last weights must be the same there.
4. Point 7a (every saved move played again in the worlds) and 7c stay as they are.
5. The runner still prints only how many runs are done. Nobody looks at a result before all Bobs are done.

**What does not change:** the arms, the 960 Bobs, the six rules and their limits, who becomes Bob, what we may say, the analysis, the guesses. A practice result is not used for this choice: the trial looked only at whether the moves are the same, not at who did better.

**What it costs in honesty:** anyone who repeats the test on another kind of processor will get the same Bobs with here and there another life, and so slightly other numbers. The findings will say so.
