# Spike: reading ingredient lines from other recipe sites

A spike on 2026-12-19. The code was thrown away. This records what was tried and found.

## The question

An earlier spike read one household's ingredient lines with rules built into the app, with no AI and no food list. Do rules of that kind read lines from other sources: everyday cooking, baking, metric recipes, and recipes in other languages?

## What was tried

A browser driven by a script (Playwright) opened twelve public recipe sites, one page at a time with a pause between pages, and kept up to 30 recipes from each. It kept a recipe only where the page carried a schema.org Recipe block, and took the ingredient lines from that block. It followed each site's robots.txt. Where a site answered the browser with a refusal, the script recorded it and left the site alone.

The collected recipes are test material. They are kept outside the repository and are not part of ricette.

The reading rules were written again for this spike, about 70 lines of Python, because the earlier spike's code was not kept. They do the same things: a number, fraction or range at the start of the line is the amount, the next word is the unit if it is on a list, text in brackets or after the first comma is a note, and what is left is the food text. Two unit lists were used: 108 English spellings, and a wider list with 85 Italian, German and French ones added. Because the rules were rewritten, these figures can't be set beside the earlier spike's.

Fourteen lines from each site were then read by eye to see what kinds of mistake the rules made. That is too few to give a rate, so none is given.

## What it found

### Collecting

| Result | Sites |
|---|---|
| 30 recipes kept | 5 |
| Refused the browser (HTTP 403) | 6 |
| Opened, with no Recipe block on any of 90 pages | 1 |

The five sites gave 150 recipes and 1,613 ingredient lines. In all 150 the ingredient lines were a flat list. On one site, 24 of the 30 recipes had their method split into named sections; on the other four, none did.

### Counts by site

| Site | Recipes | Lines | An amount | A unit, English list | A unit, wider list | A note |
|---|---|---|---|---|---|---|
| UK, everyday, metric | 30 | 270 | 237 (88%) | 159 (59%) | 159 (59%) | 41 (15%) |
| US, baking | 30 | 274 | 257 (94%) | 246 (90%) | 246 (90%) | 221 (81%) |
| Australia, everyday | 30 | 401 | 371 (93%) | 296 (74%) | 296 (74%) | 288 (72%) |
| France | 30 | 334 | 278 (83%) | 106 (32%) | 182 (54%) | 29 (9%) |
| Italy | 30 | 334 | 0 (0%) | 0 (0%) | 0 (0%) | 32 (10%) |
| All five | 150 | 1,613 | 1,143 (71%) | 807 (50%) | 883 (55%) | 611 (38%) |

### What the rules got wrong

- The amount comes last. Every line from the Italian site is written food first: "Farina 00 75 g", "Aglio 1 spicchio", "Pepe nero q.b.". The rules look for the amount at the start, so they found none.
- A unit of more than one word. "1 cuillère à café de thym" gave the unit "cuillère" and left "à café de thym" as the food.
- A joining word stuck to the food. "5 cl d'eau" gave the food "d'eau".
- A preparation with no comma. The UK site's lines have none: "1 red onion cut into thin wedges", "2 large eggs lightly beaten". All of it stayed in the food.
- A second amount. The baking site gives a volume and then a weight: "1 cup (227g) ricotta cheese". The weight became a note. That is why 81% of its lines have a note.
- Two amounts side by side. "2 litres / 2 quarts water" left "/ 2 quarts water" as the food.
- A count of packs. "2 x 400g cans drained butter beans" gave the amount 2 and no unit.
- A size word before the unit. "small bunch coriander" gave no amount and no unit.
- Brackets the site added. One site's Recipe block wraps each note in brackets with a comma inside, sometimes nested: "1/3 cup finely chopped parsley ((Note 2))". The rule for brackets left a stray ")" in the food.

## Limits

- Five sites and 150 recipes. Six sites refused the browser: the German one and five in English. No German line was read.
- Every line came from a Recipe block, which the site's own software writes. A line there can differ from the line shown on the page.
- No answer key exists for these lines, and no rate of correct readings was measured.
- No food list was used, so nothing here measures matching a food.
