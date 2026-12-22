# Ingredient lines, items and substitutes: what was tried and found

A record of tests run on 2026-12-20, before the model for ingredient lines is designed. The question was whether one way of storing a line, an item and a substitute can answer everything ricette will ask of them, now and later, and how fast.

Nothing here is a design. The tables are the ones the tests used, and the design may replace them. The code was thrown away. The decisions the owner took from these results are in `docs/roadmap.md`.

## What the tests ran on

- The owner's 15,278 real ingredient lines, in 2,665 recipes, read by simple rules. Those rules get some lines wrong, so every count taken from them is rough.
- A catalogue of 10,000 items in a tree: about 5,400 names from those lines, the rest made up. The 5,400 are every distinct text the rules took for an ingredient, misreadings included, and were counted by different rules from the roadmap's 3,900.
- 36 hard lines in 8 small recipes, written for the test and labelled by hand.
- PostgreSQL 18 on a server about 2 ms away. Every time below includes that round trip.
- A desktop Chromium without a window, for the editor.

## The hard lines

| Kind | Example |
|---|---|
| A pack size | 2 (15 oz) cans chickpeas, drained and rinsed |
| Counted in another item | juice of 1 lemon; zest of 2 lemons |
| A range, with an unmeasured extra | 2 to 3 tablespoons olive oil, plus more for drizzling |
| In words, or no amount | salt to taste; ice water |
| Said twice | 1 cup (227g) unsalted butter, softened |
| Added | 2 cups plus 2 tablespoons all-purpose flour |
| The size of each | 4 boneless skinless chicken thighs, about 6 oz each |
| One amount, two ways | 1 large or 2 small onions, sliced; 1 lb (about 3 medium) potatoes |
| Two ingredients, one amount | 1/2 teaspoon each salt and pepper |
| A substitute with its own amount | 1 tablespoon fresh thyme or 1 teaspoon dried thyme |
| A substitute made of two things | 1 cup buttermilk, or 1 cup milk plus 1 tablespoon lemon juice |
| Divided | 2 tablespoons butter or margarine, divided |
| Another recipe | 1 recipe pie crust (see note) |
| Part of an item, part of a pack | 4 egg yolks; 1/2 of a 14-oz can coconut milk |
| A length; a share | 1-inch piece ginger, grated; 2 parts gin |
| A brand; a regional name; a supply | mezcal, preferably Del Maguey Vida; 1 courgette; bamboo skewers |
| Optional; a use | chopped parsley, for serving (optional); vegetable oil, for frying |

## How they were stored

- **A line:** its text, whether it is optional, and its use.
- **The ingredients on a line:** each points to an item, and can point to another recipe.
- **Amounts, on each ingredient:** each is the amount, says it again, or adds to it. It holds a number, an upper end, words, a unit, the item it is counted in, the size of each, how it was measured, a use of its own, and whether it scales.
- **Descriptors, on each ingredient:** a word and its kind (a form, a preparation, a state).
- **Shares** of a divided line, by step.
- **An item:** its parent, its density, what one of it weighs by size or by pack, the item it comes from and how much each one gives, and tags.
- **A substitute:** for this much of an item, these items in these amounts, with a note, and whether it works both ways. It belongs to an ingredient on one line or to an item.
- **A parent item** says whether the kinds under it stand in for each other.

## What each activity gave

| Activity | Result |
|---|---|
| Scaling | Right on all 36 lines. Every amount on a line scaled together; the size of each one, and words, stayed. |
| Shopping list | Followed the tart into its pie crust. Put lemons on the list from juice and zest. Added butter given by weight, by volume and by a restated weight into one figure. Two wrong answers, the first two below. |
| Everything in grams, for nutrition and costing | 26 of 39 amounts. Each of the rest came with its reason: in words, no amount, a share, no weight known, another recipe. |
| Allergy check | Right, and it needs four answers: in it; in it but can be left out or swapped; only if a substitute is used; free. |
| What can I make | Right line by line, saying what covered each: the item itself, a more specific item, the item's source (a lemon for lemon juice), the line's own substitute, an item's substitute, or another kind under the same parent. |
| Prep list and start-ahead list | Right, from the descriptors. |
| Leftovers | Half a can of coconut milk; four egg whites left from the yolks. |
| Conversions the lines teach | Butter at 0.96 g per ml, a medium potato at 151 g, from lines that give an amount twice. |
| A divided line by step | Right. |

**Wrong answers**

The first two came from the shopping list and the last three from the substitute runs.

- Five lemons where four would do. Juice of 1, zest of 2 and 2 for garnish were added up. Counting the juice and the zest as parts of the same lemon gave four.
- "For garnish" showed against all the lemons. A use cannot be added up; a list line has to keep the recipe lines it came from.
- A line asking for unsalted butter was offered margarine, from butter's rule, ahead of salted butter, from its own. The nearest rule should come first.
- A substitute rule with one ratio was applied to an amount given in both cups and grams. A rule has to say what it measures in.
- "18 tbsp water" came out of a substitute rule. Amounts from a rule need the same stepping between units as scaled amounts.

**Could not be stored**

- Alternatives that span lines ("either these two lines or that one").
- A divided line that does not give its shares.
- An amount per person and not per batch.

## Substitutes, worked through

The pantry held milk, lemons, ground flax, water, fresh thyme, salted butter and margarine, and no buttermilk, eggs, dried thyme or unsalted butter. Each recipe was scaled by three. For the two lines that name their own substitute, the table shows the cook picking it.

| Line | Rule used | Becomes |
|---|---|---|
| 2 cups buttermilk | the item's rule | 6 cups milk and 6 tbsp lemon juice |
| 250 g buttermilk | the item's rule, through buttermilk's density | 3.08 cups milk and 3.08 tbsp lemon juice |
| 2 eggs | the item's rule, with its note "for baking only" | 6 tbsp ground flax and 18 tbsp water |
| 2 teaspoons dried thyme | the fresh thyme rule, read backwards | 6 tbsp fresh thyme |
| 1 tablespoon fresh thyme or 1 teaspoon dried thyme | the line's own substitute | 3 tsp dried thyme |
| 2 tablespoons butter or margarine | the line's own substitute, which gives no amount | 6 tbsp margarine, the butter's amount |
| 6 tablespoons unsalted butter | butter's rule, which should have come second | 18 tbsp margarine |
| 1 cup (227g) unsalted butter, in a separate run with no margarine | salted butter, once unsalted butter listed it, with the note "leave out other salt" | not worked out in that run |

With only plain "flour" in the pantry, a line asking for all-purpose flour was missing. The owner decided that is right unless the parent says its kinds stand in for each other.

## How long things took

**Asked of one recipe or one plan** (5 households, each with the 2,662 recipes and 15,209 lines in which the rules found an ingredient, so 76,045 lines; the hard features added at about the rates seen on recipe sites)

| What | Time |
|---|---|
| Shopping list from 21 recipes, other recipes followed | 14 ms |
| Everything in grams for 21 recipes | 4 ms |
| Prep list; leftovers | 6 to 8 ms |
| One recipe's page with all its data | 2 ms, 12.8 KB |
| Merging the most used item into another | 21 ms. An item is pointed at from nine places. |
| What the pantry stands for: 150 items, 1,000 rules, 3,123 parents | 7.6 ms |

**Asked of every recipe in a household** (2,662 recipes)

| What | Time |
|---|---|
| Can I make it, with every kind of substitute | 306 ms |
| Dairy check | 421 ms |
| Everything in grams | 842 ms. 54% of the amounts were worked out, with made-up item facts. |

These were written the plain way and not tuned. They are too slow to work out each time a list of recipes is filtered.

**How a line is stored** (20 households, 305,560 lines)

| | A row for each piece of data | One document per line | Main columns plus a document |
|---|---|---|---|
| Shopping list from 21 recipes | 3.3 ms | 2.9 ms | 1.9 ms |
| Recipes using an item or anything under it | 34 ms | 16 to 806 ms, by index | 20 ms |
| Merging one item into another | 19 ms | 210 ms | 106 ms, and 40 were missed |
| Reading every line of a household | 230 ms | 133 ms | 39 ms |
| Size with indexes | 99 MB | 153 MB | 70 MB |

**Matching a typed ingredient to 17,842 names** (the 10,000 items and their other names)

| Way | Time a line | A name found |
|---|---|---|
| The exact name | 0.7 ms | 79% |
| The longest name anywhere in the text | 0.9 ms | 91% |
| The same, then the nearest spelling | 2.2 ms | 97% |
| The longest name, done in the browser | 0.004 ms | |

"Found" means a name was found, not that it was the right one, and the catalogue was built from the same lines. All the names together are 110 KB compressed.

**One search box over 53,300 recipes**

| Way | Time | Forgives |
|---|---|---|
| Contains the typed text | 3 to 8 ms | accents, capitals |
| Whole words | 2 to 4 ms | accents, capitals, word order |
| Close spelling over the whole text | 45 to 1,540 ms | everything |
| Each word fixed against the words in use, then whole words | 2 to 9 ms | accents, capitals, word order, spelling |

The last one read "chiken", "old fashoned" and "tomatoe" correctly, and wrongly changed "de" to "del".

**Units and the tree**

- Across 300 random 21-recipe plans, 95.6% of the items on a list came in one unit. Converting everything would cut a list from 112 lines to 107. The collection leans towards drinks; a baking household would mix cups and grams more.
- Recipes using anything under one item took 6 to 8 ms whether the tree was stored as a parent link, a table of ancestors or a path.
- A starter set shared by all households, with a list of what each household hides, cost the same to read as a copy per household, at half the size.

**The line editor**

Three throwaway editors in React 19, 30 lines on the page, the line re-read against the names on every keystroke.

| | Boxes drawn behind a text field | An editable box made of the boxes | Words repeated as buttons below a text field |
|---|---|---|---|
| Work per keystroke, processor slowed 4 times (median / 95th) | 2.4 / 8.3 ms | 2.0 / 4.6 ms | 2.7 / 7.0 ms |
| A confirmed label stays on its words when text is typed before it | yes | yes | yes |
| Height on a phone | one row a line | one row, wraps | two or three rows |

Four of 30 lines were too long for one row on a 380-pixel screen, where the first editor's boxes stop lining up once the field scrolls sideways.

## What these results say

- One model held all 36 lines and answered nine different questions about them. Three further ways of writing a line had no place in it. Every fault found was something the model lacks. None was about speed.
- Anything asked of a plan or a recipe is a few milliseconds. Anything asked of a whole household needs its answer kept per recipe, and a rule for when to refresh it.
- A row for each piece of data is the only storage tried that keeps one place for each kind of thing, and it was the quickest to merge.
- Reading a line can happen in the browser, with the catalogue sent once.
- A third of the hand-labelled amounts could not be turned into grams, and nearly half of the amounts at size, where the item facts were made up. Nutrition and costing depend on how complete the items are more than on the line.
- Preparation and state words are data: they make a prep list and a start-ahead list.

## Not tested

- A phone's keyboard, its autocorrect, and a screen reader, in any of the editors.
- A unit that is an item at size; a share ("2 parts gin") turned into something to buy.
- Substitutes and "what can I make" when the pantry knows amounts, not only what is there.
- More than 305,560 lines, and several people writing at once.
- Any language but English.
