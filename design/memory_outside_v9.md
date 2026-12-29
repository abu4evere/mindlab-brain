# The recipe beside the best known ways (v9, 29 Dec 2026)

**Status: written before the first life of this race, and before the result of v8 was seen. A look, no test.** So far the recipe raced against rivals of our own making. A reader will ask how it does beside what is known. It goes on with `memory_outside_v8.md`.

## Who runs (`portable/studies/outside/known.py`)
All see the same photos through the same eyes, in the same order, with the same changes. The net, where there is one, is the same net.
- **long:** the recipe, as in v8. One net, all memories kept, days that do not fit passed over, 300 extra lessons at a sign. Nobody tells it anything.
- **sam: SAM-kNN** (Losing, Hammer & Wersing 2017). Written anew from the paper and the authors' program, both read. No net: it asks the five nearest old moments. A short memory whose length it picks by its own errors; a long one, out of which goes for ever what the present contradicts. The paper's own numbers (5 neighbours, at least 50, room for 5,000).
- **nse: Learn++.NSE** (Elwell & Polikar 2011). **From memory, the paper was not opened.** A new net for every 500 moments, all kept, their votes weighed by how well they do now and lately.
- **amr: Adaptive Memory Realignment** (arXiv 2507.02310, read by way of a reader's report). When a name's pictures have changed, all old moments of that name are replaced by new ones. Its own detector looks at pictures only, and here only the names change, so it would see nothing. So **it is told**: which names changed, at the very step, and it gets the 300 lessons 20 steps later. That is more than its authors gave it.
- **amrsign:** the same, but it is told only at the recipe's own signs. Then both notice equally well, and the difference is what they do with old memories.
- **keep:** told like amr, but nothing is replaced: it relives the old moments that hold now and keeps the others. Not a rival but a ruler: the best that passing over can be. Against amr it has one difference only, kept or replaced.

## Practice (net 900; whole time, back in a known world)
| | long | amrsign | amr | keep | sam | nse |
|---|---|---|---|---|---|---|
| self, turned | 58.9, 54.1 | 57.9, 44.3 | 58.5, 44.7 | 59.7, 55.0 | 38.7, 31.6 | 45.7, 29.4 |
| self, many | 56.1, 43.8 | 54.2, 35.5 | 55.2, 38.1 | 57.7, 49.8 | 35.6, 24.2 | 44.2, 24.6 |
| blind, turned | 48.5, 42.3 | 47.6, 37.6 | 47.5, 37.6 | 49.4, 44.7 | 31.4, 26.0 | 35.8, 23.9 |
| blind, many | 45.6, 39.2 | 44.8, 33.1 | 45.1, 33.6 | 47.7, 42.3 | 29.3, 20.5 | 34.5, 19.4 |

The rivals' settings were picked here in their favour: when the told ones get their lessons (20 steps after the change; 50 and 100 were worse), how long a stretch of nse is (200, 500, 1,000 moments) and how many lessons it gets, SAM-kNN with room for everything (no difference). For the named eyes there was no practice.
The plain net in the new program lives the life of all+ in the old one to the last bit. SAM's voting is that of scikit-learn; on a small made-up stream its short memory shrinks after a change and its long one empties of what is contradicted.

## The race
Lives 200 to 207 (eyes 0 to 7 once more, new dice for photos, names and changes), worlds turned and many, eyes named, self and blind.

## The lines (whole time after the first change; steps 10 to 100 back in a known world; both worlds; 99 of 100 over nets), for each kind of eyes
- **"Better than the best known ways"** only if long is clearly better than sam, nse and amrsign in all four numbers.
- **"It stands up even to one who is told"** only if long is not clearly worse than amr in any of the four, and clearly better back in a known world in both worlds.
- **"Keeping beats replacing"** only if keep is clearly better than amr back in a known world in both worlds, and not clearly worse over the whole time in either.

What it cannot say: these known ways were made for other things (sam for streams of few numbers, amr for pictures that change), and the worlds here are ours, made of old names coming back. "Better" means better here.

## Guesses (00:05)
| | named | self | blind |
|---|---|---|---|
| better than the best known ways | 50% | 70% | 55% |
| stands up even to one who is told | 60% | 80% | 65% |
| keeping beats replacing | 90% | 93% | 90% |

Weakest: the whole time against amrsign, where most of the time nothing changes. With named eyes sam should come much nearer, because there near photos have the same name.
