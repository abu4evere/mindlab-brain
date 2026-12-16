# V2-29b: the advisers' round 1 (16 Dec 2026; draft v1)

`council_question_r1.txt` (as one line, `council_question_r1_flat.txt`), new conversations in the creator's Chrome: GPT
("Study critique"), Gemini ("V2-29b Proposal Review"), DeepSeek ("Adviser critique of V2-29b", as an attached file),
Grok Fast ("EPI Memory Study Design Critique"; back after its limit). Condensed by the assistant.

## GPT: "Revise before freezing"
A. Self-reinforcing errors: at the first sickness every q = 0.5, so blame follows bite counts; a food blamed early
attracts more blame later. B. No proper negative evidence: suspicion falls after every bite even before its sickness
could come (at D 42, repeated poison bites first make poison look safer); an innocent food blamed once stays
contaminated. C. Blame is not a probability. Prefer a per-colour, per-lag hazard (exposure at each lag; sickness
against sickness-free periods; positive and negative evidence; the lag unknown to Bob). The primary should be
EPI-FELT vs EPI (feeling under good memory), with the interaction (EPI-FELT - EPI) - (MEM-FELT - MEM); knowing is a
manipulation check. A negative result needs a competent-knowledge check. **The discount barrier:** at discount 0.97,
+30 now and -50 after 42 steps is worth about +16 (after 14 steps about -2.6): with perfect knowledge, plain learning
may still find the poison worth eating at D 42; the felt mechanism must change that incentive. Insist: EPI-FELT vs EPI
as the primary, with the interaction.

## Gemini
The rule is a colour-count bag, not episodic (place and time unused). Flaws: at H = 0 hurt is 1/(b+2), not 0 (rare foods
look worse); **at the first bite a new food has q = 0.5, a felt cost of about 17-25 before any sickness: built-in
neophobia**; ordinary food's count swamps; a misblamed food that is then avoided stays suspicious. Better: contrast
sickness against sickness-free windows (excess hazard over the base rate, or noisy-OR/logistic blame with a low prior).
BLIND dropped: a novelty-fear control is missing. Knowing should be a manipulation check, scored **offline on replayed
identical MEM bite logs** to isolate memory quality. State the Holm family exactly; pre-register the interaction.
Log per-sickness blame shares and early lock-in. Insist: replace the rule with a sickness-vs-sickness-free contrast
(excess hazard over base rate) and a low prior.

## DeepSeek: "do not freeze EPI as it is"
**Being blamed can lower suspicion:** a new colour starts at 0.5; one bite blamed with a share x < 0.5 gives
(1 + x) / 3 < 0.5; with many bites in the window every share is small, so blamed colours drift down. **No recency
discards the best cue:** the bite exactly D steps back is the cause; EPI stores the step but does not use it. Better: a
per-colour hazard/exposure model with sickness-free contrast, time since bite and novelty (latent inhibition).
Primary: EPI-FELT vs EPI plus the interaction; knowing as a manipulation check on fixed probes. Guards for total and
ordinary bites and malaise. Insist: a proper per-colour hazard/contrast model using time since bite and base rates,
with a pre-registered simulation showing blame raises the guilty colour and lowers familiar safe food.

## Grok (Fast)
Lock-in: ordinary food dominates the first window by count; "latent inhibition run backwards". Prefer a Bayesian
per-colour rate with sickness-free windows, or novelty weighting (1/sqrt(b)). Reusing V2-29's arms needs the binary hash
and all 16 seeds re-verified (or a rerun). Knowing should stay the primary (the mechanism); caring secondary. Missing: a
pure episodic count ablation and a frequency-matched control. Insist: a per-colour hazard estimator contrasting the
window with a sickness-free baseline.

## Where they agree
1. **The suspicion rule is flawed** (all four): early lock-in by count, blame can lower suspicion (DeepSeek), new foods
   feel bad on the first bite (Gemini), negative evidence comes too early (GPT).
2. **Replace it with a per-colour hazard that contrasts sickness against sickness-free time, uses time since the bite,
   and starts near zero** (all four).
3. **Feeling should be tested against the same memory without feeling (EPI-FELT vs EPI) plus the interaction** (GPT,
   Gemini, DeepSeek); knowing as a manipulation check (GPT, Gemini, DeepSeek; Grok: keep it primary).
4. **Check the memory offline first** (Gemini: replayed bite logs; DeepSeek: a pre-registered simulation).
5. Reuse of V2-29's arms only with a strong reproduction check (all).
6. The discount barrier at D 42 (GPT): even perfect knowledge may not make the poison worth avoiding to a 0.97 learner.
