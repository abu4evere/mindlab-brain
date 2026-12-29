# Real data that drifts by itself (v12, 29 Dec 2026)

**Status: the plan, the lines and the guesses, written before any life on this data.** So far every world was ours: names were changed by us, at a stroke. A reader will ask whether the recipe is good for anything when the world changes on its own. The creator, 29 Dec: "yes download both insect files to Azure".

## The data
INSECTS (Souza, Reis, Maletzke & Batista 2020, Data Mining and Knowledge Discovery 34:1805-1858, arXiv 2005.00113; USP DS Repository, CC BY 4.0; read: sections 5.2 to 5.6 and 7.1, table 5). A light sensor hears flying mosquitoes: three kinds, males and females, so six names; 33 numbers for each one that flies by. The warmer the air, the faster the wings beat, so the same sound means another mosquito at another temperature. The temperature is not in the file.
**Said openly:** the sounds are real, the order is not. The authors sorted real recordings by temperature to make the changes. How often each kind comes changes too, and at times the same kind comes many times in a row (40 of 100 moments have the name of the one before; the longest row is 3,597). Before this plan I looked only at that: order of the names, rows, whether numbers are missing (`look0`, no learning).

- **Practice: `abrupt_balanced`**, 52,848 moments, six temperatures, five sudden changes.
- **Race: `incremental_reoccurring_balanced`**, 79,986 moments: slowly from 20 to 40 degrees, slowly back to 20, slowly up to 40 again. The turns are at 26,568 and 53,364. **So up to the first turn every temperature is new, and after it every temperature has been there before.**

## A life (`portable/studies/outside/insects.py`)
The moments come in the file's order, two at a time. First each way must name them, then it is told the names and learns. Counted is how many were named right before they were learned. Nobody is told that anything changes. The net is the same as in all looks (128 inner numbers; begins with nothing), one lesson for every two moments, 32 old moments relived with it.

| way | |
|---|---|
| **long** | the recipe exactly as in v8, no number changed for this data |
| **all** | keeps and relives everything evenly, with long's extra lessons at long's signs. The one difference to long: nothing is passed over |
| **plain** | the same without extra lessons: the usual way today |
| **throw** | at long's signs everything older than the last 200 moments is thrown away. The one difference to long: thrown away, not passed over |
| **recent** | relives only the last so many moments |
| **sam**, **nse** | SAM-kNN and Learn++.NSE as in v9. This is what they were made for |
| last name, most frequent | no learning: says the name of the moment before; says the most frequent name of the last 1,000 |

Beside them stand the paper's numbers for the same file: Adaptive Random Forest **77.13**, Leveraging Bagging **72.30**, last name 40.46. Run by its authors with their programs, not by us.

## Practice, on the other file, may only decide this
1. How the 33 numbers are made ready, the same for everybody, picked by how well **plain** does (not long): spread and middle taken from the first 1,000 moments; the same after a logarithm; or taken anew from everything so far, once a day.
2. How long "recent" is (200, 1,000, 5,000) and how long a stretch of nse is (200, 500, 1,000), each in the rival's favour.
Nothing in the recipe is changed after practice. If it does badly there, it goes into the race all the same.

## The race: 8 nets (dice 1200 to 1207; sam has no dice)
Two parts: **new** = moments 2,000 to 26,568, **known again** = 26,568 to the end; **whole** = both.
"Clear" = 99 of 100 intervals without zero twice: over the 8 nets, and over the 38 stretches of 2,000 moments. All of it is **one** stream: this can say how it is on this file, not on drifting data in general.
- **"On this real drift, passing over what does not fit helps"** only if long is clearly better than all over the whole time.
- **"Keeping beats throwing away when old conditions come back"** only if long is clearly better than throw in known again.
- **"Better than the best known ways"** only if long is clearly better than plain, recent, throw, sam and nse over the whole time and in known again.
- **"Beside the best published"** only if long, counted from the very first moment, reaches 77.1.
- A line that fails with long clearly **worse** is said just as loudly.
Counted once more without the moments that stand in rows of 20 or more of one name; if a word changes by that, it is said.

## Guesses
| | |
|---|---|
| passing over helps | 25% |
| keeping beats throwing away | 65% |
| better than the best known ways | 12% |
| beside the best published | 15% |
| long clearly worse than all | 25% |

Why so low: warm air changes the sounds little by little and all of them a little, while the recipe looks for whole days that say the opposite. I think that here it will mostly keep everything and pass over nothing, so it will be about as good as plain. If so, that is worth knowing: its gain belongs to worlds that contradict their past.

## What practice gave (`abrupt_balanced`; written 29 Dec, 12:21, before the race began)
Named right of 100 from the first moment. The paper has 74.34 for Adaptive Random Forest and 68.39 for Leveraging Bagging on this file.
- **How the numbers are made ready**, judged by plain, two nets each: first 1,000 moments 75.80 and 75.82; **after a logarithm 76.26 and 76.25**; anew every day 75.83 and 75.84. Taken: the logarithm.
- **recent:** last 200 moments 77.80, **1,000: 77.86**, 5,000: 76.83. **nse:** stretches of **200: 72.69**, 500: 71.73, 1,000: 67.09. Taken: 1,000 and 200.
- Everybody once, one net: long 77.12 (18 signs for five changes), all 76.03, throw 77.56, sam 75.92.

So already the plain net that relives everything stands above the paper's best here, and forgetting quickly (recent, throw) is a little better than the recipe where no old temperature returns. The guesses above stay as they were written.
