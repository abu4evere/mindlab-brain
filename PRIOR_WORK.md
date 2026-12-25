# Prior work map: who already worked on Bob's pieces (17 Dec 2026)

The creator, 17 Dec 2026: "I am not the first or only person working on this; we should borrow from their work instead
of wasting time." This map lists, for each of Bob's pieces, the work closest to it, what they found, where they got
stuck, and what Bob takes. **Rule from now on:** before a plan goes to the advisers, its draft gets a *Prior work*
section from this map (and a fresh search for that study).
Sources marked **(DOI checked)** were confirmed on Crossref on 17 Dec 2026; **only Hung et al. 2019 has been read (method section)** (summaries
from general knowledge; to read before citing in a paper).

## 1. What Bob already borrows
- **Planner:** Value Iteration Networks (Tamar, Wu, Thomas, Levine & Abbeel, NeurIPS 2016; no DOI). Bob's MoveVIN.
- **Reward from the body:** homeostatic reinforcement learning (Keramati & Gutkin 2014, *eLife*,
  10.7554/eLife.04811, DOI checked): reward = the reduction of the distance to the body's set points. Bob's drive reward.
- **Learning:** actor-critic (A2C; Mnih et al. 2016, in Paper 1's references); temporal differences (Sutton 1988,
  *Machine Learning*, 10.1007/BF00115009, DOI checked).
- **Food and seasons:** Brea, Clayton & Gerstner 2023 (in Paper 1).

## 2. The delay wall (V2-28 to V2-30c): getting a late harm back to the bite
- **Taste aversion** in animals: Garcia & Koelling 1966, *Psychonomic Science*, 10.3758/BF03342209 (DOI checked): rats
  link illness to taste even hours later, and to taste rather than to light or sound. Our V2-30 line copies this.
- **Temporal Value Transport** (Hung, Lillicrap, Abramson et al. 2019, *Nature Communications*,
  10.1038/s41467-019-13073-w, DOI checked): an agent with memory recalls the past event that matters and sends value
  back to it, solving tasks with long gaps between action and result. **Closest machine work to "blame the bite"**;
  read first: how did they keep the transported value from spreading to unrelated actions (our V2-30 problem)?
- **Read 17 Dec (method section, arXiv 1810.06721):** TVT sends value back only when a memory read is strong
  (read strength above a fixed threshold; weak matches send nothing, like SURE); it skips events within one half-life
  1/(1-gamma) of the read (ordinary learning covers short gaps; for Bob about 33 steps, so the 42-step delay and not the
  14-step one); and it **adds the transported value as a fictitious reward at the past step** (r_t += alpha x read
  weight x the value at the read), which then goes through **ordinary learning, critic included**. Bob's blame did the
  opposite (an actor-only push with no baseline), a likely cause of the general "don't bite". **Next candidate if
  V2-30c still spreads: blame as a reward at the bite, TVT's way.**
- **RUDDER** (Arjona-Medina et al., NeurIPS 2019; no DOI): redistributes a delayed reward back to the steps that
  caused it. Same idea, different machinery.
- **Where they got stuck (to check):** both need a learned model of which past step mattered; Bob has HAZ for that.

## 3. Learning without forgetting (part 1)
- **Elastic Weight Consolidation** (Kirkpatrick et al. 2017, *PNAS*, 10.1073/pnas.1611835114, DOI checked): protect
  the weights that mattered for old skills. Council's suggestion for Bob (16 Dec).
- **CLEAR** (Rolnick et al., NeurIPS 2019; no DOI): replay of old experiences with behaviour preservation in
  reinforcement learning. Council's top pick for Bob's forgetting.

- **Forgetting danger** (23 Dec 2026, for `design/portable_brain/bad_memory_draft_v1.md`, which says how much of each was read): Lipton et
  al. 2016-18, *Intrinsic Fear* (arXiv 1611.01211; closest: agents that avoid a disaster forget it and repeat it); Schaul et al. 2016
  (arXiv 1511.05952); Elfwing & Seymour 2017, *MaxPain* (10.1109/DEVLRN.2017.8329799); Mahajan et al. 2025 (10.7554/eLife.101371); Bouton
  2002 (10.1016/S0006-3223(02)01546-9); Wu et al. 2017 (10.1038/nn.4507); Denrell & March 2001, *hot stove effect*.
- **Keeping an old world while living in a new one** (23 Dec 2026, for `design/portable_brain/forgetting_cure_draft_v1.md`, which says how much of each was read): Isele & Cosgun 2018 (arXiv 1802.10269; closest: memories kept
  by surprise or reward still forget, kept evenly they do not); Rolnick et al. 2019 (1811.11682); Kessler et al. 2022 (2211.15944); Yang et al. 2024, WMAR (2401.16650); Alyahya et al. 2026, ARROW (2603.11395; half recent,
  half an even sample of the past, for the part that predicts); Rusu et al. 2016 (1606.04671); McClelland et al. 1995 (10.1037/0033-295X.102.3.419); Wilson & McNaughton 1994 (10.1126/science.8036517); Rasch & Born 2013
  (10.1152/physrev.00032.2012); van de Ven et al. 2020 (10.1038/s41467-020-17866-2).
- **Own know-how per body, and memories that go stale** (23 Dec 2026, for `design/portable_brain/forgetting_cure_draft_v3.md`; DreamerV3: replay section read; the others: search summaries only, to read before the freeze): Kapturowski et al. 2019, *R2D2* (stored inner
  states go stale; burn-in); Hafner et al. 2023, *DreamerV3* (arXiv 2301.04104; starts from stored inner states and writes the fresh ones back, which is our FRESH); Kessler et al. 2022, *OWL* (AAAI; arXiv 2106.02940; shared senses, a head per task); Wolczyk et al. 2021,
  *Continual World* (arXiv 2105.10919).
- **Few awake cells, and a picture that opens old memories** (23 Dec 2026, for `design/portable_brain/fly_photo_draft_v1.md`, which says how much of each was read): Sprechmann et al. 2018, *Memory-based Parameter Adaptation* (arXiv 1802.10542; closest to the photo idea: looks up alike
  memories and learns from them for a moment before each answer; no agent); Shen, Dasgupta & Navlakha (arXiv 2107.07617; the fly: fixed random wiring, few cells awake, only their connections change); Bricken et al. 2023 (arXiv 2303.11934; Adam pushes sleeping cells; cells die when the part before them learns along);
  Liu et al. 2019 (1811.06626), Rafati & Noelle 2019 (1909.01575), Hernandez-Garcia & Sutton 2019 (1912.04002); a fly circuit with replay (bioRxiv 2023.01.18.524467, to read); Sabandal et al. 2021 (10.1038/s41586-020-03154-y), Ryan et al. 2015 (10.1126/science.aaa5542), Caron et al. 2013 (10.1038/nature12063).
  **Closest of all: Sun, Zhou & Li 2020**, *Attentive Experience Replay* (AAAI, 10.1609/aaai.v34i04.6049; read for me): an agent relives the moments that look like where it is now, for pictures with a fixed random key; one task, nothing about forgetting. Named by the council, looked at 23 Dec: Blundell et al. 2016 (1606.04460; fixed random key, alike memories choose the move, no weight changes), Pritzel et al. 2017 (1703.01988; learned key),
  Lin et al. 2018 (1805.07603; fixed random key, the memory only teaches). As far as read, none tests forgetting or coming back. Kessler et al. (OWL, above) read more fully: same view, opposite rule; it picks the right output part by trying which one predicts well. For `design/portable_brain/photo_draft_v4.md`.
  **Also very close: de Masson d'Autume et al. 2019**, *Episodic Memory in Lifelong Language Learning* (arXiv 1906.01076; main text read for me): looks up the stored examples most like the question, learns from them on a copy, answers, throws the copy away; clearly better than random examples. Text only, no agent.
- **One self per place, opened by a look** (23 Dec 2026, for `design/portable_brain/old_selves_draft_v1.md`, which says how much of each was read): da Silva et al. 2006, *RL-CD* (only the summary could be opened); Doya et al. 2002, *Multiple Model-Based Reinforcement Learning* (search summary); Zhang et al. 2022, *DaCoRL* (arXiv 2209.00347; partly read: known kind of task or a new one, by the average of what it sees; shared senses, one output part each); OWL (above); Bayesian Policy Reuse (1505.00284, 2204.07729), Lifetime policy reuse (2106.01741), Hierarchical Orchestra of Policies (2411.03008), Ctrl-Z (1910.03732), Evolutionary Neuroplastic Agent (2611.21598) (search summaries); in brains Sanders et al. 2020 (eLife 51140) and Heald et al. 2021 (PMC8809113) (search summaries). Not new in kind.
  **Closest of all, found by the council 23 Dec: Erden, Gasmi & Faltings 2025** (arXiv 2505.09003; whole text read for me): one whole network per place, recognised once at the start of each episode, a new one when none is familiar; nothing shared; no wrong-self, big-brain or changed-home control. **Alegre, Bazzan & da Silva 2021, MBCD** (AAMAS; text read): own predictor and policy per situation, a change noticed in mid-life by prediction error, old ones taken back. Both name transfer between places as future work.
- **Coming home better, and who speaks about what** (24 Dec 2026, for `design/portable_brain/come_home_draft_v1.md`, which says how much of each was read): Yang et al. 2024, WMAR (2401.16650; slightly better on return where the rules are the same); Sun et al. 2025, DRAGO (2503.04256; shared world model, own rewards); van Seijen et al. 2017, *Hybrid Reward Architecture* (1706.04208; adds the scores of choosers that each see a part); Sun et al. 2022 (2201.00248; new senses later); arXiv 2611.38748 (disagreement does not notice what is new); Bouton, Todd & Leon 2014 (10.1037/xan0000002) and Miller et al. 2015 (10.3758/s13420-015-0186-x): is the second thing learned tied to its place? Disputed. To check: Russell & Zimdars 2003, Sprague & Ballard 2003.
- **Knowing the same thing in another place** (24 Dec 2026, for `design/portable_brain/same_thing_looks_v1.md`; abstracts and search summaries only): Jones et al. 2010 (*Developmental Science*; babies of 6 and 9 months know a picture again only in the same room, several backgrounds help), Hayne et al. 1991 (*Memory & Cognition*), Piterkin et al. 2008 (*Learning & Memory*; rats); Song et al. 2020, *Observational Overfitting* (1912.02975); Lee et al. 2020, *Network Randomization* (1910.05396); Kirk et al., overview (2111.09794); **closest to "unused wires fade": OpenAI et al. 2019, Dota 2 (1912.06680), and Raiman & Zhang 2019 (1912.06719)**: new senses start with weights of zero, by hand; Advani, Saxe & Sompolinsky 2020 (1710.03667; untrained weights stay as born); Vardalaki, Chung & Harnett 2022 (10.1038/s41586-022-05483-6; silent connections in grown mice); Slot Attention (2006.15055), SOLD (2410.08822), Tang & Ha 2021 (2109.02869).
- **When what he knows is wrong, and a rule that belongs to a place** (24 Dec 2026, for `design/portable_brain/wrong_rule_looks_v1.md` and `study_fly_cells_frozen.md`; abstracts and search summaries only): Yang 2026, *Changepoint-Aware World Models* (arXiv 2609.18950; notices the change by its own surprise, empties the old memory); Yang, Thompson & Konidaris 2026 (2609.18167; forgetting helps after a change that stays, hurts when the old world returns);
  Rahimi-Kalahroudi et al. 2023 (2303.08690; throws away old moments near the new ones); Nikishin et al. 2022 (2205.07802; first lessons sit deepest). **Closest to the cells: Liu, Du, Lee & Lin 2024** (ICLR, 2401.13034; fixed sparse random mixtures under an online world model, forgets less). **Closest to the lives:** Walther et al. 2021 (*Scientific Reports*, PMC7851139) and Kappel & Cheng 2025 (10.3389/fncom.2024.1462110): an agent learns a rule in one place, unlearns it in another, shows it again on return.
  Brains: Komorowski et al. 2009 (10.1523/JNEUROSCI.1378-09.2009; rats, *this thing in this place*), O'Reilly & Rudy 2001, Ballard et al. 2019, Rigotti et al. 2013 (10.1038/nature12160), Barak, Rigotti & Fusi 2013 (random mixing cells; what they cost). Masse, Grant & Freedman 2018 (1802.01569; groups of cells per task). Named by the council, not looked at: Pan et al. 2021, *Fuzzy Tiling Activations*.
- **Noticing by one's own surprise, with the fly's cells** (24 Dec 2026, for `design/portable_brain/fly_surprise_draft_v1.md`, which says how much of each was read; abstracts only): Yang 2026 (2609.18950; closest), Yang, Thompson & Konidaris 2026 (2609.18167), Domberg & Schildbach 2026 (2603.04029), Anand, Duraiswami & Manocha 2026 (2610.03713; to drop what is no longer true is not forgetting),
  Sarfraz, Arani & Zonooz 2022 (2301.05058; few cells speak, with reliving; pictures), Gershman et al. 2017 (10.7554/eLife.23763; a big surprise makes a new memory); the fly: Felsenberg et al. 2017 (10.1038/nature21716), Hattori et al. 2017 (10.1016/j.cell.2017.04.028).
  Read more fully on 24 Dec (web version, for draft 2): **Yang 2026** (2609.18950) notices by a running sum of its own prediction loss, then keeps only its newest 10,000 moments of about 150,000; nothing chosen by content, nothing comes back, no return to the old world, one walker, three seeds. **Rahimi-Kalahroudi et al. 2023** (2303.08690; main part read) throws out the oldest moment among those that look like the new one, always, for good; it compares only the views, not the move and not what came of it; no return to the old world.
- **Reliving new and old at different moments** (24 Dec 2026, the creator's question about sleep; abstracts and search summaries): Chang et al. 2025 (10.1038/s41586-024-08340-w; sleeping mice relive new and old memories at different moments), Wilson & McNaughton 1994 (10.1126/science.8036517), Klinzing, Niethard & Born 2019 (10.1038/s41593-019-0467-3; review), awake: Foster & Wilson 2006 (10.1038/nature04587), Jadhav et al. 2012 (10.1126/science.1217230); half a brain at a time: Rattenborg et al. 2016 (10.1038/ncomms12468).
  In nets: **closest: Singh, Norman & Schapiro 2022** (PMC9636926; two sleep stages in turn, one for the new, one for the old, help a model of the brain to keep both; no agent), Tadros et al. 2022 (10.1038/s41467-022-34938-7; a sleep phase brings old tasks back, sorting only), Gonzalez et al. 2020 (PMC7440920), *Continual World Modeling via Sleep* (NeurIPS 2026; awake it learns the new, asleep the new and the old), Daniels et al. 2022 (2208.05056; wake and sleep in reward learners).
- **Practice makes a wire hard to change** (24 Dec 2026, the creator's idea, for look 20 in `design/portable_brain/wrong_rule_looks_v1.md`; summaries read, not the papers): the idea is known. **Closest in nets: CLASSP** (Ludwig 2024, arXiv 2405.09637): weights that have received many updates get
  lower learning rates (AdaGrad made general), plus a threshold; pictures and texts, no agent. **Closest in agents: Kaplanis, Shanahan & Clopath 2018** (arXiv 1802.07239): agents with the many-speed synapses of Benna & Fusi 2016; less forgetting at several time scales, nobody says when a task changes. Also Fusi, Drew & Abbott 2005 (10.1016/j.neuron.2005.02.001; the brain model),
  Zenke, Poole & Ganguli 2017, *Synaptic Intelligence* (arXiv 1703.04200; each weight keeps count of how much it helped, not how much it moved), Laborieux et al. 2021 (10.1038/s41467-021-22768-y), a chip whose synapses store their own use (arXiv 2206.14581), EWC (above). In our own V2-3 (Nov 2026) protected weights did no better than learning ten times slower, so look 20 has that control (EVEN).
- **Is the old knowledge wrong, or does it not apply here?** (24 Dec 2026, the creator's question and rule, for look 21 in `design/portable_brain/wrong_rule_looks_v1.md`; abstracts and search summaries read, not the papers): **the question is known in people and animals. Closest: Gershman, Monfils, Norman & Niv 2017**
  (10.7554/eLife.23763; after a surprise the brain asks: the same old cause, then change the old memory, or a new cause, then make a new memory), Gershman et al. 2014 (PMC4222636; the same for pictures in people).
  *A wire that gets softer when it is pushed one way again and again:* Jacobs 1988 (delta-bar-delta), Sutton 1992 (IDBD); for learning that never ends: Degris et al. 2024 (arXiv 2401.17401). There one-sided pushes make a wire faster and mixed pushes slower, which is close to the creator's rule. We did not find it tested on coming back to an old place; not searched deeply.
  *A new cell when the surprise is big and the moment is new:* Platt 1991 (10.1162/neco.1991.3.2.213, the resource-allocating network; almost the same rule as our GROWS). For learners that grow: CN-DPM (expert added when the data are new; from a review in arXiv 2210.03869), **SANE** (arXiv 2301.00141; agents, modules that wake by themselves, no task names), Hihn & Braun (arXiv 2211.07725). So neither rule is new; what we look at is the two side by side in one small life, moved against turned.
- **Revise the old rule, or learn a separate one?** (25 Dec 2026, the creator's answer "keep the old rule, but reduce confidence in using it here ... whether to revise the rule or learn a separate one", for look 22; abstracts and our own older notes only): **known, in people and in machines.**
  Collins & Koechlin 2012 (10.1371/journal.pbio.1001293): people keep three or four strategies, follow how reliable each one is, and try a new one when none is; Gershman et al. 2017 (above): change the old memory or make a new one. In machines Alegre et al. 2021 (MBCD) and Erden et al. 2025 (above): one model and policy per situation, changed by prediction error or by the look.
  Yang, Thompson & Konidaris 2026 (arXiv 2609.18167): forgetting helps when the change stays and hurts when the old world returns: the same trade as our two lives "turned" and "turned back". What is left for us is small: the two ways side by side in one Bob who lives, with only his own hunger to judge by.
- **He knows a place again at first glance** (25 Dec 2026, night, for look 23 in `portable/studies/glance/`; abstracts only): **known, in animals and in machines.** Rats: Jezek et al. 2011 (through PubMed, [10.1038/nature10439](https://doi.org/10.1038/nature10439)): when the light cues of one known box are switched to those of another in an instant, the place cells do not slide over, they jump between the two old maps for a moment and then settle on the new one, each jump within one brain wave.
  People: Heald et al. 2021 and 2023 ([10.1038/s41586-021-04129-3](https://doi.org/10.1038/s41586-021-04129-3), [10.1016/j.tics.2022.10.004](https://doi.org/10.1016/j.tics.2022.10.004)): which memory is used and changed is decided by where one thinks one is. In machines: DaCoRL and the others above ("One self per place, opened by a look"). Ours is a repair of our own look 22, not a new idea.
- **Senses that settle** (25 Dec 2026, morning, for look 24 in `portable/studies/settle/`; abstracts only): **known, in animals and in machines.** Animals: Hensch 2005 (through PubMed, [10.1038/nrn1787](https://doi.org/10.1038/nrn1787)): the seeing part of the brain is shaped by experience in a "critical period" early in life, and then becomes firm. The other side: Rule, O'Leary & Harvey 2019 (through PubMed, [10.1016/j.conb.2019.08.005](https://doi.org/10.1016/j.conb.2019.08.005)): in grown animals the cells' picture of a well-known task still changes over days and weeks, and yet they do it well; how the rest of the brain keeps up is an open question. That is our leak: Bob's rules do not keep up.
  In machines: OWL (Kessler et al., arXiv 2106.02940, above) is the closest to what this Bob has become: shared senses, a separate head for every task, and the head is chosen by what comes back from the world. Our own try of 23 Dec ("the council's favourite, a senses part that settles"): slower did not help, wholly still kept 46% of the apples; that was a move to another *body*. What is left for us is small: he settles by himself, at the moment he finds out that there is a second rule.
- **A rule he is not using rests** (25 Dec 2026, morning, for look 25 in `portable/studies/rest/`; one abstract and search summaries only): **known.** People's movements: Haruno, Wolpert & Kawato 2001, *MOSAIC* (through PubMed, [10.1162/089976601750541778](https://doi.org/10.1162/089976601750541778)): several pairs of a predictor and a controller; the pair that fits the situation is chosen, before and during the movement. In machines, a part that is not in use is simply frozen: *Hierarchical Orchestra of Policies* (arXiv 2411.03008, also noted elsewhere on this page): policies are frozen at checkpoints and woken again when what he sees is alike enough, close to our "glance"; *CompoNet* (arXiv 2506.14811): each task's part is frozen when the task ends (there somebody says when). Ours differs in small things only: he keeps ONE store of old moments for all rules, so an old rule can go on learning from it while he is away, and the question is whether that helps or hurts.
- **What is in his head when he comes through the door** (25 Dec 2026, morning, for look 25 in `portable/studies/head/`; abstracts and search summaries only): **known, in people and in machines.** People: Radvansky & Copeland 2006 (through PubMed, [10.3758/bf03193261](https://doi.org/10.3758/bf03193261)): after walking into another room one knows less about the things of the room before. Smith & Vela 2001 (through PubMed, [10.3758/bf03196157](https://doi.org/10.3758/bf03196157)), over many studies: one remembers better in the place where one learned, and calling that place up in the mind helps. Manning et al. 2011 (through PubMed, [10.1073/pnas.1015174108](https://doi.org/10.1073/pnas.1015174108)): when people remember a word, the state their brain had around that word comes back. Franklin et al. 2020 (through PubMed, [10.1037/rev0000177](https://doi.org/10.1037/rev0000177)): a model that cuts life into events and finds the borders by itself.
  In machines **our "old head" is a known trick**: Ritter et al. 2018 (arXiv 1805.09692, also below at the photo): a sign of an old maze puts the old inner state of the net back in. For nets that relive old moments, beginning from a stored inner state is better than beginning from zero (Kapturowski et al. 2019, R2D2, search summary). It is also the creator's photo idea of 23 Dec in its smallest form: he sees a place he knows, and the head he had there comes back. What is left for us is small: a measured split of "he forgot" into "it is gone" and "his head was elsewhere", in our own Bob.
- **Can he tell a place, or a food, by its smell alone? Eyes or nose?** (25 Dec 2026, the creator's experiment, for the smell look in `portable/studies/room_smell/`; abstracts and search summaries only): **known in animals.** Rats: Zhang & Manahan-Vaughan 2015 (through PubMed, [10.1093/cercor/bht239](https://doi.org/10.1093/cercor/bht239)): with sight and sound suppressed, smells alone give stable place cells, and these change when the smells are shuffled. Komorowski et al. 2009 (above): what is good depends on the room.
  Flies: Zhang, Ren & Guo 2013 ([10.1523/JNEUROSCI.4631-12.2013](https://doi.org/10.1523/JNEUROSCI.4631-12.2013)): a look and a smell learned together can each call up the memory. **Do not cite Okray et al. 2023** (Nature, 10.1038/s41586-023-06013-8, colours and smells in the fly): it was **retracted in April 2026**, PubMed says; we never used it.
  In nets: when two senses are learned together, the one that pays off faster holds the other back ("modality competition", a word of Huang et al.; seen in Kontras et al., arXiv 2411.07335, summary only; that is for nets that sort things, a paper on agents we did not look for well enough to name). That is our "who wins" question. Our own eyes and nose in Snake (23 Dec): with eyes, the nose added nothing. What is left for us is small: our own Bob, with the clue exchanged and nothing else.
- **Can he keep a sound in mind after it has stopped?** (25 Dec 2026, night, after the hearing look in `portable/studies/room_smell/`; two abstracts only): **an old question in animals, called trace conditioning** (a gap between the clue and what follows), against delay conditioning (no gap). People: Clark & Squire 1998 (through PubMed, [10.1126/science.280.5360.77](https://doi.org/10.1126/science.280.5360.77)): with a damaged hippocampus they learn without a gap as fast as others, but not with a gap of a second. Flies: Shuai et al. 2011 (through PubMed, [10.1073/pnas.1107489109](https://doi.org/10.1073/pnas.1107489109)): they learn to avoid a smell that is followed by a shock many seconds later; the authors think of a store in the mushroom body that holds the smell for a while.
  Machines (added 25 Dec 2026, morning; abstracts only, all at arXiv): **known to be hard for minds like Bob's.** Samsami et al. 2024, *Mastering Memory Tasks with World Models* (R2I, arXiv 2403.04253): minds that learn a model of their world struggle to use what they saw long ago; a different kind of memory cell helps much. Ni et al. 2023 (arXiv 2307.03864) keep two things apart: *remembering* a clue, and *finding out which moment long ago* made the difference. Wang, He & Jin 2026 (arXiv 2610.13197): a memory part wired by dice and **never trained** keeps a clue over hundreds of steps, and only the reading of it is learned. That is close to the fly's cells Bob already has (also wired by dice, never trained), so it is the first thing to try if hearing gets its turn.
  So a fly can do what our Bob cannot. For machines nothing was looked up yet; do that before any draft.
- **Thousand Brains Project / Monty** (Hawkins and colleagues; Numenta's research arm, a non-profit since early 2025;
  open source). Learning by moving sensors, each learning unit with its own map (reference frame) of an object, units
  voting; new objects learned without overwriting old ones. **What Bob takes** (roadmap, 17 Dec 2026): separate small
  stores for what is learned (like HAZ), read by the brain; tracking position from his own moves when he gets
  first-person eyes. **To read first:** their papers on Monty and the Thousand Brains Theory (Hawkins et al., 2019,
  *Frontiers in Neural Circuits*, "A framework for intelligence and cortical function based on grid cells in the
  neocortex"; DOI to check). Contact: their reply of 17 Dec 2026 points to the community forum.

## 4. Learning from others (part 2) and V2-31
- **Rats learn food choices from others' breath** (Galef & Wigmore 1983, *Animal Behaviour*,
  10.1016/s0003-3472(83)80232-2, DOI checked). **Important for V2-31:** Galef's later work (*What observer rats don't
  learn about foods from demonstrator rats*, Galef, Whiskin & Horn 1999, 10.3758/bf03199730, DOI checked) points to
  rats learning *preferences* from others far more easily than *aversions* from a sick companion. To read before V2-31
  is frozen: it may predict that watching another's sickness teaches little.
- **Monkeys learn snake fear by watching** (Mineka, Davidson, Cook et al. 1984, *Journal of Abnormal Psychology*,
  10.1037/0021-843X.93.4.355, DOI checked).
- **People learn fear from others** (Olsson & Phelps 2007, *Nature Neuroscience*, 10.1038/nn1968, DOI checked): the
  same brain circuits as learning from one's own pain.

## 5. Signals and language (part 3)
- **Emergent communication between learning agents:** Foerster et al. 2016 (NeurIPS; no DOI); Lazaridou, Peysakhovich &
  Baroni 2017 (ICLR; no DOI). Known lesson: agents invent signals that work but often are not human-like or stable; the
  "why would I help you?" problem appears when rewards are not shared. Our automatic pain cry avoids it at first.
- Signalling games in philosophy and biology: Lewis 1969 (*Convention*); Skyrms 2010 (*Signals*, Oxford). To check.

## 6. Goals of his own, curiosity (part 4)
- **Intrinsic motivation** (Oudeyer & Kaplan 2007, *Frontiers in Neurorobotics*, 10.3389/neuro.12.006.2007, DOI
  checked): learning progress as curiosity; the council suggested it twice for Bob.

- **Curiosity in a world that changes** (22 Dec 2026, for `design/portable_brain/curiosity_wake_draft_v1.md`, which says how much
  of each was read): Sutton 1990, *Integrated Modeling and Control Based on Reinforcement Learning* (NIPS 3: Dyna-Q+, long-untried
  actions pull again); Lopes et al. 2012 (NIPS 25); Colas et al. 2019, *CURIOUS* (arXiv 1810.06284); Steinparz et al. 2022
  (arXiv 2207.05742); Chartouny et al. 2025 (10.1111/ejn.16635); Collins & Koechlin 2012 (PMC3313946); Gerogiannis et al.
  2026, *DARLING* (arXiv 2604.16684).

## 7. Emotions (the new research line)
- **Survey:** Moerland, Broekens & Jonker, *Emotion in reinforcement learning agents and robots: a survey*, *Machine
  Learning* (online 2017), 10.1007/s10994-017-5666-0 (DOI checked). Read first: what has been tried and failed.
- **Robots whose emotions come from body needs:** Lola Cañamero (1997, *Modeling motivations and emotions as a basis
  for intelligent behavior*, Agents '97, 10.1145/267658.267688, DOI checked): the closest older work to Bob's way.
- **Body-first theories:** Friston 2010, *The free-energy principle*, *Nature Reviews Neuroscience*, 10.1038/nrn2787;
  Seth 2013, *Interoceptive inference, emotion, and the embodied self*, *Trends in Cognitive Sciences*,
  10.1016/j.tics.2013.09.007; Barrett & Simmons 2015 (in Paper 1). All DOIs checked.

## 8. First-person eyes and building maps
- **Cognitive maps:** Tolman 1948, *Psychological Review*, 10.1037/h0061626 (DOI checked).
- Agents that learn to navigate from first-person views: Mirowski et al. 2017 (ICLR; no DOI). To check.
- *Flatland* (Abbott 1884) for how a 2D being sees.
- **Two senses together, eyes + nose** (23 Dec 2026, for `design/portable_brain/eyes_nose_draft_v1.md`, which says how much of each was read). Animals (PubMed): Newman & Hartline 1981 (10.1126/science.7256281; snake cells that join eyes and
  heat sense); Meredith & Stein 1983 (10.1126/science.6867718) and 1986 (10.1152/jn.1986.56.3.640; joining helps most when each sense alone is weak); Schwenk 1994 (10.1126/science.263.5153.1573; why snakes have forked tongues);
  Ernst & Banks 2002 (10.1038/415429a); Collett et al. 2025 (10.1016/j.cub.2024.12.034; ants, smell and sight); Srinivasan, Laughlin & Dubs 1982 (10.1098/rspb.1982.0085) and Carandini & Heeger 2011 (10.1038/nrn3136): nerves
  turn quiet signals up; Turkewitz & Kenny 1982 (10.1002/dev.420150408; senses that start one after another compete less); Vogelsang et al. 2026 (10.1111/desc.70099; starting with blurred sight). Machines: Wang, Tran & Feiszli 2020 (arXiv 1905.12681; more senses often lose to one) and Wu et al. 2022 (arXiv 2202.05306; greedy learning from the easier sense); Singh et al. 2023 (10.1038/s42256-022-00599-w; plumes);
  Andrychowicz et al. 2020 (arXiv 2006.05990; always normalize what the agent senses); Kim et al. 2024 (arXiv 2410.09972; learning to redraw everything misses what is small but matters).
- **One body, two places, coming home** (23 Dec 2026, for `design/portable_brain/photo_tiny_cradle_draft_v2.md`, which says how much of each was read). Walther et al. 2021, Scientific Reports (10.1038/s41598-021-81157-z, found through PubMed): a simulated robot learns under red light, unlearns under white light,
  comes back and has its old habit again, nobody tells it; needs a memory of more than about 4,000 moments. **The closest world to ours.** Hamadanian et al. (arXiv 2302.02182): old moments that look *different* from now hold the old behaviour in place. Murre 2021 (10.1098/rsos.200724): a repeat of the divers study
  (Godden & Baddeley 1975) did not find that people remember better in the place where they learned.
  Ritter et al. 2018, *Been There, Done That* (arXiv 1805.09692) [most of it read for us]: a sign of an old maze puts the old inner state back in; no weights change. Named by two of the council.

## 9. Worlds like ACL
- Polyworld (Yaeger 1994, Artificial Life III): evolving creatures with simple brains, food and others, decades ago.
- Newer many-agent worlds: Neural MMO (Suarez et al. 2019), Melting Pot (Leibo et al. 2021). To check.

## 10. Has anybody done the whole thing? (23 Dec 2026, after the creator was advised to check the literature)
**The full check is in `LITERATURE_CHECK.md`** (37 papers: 6 read whole or mostly, 24 in the parts that matter, 7 only as abstracts). In short: every piece is known, also most of our cure; the whole mix was not found, which is not proof.
New there and close to us: ShiftBench 2026 (arXiv 2612.33029; games one after another in one memory network), Nijjer 2026 (2607.19749; keeps every memory and still forgets), Dulberg et al. 2023 (10.1073/pnas.2221180120; a scorer per need), Creatures 1996 (small brain, needs, learns while it lives), Pierce & Kuipers 1997 (senses and motors without names), Singh et al. 2010 (hunger and play).
**Wording rule from the check:** Bob has an own in-and-out part per body, so his wiring knows which body he is in. Do not write that nothing tells him; write that his brain gets no word or number for it.
What follows is the first quick search, kept as it was:

**No paper found yet that puts it all together** (one small brain, body needs, learning progress, moved between different bodies, tested for forgetting). This was a handful of searches, not a review: "not found" is not "new".
Every piece exists already. Closest, and how much was read:
- **Body needs as the only drive, with deep learning:** Yoshida, Daikoku, Nagai & Kuniyoshi 2024, *Emergence of integrated behaviors through direct optimization for homeostasis* (*Neural Networks* 177:106379) [title only, **read first**]; Yoshida, Sprekeler & Gutkin 2025, review (arXiv 2507.04998) [search summary];
  Horibe & Yoshida 2024, *Emergence of Implicit World Models from Mortal Agents* (arXiv 2411.12304) [read for me in full: a one-page idea paper, no experiments].
- **Learning progress, a changing body and forgetting together:** Colas et al. 2019, *CURIOUS* (arXiv 1810.06284; already in section 6): tests forgetting and a failing sensor. **Closest to Bob's mix, read properly.** [search summary]
- **Curiosity in a world model:** Keller, Kutscher, Pitkow & Nayebi, Nov 2026, *Building World Models from Intrinsic Motivation* (arXiv 2611.13113): 24 kinds of inner drive in DreamerV3, a progress measure among them; about 12M numbers and more, no body needs, no change of body. [partly read for me]
- **Homeostasis and continual learning:** Jin 2026, *Homeostatic Continual Learning* (arXiv 2609.13771): an idea and a toy example, no neural network. [partly read for me]
- **What a lifelong learner must be able to do:** Meinert et al. 2026, *Continual Reinforcement Learning Is an Integration Problem* (arXiv 2610.41809): ten demands, and the claim that no published agent is shown to meet all ten. Useful as a checklist for Bob. [introduction read for me]
- **A new sensor makes a robot forget:** arXiv 2606.30988 (2026). **One policy, inner motivation, protected weights:** arXiv 2411.16532. [search summaries]
- **Still to search:** one policy for many bodies (morphology-agnostic / cross-embodiment control); small brains (minimal cognition, artificial life).

## First reading order (Claude's suggestion)
1. Hung et al. 2019 (the delay wall's closest work, now). 2. Galef et al. 1999 (before V2-31). 3. Moerland et al.
(emotions). 4. Kirkpatrick et al. 2017 and CLEAR (forgetting).
