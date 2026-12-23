# Round 1 on "a curiosity that wakes up" (22 Dec 2026): ChatGPT (6.3 Astra Extra High), DeepSeek (DeepThink), Gemini (Auto)

Question: `council_curiosity_wake_r1.txt` (draft v1). Opinions only; the creator decides. Grok not asked. ChatGPT's answer was
read from the page's paragraphs; a small table or formula in its point 3 was not captured.

## 1. Is STALE a fair general rule, or a gift?
**All three: fair.** It names nothing, pays nothing and presses nothing. ChatGPT: write down openly that it assumes "old knowledge
becomes less trustworthy with time". DeepSeek: fair only if `T` is fixed by the pilot and the same everywhere. ChatGPT and Gemini:
a pull that is too strong turns curiosity into pressing the buttons in turn, however hungry he is.

## 2. Is SHAM the right control?
**All three: not as written.**
- ChatGPT: it also scrambles today's own pull. Keep that, and shuffle only the **ages** among the actions already tried in the situation.
- DeepSeek: new random order at every step adds noise of its own; use a fixed wrong order per life.
- Gemini: random pushes already give 99% here, so SHAM will probably tie or win in Button World whatever STALE does.
- ChatGPT: SURPRISE needs its own control: the same number of alarms at moments that have nothing to do with his errors.

## 3. Pilot and pass rules?
Mostly sound. **Gemini and ChatGPT, separately: the pilot could freeze a `T` that is too slow.** He starves in 210 steps; with `T` = 3,000
the pull has only reached about a quarter of its strength by then. Also: count real changes of choice for both versions (one
alarm can refresh all 40 marks); -25% in Snake is generous (Gemini); 48 seeds may be few (DeepSeek); fix the meaning of
"settled" (DeepSeek).

## 4. A better mechanism?
- **ChatGPT: count visits to the situation, not steps of life,** so that a rarely met situation does not become fascinating only
  because he was elsewhere. It matters most in Snake.
- Gemini: scale the pull by how bad he feels (hungry: doubt more; well fed: doubt less).
- DeepSeek: simply forget the "tried" mark after N steps.

## 5. What could mislead?
- **More random is not more learning** (ChatGPT). After a change, ask whether his own scores, without the pull, come to prefer the
  new food button when it can work.
- Survival hits its ceiling here (all three). Report recovery speed and meals too (Gemini).
- The last life's ages carry into the next one, so STALE may wake at a birth by coincidence (Gemini).

**Votes:** test STALE, keep SURPRISE as a challenger (ChatGPT); STALE is much better grounded (Gemini); DeepSeek gave no ranking and prefers
forgetting the mark.

## Claude's check of the timing doubt (exact reruns of 14 saved runs; `portable/studies/curiosity_wake/shapes_out.txt`)
The worry was right that `T` matters, but the other way round. In settled life his two best buttons are often almost equal (median gap
0.05), so v1's square-root pull would have changed 38-56% of his choices: v1's own pilot limit (5%) would have stopped it.

## Agreed for draft v2 (the creator decides)
1. STALE counts **visits to the situation**; its pull is **squared** (slow start). Pilot values 100 / 300 / 1,000; one cost limit, 10% of
   settled choices, for both versions.
2. Two shams: shuffled ages (STALE) and random alarm times (SURPRISE).
3. Reported beside: has he relearned, or is he only more random?
4. Not now: scaling by hunger; a plain "forget the mark" timer.
