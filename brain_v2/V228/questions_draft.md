# V2-28 (DRAFT, not frozen): delayed poison and self-testing

**Status: draft by the assistant, 15 December 2026**, from the creator's questions after V2-27 ("any mistake costs us
something which may not effect today but it will effect"; "i eat both and after 1 hour i feel sick ... i will only eat
first kind and wait ... can Bob's intelligence understand that?"). The creator chose this order on 15 Dec: this study
NOW (it fits the clouds, which stop 18 Dec), then the two-real-Bobs study (renumbered V2-29), then the voice, then SHAPE.
Needs the round-table, a frozen plan and the creator's yes before code.

## Question
1. Can Bob learn to avoid a poison whose harm comes **later** (food poisoning), linking the sickness back to the meal?
2. With two new foods, one secretly poisoned, does he ever **test one food alone** to find out which is bad (self-testing,
   a first step toward choosing his own experiments)?

## Build on V2-27 (code in `D:\mindlab\brain_v2\V227\v227.py`)
- Poison harm delayed by D steps after the bite (D from a pilot, e.g. {20, 60, 150}); the colour on the cell where the
  sickness hits is not the poison's.
- **MEAL-MEMORY arm:** the meaning table credits a delayed harm to the colours eaten in the last D' steps (a fading
  "what I ate" trace, eligibility-trace style), not to the current cell.
- **CURIOUS arm (exploratory):** a small reward for reducing uncertainty about a colour's meaning (information value).
- Measures: bites per 1,000 of the poisoned food vs the safe one; "self-testing": after a sickness, the share of the next
  meals that are one kind only (vs both kinds in alternation); safe food kept (not avoiding both).
- Arms (16 seeds, C++ step-5 childhoods, 1M adult steps, V2-15's loop): TODAY-like (V2-27 HURT, harm credited to the
  current cell), MEAL-MEMORY, MEAL-MEMORY + CURIOUS; plus V2-27's immediate poison as the reference.

## Notes for the next session
- V2-27's findings: `D:\mindlab\brain_v2\V227\findings.md` (the hurt sense works when harm is immediate).
- Use the same workflow: draft -> council (GPT, Gemini, DeepSeek, Grok via Claude in Chrome) -> the creator's yes ->
  freeze -> build with checks -> analysis committed before data -> pilot -> runs (Oracle 16 cores, Google 8) ->
  blind recompute by a fresh subagent -> findings -> email the creator.
- Animal parallels to read: the Garcia effect (taste aversion after delayed sickness); rats sampling new foods one at a
  time; Gopnik's blicket-detector experiments (children testing causes).
