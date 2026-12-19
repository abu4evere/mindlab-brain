# V2-34 amendments (before any study data)

A1 (19 Dec 2026 10:34 EST, during the build; no childhood of the study has run). **"Light passed" reads the
learned profile of "no colour".** The frozen text says a light-passed cell "has no colour, so its channels are empty,
the same as an unseen cell's". The engine (BEST's, unchanged since W3r) treats "no colour" (code 0: bare floor, eaten
food) as one more entry of the meaning table: Bob learns its consequences by stepping on such cells (not blocked, not
fed, not rested), exactly as he learns every colour's, and a seen cell with no colour shows that learned profile. That
is earned, not given (nothing tells Bob the cell is walkable before he has walked such cells), it is what EYE and BEST
do, and making those channels empty would add a change to CLEAN that CLEAN - EYE would then mix in. So the build keeps
it: a light-passed cell shows the learned profile of "no colour"; an unseen cell shows nothing (and the "unseen"
channel). The frozen sentence was written in error, before reading this part of the engine. The shuffle test includes
"no colour" among the colours it deranges.

A2 (the same time). **How the build realises the plan** (fast/life.cpp, fast/adult.cpp; every switch off = V2-33's build
bit for bit, check 1): the colour memory `m_col` (written only by the eye's map-builder and by touch of the own cell);
`cmem` makes the map, the staleness and the curiosity read it (no wall exception); the kind memory is still written
(from the seen colour, as in V2-33) and read only by the parent and the walking reflexes, so in the clean arms it is
read by nothing (check 2 overwrites it with noise: CLEAN unchanged bit for bit). Without the parent the C++ copy steps
never run (fade 0) while the kept copy's window still opens at 2.4M + BEST's offset. Replay on rest: FR's replay runs
on a step whose tiredness fell (the body's rest at the shelter) instead of on the true shelter cell. The nursery: the
factor multiplies the step's energy cost and tiredness gain in childhood steps before 2.4M. Tests: `A.set_clean`
(memory, reflexes) and `A.set_pshuf` (the shuffle: one derangement per life, drawn from default_rng([land, 34]), over
"no colour" and the land's three colours).

A3 (19 Dec 2026 14:20 EST; no analysis). **Machines.** The creator signed in to Azure at 14:16. Seeds 11-16 (54 jobs,
`jobs_azure.txt`) move to the Azure VM (mindlab-azure, Linux, Arm64, 4 vCPUs), after 9/9 checks there (`go.sh`). The
creator's PC keeps only seed 9, seed 10 and their tests (`jobs_pc2.txt`, 1 at a time, Idle, since the creator is back
at the PC); its runner was stopped with BOTH 10 and NOPARENT 10 still running (they finish as their own processes).
Seeds 1-8 stay on the Uzbekistan PC. Every file records its machine; nothing else changes.

A4 (19 Dec 2026 16:39 EST; no analysis). **Seeds 13-16 move from Azure to the Uzbekistan PC**, which finished its 72
jobs (seeds 1-8) at 16:38 EST; Azure keeps seed 12's four running childhoods and the EYE / OLD / RANDOM tests of seeds 11
and 12 (`jobs_azure2.txt`, 2 at a time); the Uzbekistan PC runs seeds 13-16 (`jobs_uz2.txt`, 36 jobs, 6 at a time, Idle;
its checks were 9/9). Azure's first runner was stopped between jobs (its running jobs finish as their own processes);
no job ran twice. Every file records its machine.
