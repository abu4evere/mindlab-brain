# V2-26 amendment (before any data)

A1 (15 December 2026, before the pilot). Choices the frozen plan left open, and two corrections, fixed now; the
question, arms, primary and its rule are unchanged.

- **Childhoods:** in every arm the childhood has no other Bob, so channel 6 is all zero and its weights (starting at 0)
  get zero gradient: the 6-channel childhood is exactly the 5-channel one (check 1). So each seed's childhood is grown
  once and shared by the five arms: **C++ step 5's S5 brains** (`fast/S5/output/C/C_CS_{seed}.npz`, BEST's recipe in the
  C++ engine, shown the same as the Python, S5 findings); pilot seeds 101-104 grown the same way.
- **The knower** targets the patch that has just moved (it knows it moved), the shortest way on the true walls, then
  cycles the patch's four cells. **Both demonstrators appear within 3 cells of Bob** when a patch moves (so the window
  measures using the other Bob, not searching for him), stay W steps, then leave with their trail. If another patch moves
  while one is present, the new one replaces it.
- **The naive demonstrator (COPY-NAIVE's)** is scripted, not a frozen ALONE brain: it walks to where the moved patch
  used to be, then wanders at random (it knows only the old food). It has coherent movement and no knowledge, the
  council's requirement, without running a second brain.
- **Presence by arm:** in the adult phase and the tests, the knower is present for ALONE (unseen), SEE and COPY; the
  naive one for COPY-NAIVE; none for EXPOSED in training (it is in tests, unseen). COPY-CH6-OFF = COPY's brain tested
  with channel 6 at 0.
- **Teaching:** COPY and COPY-NAIVE, every 4th step while the demonstrator is in the 3 x 3 view: one supervised step
  (weight 0.5) toward the first move of Bob's own shortest known path (his map memory's walls) to the demonstrator's cell.
- **EXPOSED's yoke:** for each relocation in COPY's adult lives (same seed, same lands), the steps from the relocation
  to COPY's first sight of the moved patch; EXPOSED gets the moved cells written into his map at the same offset after
  the same relocation of the same land (when he is alive then).
- **Adult phase:** V2-15's loop (A2C, segments of 64, gamma 0.97, D3 reward, the reflexes, bump lessons on), lands
  84,000,000 + 1,000 seed + life, 1M steps, generator default_rng([20261226, seed, 7]).
- **Tests:** learning, teaching and bump lessons off; the map memory still writes what the eyes see; actions sampled with
  default_rng(land) as W3's tests; Bob's fresh lands 910001-050. Per relocation: first discovery, meals at the moved
  patch during the window (following) and after it (the primary), until that patch's next relocation or the end of life.
- **Correction (earlier abilities):** the plan named V2-17's winter test, but these Bobs (BEST without seasons) never
  learned winters, so it measures nothing here. The earlier-ability check is survival on W3's test lands
  (900001-050) with no other Bob, COPY − ALONE (no loss beyond −0.03), and the zero check. V2-7's detour test (R2) is
  left out (named): it needs V2-7's battery on a 6-channel brain.
- **The pilot:** on the pilot seeds' childhood brains (ALONE, no others), the time from each relocation to the first
  sight of the moved patch on the test lands; M = the median over all relocations of the 4 seeds (relocations never
  found count as not found and are ignored for the median, their share reported); W = max(60, floor(0.5 M)).
- Checks before data: `checks_v226_<host>.log`, 4/4 on the PC.
- (Added before data.) "Found" is the world's own record (`world3`): a relocation counts as found when a moved cell is
  first seen within 300 steps (FIND_WINDOW); later sightings are not recorded. So the pilot's M is the median over
  relocations found within 300 steps, and the share not found within 300 steps is reported beside it.
