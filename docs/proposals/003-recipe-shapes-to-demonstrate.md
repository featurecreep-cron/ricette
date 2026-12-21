# Recipe shapes to demonstrate

A catalogue of every shape a recipe can take under the decisions in `docs/roadmap.md`, and a set of example recipes that between them show most of them. Some shapes have no example yet; those found so far are listed at the end of section 2, and the list is not complete. Design sessions draw their mock-ups from it. Build sessions draw their tests from it.

Written 2026-12-19. It follows the roadmap: when a roadmap decision changes, this changes with it. Anything marked *later* is not in the first release and is here so the design leaves room.

One thing here is not settled. Forms are a direction and not a decision, so the form values and examples change with the backlog item "Similar foods and the forms a food is sold in".

The roadmap moved on 2026-12-20 and this catalogue has not been rewritten to match. Until it is, read it with these changes:

- A "part" is now a section. A "food" is an item in the catalogue and an ingredient on a line. A "note" on a line is now part of the item, a preparation, or the cook's text. A preparation is decided as data, is labelled from the first release, and no longer waits on the design of forms.
- There are four times, not five: prep, cook, waiting and total. "Ahead" and "passive" are both waiting.
- The flags are decided. Optional belongs to the line. "Doesn't scale" is a mark on one amount. Nothing on a line says "not to buy". Where this document says a flag waits on open question 5, it no longer waits.
- Where it names the roadmap's Parts section, that section is now called Sections.
- A line can say more than the rows in section 1 list: several amounts, an amount counted in another item, substitutes with their own amounts, and a use. They are in the roadmap under "Ingredient lines", and 36 worked examples are in `docs/proposals/005-ingredient-lines-items-and-substitutes.md`.

## 1. What can vary

Multiplying these values out would give millions of combinations, most of them the same case over again, so nothing here tries to.

### A recipe

| Thing | Values |
|---|---|
| Parts | one unnamed part · two or more named parts · a mix of named and unnamed · *later:* a part that is another recipe |
| Yield | none · a number of servings · a range of servings · a named yield ("1 loaf", "500 ml") · servings and a named yield |
| Times | none · total only · prep and cook · prep, cook and passive · ahead as well · times typed as words ("overnight") · *later:* times kept as imported, where total includes the waiting |
| Author | none · a name |
| Source | none · a web address · a book and page · free text |
| Tags | none · tags with no parent · a tag under a root the app knows (cuisine, course, diet) · a tag two levels down · a tag under the household's own root · a tag with a colour or icon |
| Picture | none · one for the recipe · *later:* more than one |
| Description and notes | none · a description · a note |
| State | title only · no ingredients · no method · complete |

### A part

| Thing | Values |
|---|---|
| Name | none · a name |
| Ingredient lines | none · one · many |
| Method | none · one block of text · several steps |
| Picture | none · *later:* one |
| Times | none · *later:* its own times |
| Note | none · *later:* a note |
| Scale in the view | follows the recipe · *later:* set apart ("1.5× the sauce") |

### A step

| Thing | Values |
|---|---|
| Text | one sentence · several paragraphs |
| Picture | none · *later:* one |
| A time in the text | none · "bake for 40 minutes" (*later:* labelled, and usable as a timer) |
| Refers to | nothing · *later:* an ingredient line · *later:* another recipe |

### An ingredient line: what was typed

| Thing | Values |
|---|---|
| Amount | none ("salt") · whole number · decimal · leading-point decimal (".75") · fraction ("1/2") · single-character fraction ("½") · mixed ("1 1/2", "1½") · run together ("11/2") · a word ("a", "two", "half a") · a range ("2-3", "2 to 3") · two amounts ("1 cup (120 g)") · a sum ("1 cup plus 2 tbsp") |
| Unit | none ("2 eggs") · a measure (g, cup) · a piece word (clove, sprig) · a vague measure (pinch, dash) · a container (can, jar) · a container with a size ("1 (15 oz) can") · a household's own unit · a spelling the app doesn't know ("Flozs") · a word that is also a food ("5 cloves") |
| Food | a general food · a variety ("Anjou pears") · a branded product ("Old Raj dry gin") · two foods on one line ("salt and pepper") · a food with a describing word in front ("fresh", "large") · no food the app can find |
| Form | none · a form the food is sold in ("canned diced tomatoes", "boneless skinless chicken thighs", "dried beans") · a form the app doesn't know for that food · two recipes wanting different forms of one food |
| Notes | none · after a comma · in brackets · before the food ("chopped parsley") · with no punctuation ("2 limes sliced") · "to taste", "for serving" |
| Alternatives | none · "or" inside the line · "or" in brackets |
| Flags in the wording | optional ("if desired") · not to buy ("zest of the lemon above") · doesn't scale ("oil for the pan") |
| How it was typed | ordinary · ALL CAPITALS · stray spacing · noise from a source ("1 w MINT SPRIG") · looks like a heading ("For the sauce:") · another language's word order ("farina 200 g", "sale q.b.") · decimal comma ("1,5 kg") |

### An ingredient line: what the app knows

| Thing | Values |
|---|---|
| Labels | none: text only · some: amount and unit, no food · amount, unit and food · with a form and notes · *later:* the end of a range, a container, an alternative, and preparation if the design of forms needs it |
| Each label | tentative · confirmed by the cook · corrected by the cook |
| The food | provisional · a real food in the household's list · matched by an alias · matched to a starter food · placed under a parent · wrongly matched |
| The unit | built in · the household's own · not recognised |
| After an edit to the text | labels still fit · a labelled word was changed · the line was rewritten |
| *Later:* made from | nothing · the food stands for the household's standard recipe · the cook picked a recipe for this line |

### Two or more recipes together (for the shopping list)

| Thing | Values |
|---|---|
| The same food | same unit · units that convert (g and kg) · units that don't (cups and grams) · one with an amount and one without · one a count and one a weight |
| How well known | both lines labelled · one labelled and one text only · both text only, same words · both text only, different words for the same thing |
| How specific | both general · one general and one a brand of it · two brands of one food |
| Scaling | plan entry at the recipe's own servings · at a different number · a recipe with no number in its yield |
| Parts | *later:* a line in a part scaled apart from its recipe |

## 2. The example recipes

Each is small enough to mock up in full.

| # | Recipe | Why it is here |
|---|---|---|
| 1 | **Buttered toast** | The least a recipe can be. One unnamed part, two lines with no amounts, a one-sentence method, nothing else. The plain editor must be no more than this. |
| 2 | **Title only: "Nonna's ragù"** | Saved with a title and nothing else. Can it be planned, and what does the list do with it? |
| 3 | **Negroni** | A drink. Three equal fluid-ounce lines, two branded products and a general food, a garnish with no amount, yield "1 drink", no times. Brands under their general foods. |
| 4 | **Weeknight stir-fry** | Everything understood, with a picture. Every line is fully labelled and confirmed, including "500 g boneless skinless chicken thighs" (a form the app knows), "20 g fresh ginger", "2 cloves garlic" and "1 large onion" (a describing word in front). Prep and cook times, servings 4, tags with no parent. Nothing is left for the cook to confirm. |
| 5 | **Marinated roast chicken** | A whole chicken. All five times, with "overnight" typed as a word and ahead kept outside total. Serves 4 to 6. "Salt and pepper, to taste", an optional line, a line that doesn't scale, and a line not to buy ("zest of the lemon above"). |
| 6 | **Apple pie** | Two named parts, crust and filling, each with its own lines and steps (*later:* a picture, times and a note each). A variety ("Granny Smith apples"). The recipe's total time is typed. |
| 7 | **Sourdough loaf** | Named yield with servings ("1 loaf, 12 slices"), all weights in grams, a range ("350-375 g water"), a long passive time, a household's own unit ("1 scoop starter"). |
| 8 | **Chili** | Containers with sizes ("2 (15 oz) cans"), "5 cloves garlic" beside "5 cloves" (the spice), "1 large onion", an alternative inside the line ("beef or turkey") and one in brackets ("1 tbsp chili powder (or 2 tsp paprika)"), canned diced tomatoes of a named brand (a form and a brand together), two amounts ("1 cup (240 ml) stock"). |
| 9 | **A recipe card typed from memory** | "a couple handfuls spinach", "an onion", "butter, about half a stick", "1 cup plus 2 tbsp flour", "smoked butter" (a form the app doesn't know for that food), the method as one long paragraph, a line that looks like a heading. The source is free text ("Aunt May's card"). Most labels tentative, several lines text only. |
| 10 | **A spice mix** | Ingredients and no method. Yield "about 1/2 cup". The other half-empty case is a recipe with a method and no ingredients, shown as a variant. |
| 11 | **Pasta al pomodoro, in Italian** | "200 g di spaghetti", "sale q.b.", "1,5 kg pomodori". Another word order, a decimal comma, units and foods in another language. |
| 12 | **An all-capitals bar recipe** | "2 OUNCES PLYMOUTH GIN", ".5 OUNCE COCO LOPEZ", "1 w MINT SPRIG", "11/2 floz Rittenhouse". Leading-point decimals, run-together fractions, noise. |
| 13 | **Sunday roast** | Three parts where one is unnamed. Tags two levels down a known root (Cuisine, then British, then a region), a tag under the household's own root, a tag with a colour and an icon. A description and a note. Author, and a book-and-page source. |
| 14 | **Stir-fry, edited** | Recipe 4 after the cook edits three lines: one where the labels still fit, one where a labelled word changed, one rewritten. Shows what happens to confirmed labels. |
| 15 | *Later:* **Lasagne with the household's pesto** | A line whose food stands for the household's standard recipe. Buying or making it, and scaling through the yield, as the backlog item decides. |
| 16 | *Later:* **Pie with the household's shortcrust** | Recipe 6 with the crust part replaced by another recipe. |
| 17 | *Later:* **A recipe that arrived from a website** | Named sections, steps with pictures, prep, cook and total times where total includes an overnight rest. Kept as it came. |

Not yet shown by an example:

- Times: total only.
- A time in a step's text ("bake for 40 minutes").
- Two recipes wanting different forms of one food.
- The later values: more than one picture, a step that refers to an ingredient line, and a recipe the cook picked for a line.
- Source: a web address, which appears only in the later example 17.
- A step whose text runs to several paragraphs.
- Amounts: a plain decimal, "1/2" on an ingredient line, "½", "1 1/2", "1½" and a range written "2 to 3".
- A vague measure (pinch, dash).
- A line with no food the app can find.
- Notes in brackets, before the food, with no punctuation, and "for serving".
- Stray spacing.
- A label corrected by the cook.
- A food that is provisional, matched by an alias, matched to a starter food, or wrongly matched.
- The same food in grams and kilograms; one line with an amount and one without; a count and a weight.

## 3. Pairs that must be seen together

These are the shopping-list cases. Each row plans two of the examples for the same week.

| Plan together | Shows |
|---|---|
| 4 and 8 | Garlic in cloves in both, and one large onion in both: the same food in the same unit, added up. |
| 7 and 9 | Flour in grams and flour in cups: what the list shows when two units can't be converted, as the units backlog item decides. |
| 4 and 9 | "1 large onion", labelled, and "an onion", text only: what merges, and what the list says it left alone. |
| 9 and 1 | Two text-only lines with the same words, and two with different words for the same thing. |
| 3 and 12 | A general food beside a brand of it, and two brands of one food: what the list shows, as the backlog item on similar foods decides. |
| 8 and 11 | Canned tomatoes and "pomodori" with no form: what the list shows for a form of a food beside a line with no form, as the backlog item decides. |
| 4 and 5 | Chicken thighs and a whole chicken: a food and a part of it, shown together. |
| 5 and 2 | A line with no amount, and a recipe with no ingredients. |
| 4 at 4 servings and 4 again at 6 | One recipe planned twice at different sizes. |
| *Later:* 6 with the crust at 1.5× | A part scaled apart from its recipe. |
| 1 and anything | A recipe with no number in its yield: the plan entry carries a multiplier in place of servings. |

## 4. What each example must show

For every example, the design shows and the build tests these six views. The examples marked *later* are shown by the design only. Examples 6 and 13 are built with parts as the roadmap's Parts section describes; a part's own picture, times and note are shown by the design only.

1. **The plain editor**, as first typed or pasted, before the cook has corrected anything.
2. **The recipe page**, in the cook's own wording, with tentative and confirmed labels told apart without relying on colour.
3. **Fixing one line**, by picking words and choosing what they are, with the keyboard alone and on a phone.
4. **Scaled**, at half and at double the recipe's servings, as a plan entry needs it. Also on the recipe's page. Shown with lines that have no amount, lines that don't scale, and amounts that come out awkward (a third of a cup, half an egg). The roadmap's Scaling section says how each is treated; lines flagged as not to be scaled wait on open question 5.
5. **On the shopping list**, alone and in the pairs of section 3, including what the list says it could not add up.
6. **Exported**, as the recipe standard's JSON-LD with the plain ingredient list always present, and in the household export.

## What this does not cover

- The meal plan and the shopping list beyond what a recipe contributes to them. Their own shapes are not catalogued yet.
- Accounts, households and members.
- How well lines are read. That needs real lines and a hand-checked answer key, as the roadmap says.
