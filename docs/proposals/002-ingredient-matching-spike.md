# Spike: can built-in rules read real ingredient lines?

A spike on 2026-12-19. The code was thrown away. This records what was tried and found.

## The question

ricette is to treat the text a cook typed as the ingredient, and to label parts of it (amount, unit, food, note) where it can. That only works if rules built into the app, with no AI and no food list, can read most real lines. Can they?

## What was tried

About 250 lines of Python:

- a list of roughly 50 units and their spellings
- a pattern for numbers, fractions, mixed fractions and ranges
- a pattern for a container with a size ("1 (15 oz) can")
- the rule that text after the first comma, or in brackets, is a note

It was run over the owner's 15,278 real ingredient lines from 2,665 recipes. It knew no foods: the food was whatever text was left over.

There is no answer key for these lines, so correctness was judged by reading two random samples: 60 lines from the whole file, and 70 from the 5,413 lines that don't look like cocktail ingredients. Those samples are small, and the figures from them are rough.

## What it found

**Counts over all 15,278 lines**

| Found | Lines | Share |
|---|---|---|
| An amount | 14,712 | 96.3% |
| A unit | 13,701 | 89.7% |
| An amount and no unit ("2 eggs") | 1,070 | 7.0% |
| No amount ("salt and pepper") | 566 | 3.7% |
| A note | 2,482 | 16.2% |
| A range | 85 | 0.6% |
| A container with a size | 98 | 0.6% |
| An alternative ("or") | 116 | 0.8% |
| Some food text | 15,251 | 99.8% |

Every line that starts with a number gave an amount.

**How often the reading was right**

- Whole file: 58 of 60 sampled lines were read correctly in every part.
- Cooking lines only: 62 of 70. The amount was right in all 70. The eight errors were in the unit or the food.

**What it got wrong**

- A unit word that is also a food: "5 Cloves" was read as five cloves of nothing.
- A size in brackets before the food: "1 (2½- to 3-pound), spaghetti squash".
- A unit spelling not on the list: "Flozs", "swatches".
- A container after a measure: "750 ml bottle Rittenhouse Bonded Rye" kept "bottle" in the food.
- A preparation word with no comma: "2 limes sliced".
- Noise from the source: "1 w MINT SPRIG".

Each is a line a cook could put right by moving one label.

**How many foods there are**

Finding the food text is not the same as knowing the food. Grouping the food text loosely (lower case, plurals folded) gives:

| Grouping | Distinct foods | Cover 80% of lines | Cover 95% | Seen once |
|---|---|---|---|---|
| As written | 3,860 | 1,147 | 3,098 | 2,376 |
| Describing words dropped ("fresh", "chopped", "unsalted") | 3,523 | 936 | 2,761 | 2,130 |
| Last two words only | 2,451 | 524 | 1,689 | 1,278 |

More than half of the distinct foods appear on one line only. Many of those are a brand or a variety of a common food: "Old Raj 110-proof dry gin", "Anjou pears", "POM Wonderful pomegranate juice".

## What this means

1. **Rules are enough for amount and unit.** No AI is needed to read them from English lines like these.
2. **The food is the hard part, and its difficulty is the long tail.** A starter list of a few hundred foods would match under half of these lines. Covering 95% by listing foods would take around 3,000 entries, most of them rare.
3. **The tail is better served by structure than by length.** Most rare foods are a common food with a brand, a variety or a describing word in front. Aliases, a parent for each food ("rum" over "Appleton rum") and matching on the last words would reach them without listing each one. A food met for the first time can stay provisional.
4. **Mistakes are small and local.** That supports fixing a line where the cook is, one label at a time.

## Limits

- About two thirds of these lines are cocktail ingredients, which are regular: a number, an ounce measure, a spirit. The cooking lines did worse (62 of 70 against 58 of 60), and a household that cooks more than it mixes should expect the lower figure.
- The lines are one household's, in English, and many were imported from sites that write ingredients tidily.
- Correctness was judged from 130 lines by one reader.
- Nothing here tested another language.
- No food list was used, so nothing here measures how often a food would be matched to the wrong record.
