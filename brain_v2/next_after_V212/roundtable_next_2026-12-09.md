# Round-table: what next after V2-12 (9 Dec 2026)

The creator: "ask what should come next from council". The same question (`council_question.txt`) to GPT (GPT-6.2),
Gemini (Hydrogen, high) and DeepSeek, each in a new chat. Opinions, not sign-off.

| member | ranking | top pick's key design point | biggest risk of B (Body v2) | an LP that can't be farmed |
|---|---|---|---|---|
| GPT | **A**, C, B (spend ~30% A, 50% C, 20% replication; postpone B) | reward demonstrated learning, not attempts; keep the rest of V2-12 unchanged; survival, noise and knowledge measured separately | body compensation mistaken for brain improvement; weakness may invite "do less to save energy"; compare trained and untrained brains in both bodies | a **record**: pay only when error beats the best error so far by a margin, then lower the record; never re-arm within a life |
| Gemini | **A** (days 1-2), C (with a minimal fat store borrowed from B), D (modular plasticity, deferred), B last | an irreversible learning budget per tile/colour; never reward running-average lag | flattens the survival gradient: mediocre policies survive almost as well, and the pressure to plan for the future disappears | the same **best-error watermark** on a short smoothed error; or Bayesian surprise weighted by count^-α (α > 1) so each colour's total reward is capped |
| DeepSeek | **A**, D (curiosity gated so it can't override hunger below a safe reserve; fold into A), C, B | curiosity as a potential on *reducible* competence (error minus a noise floor), measured on held-out events | masks bad policies and drive arbitration; hidden reserves the planner can't see | potential-based: r = γΦ(s′) − Φ(s), Φ = reducible error; loops pay zero |

## Shared points
- **Unanimous: A first** (fix the learning-progress signal and rerun V2-12): cheap, built, and it answers whether the
  idea or the implementation failed.
- **Unanimous: B last for now.** A forgiving body can make a bad brain look good (the reflexes lesson again). Gemini:
  borrow only a minimal reserve if the tomorrow test needs it.
- **C second** for GPT and Gemini (closest to "goals of his own"); DeepSeek puts a hunger safety gate on curiosity
  second and calls C premature while Bob still starves.
- **The fix:** pay only for a new best (a record/watermark per colour), so repeating a known event, or noise, pays
  nothing once its record is set (GPT, Gemini); DeepSeek's potential-based version reaches the same end.
