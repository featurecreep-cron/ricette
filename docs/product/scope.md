# Scope
> The product and every neighbour it deals with, person or system, with what passes between them: the line between what the product decides and what it has to live with. For anyone deciding whether something is the product's job.

Status: draft

## The first release
It is for the United States only: American words and items, and the units American recipes use, grams and millilitres among them.
- Getting ricette running: install it and open it for the first time, which makes that person the ricette admin and the first household admin. As ricette admin: upgrade it; change its settings on a page, where a setting given in the environment overrides the page; turn on a check for newer versions; add another household; make any member a household admin; see installation health; back it up and restore it.
- Joining a household: sign in with a password, a passkey or a one-time code sent by email; add or invite a member, give a role, leave or be removed, delete one's own account; get back in after a forgotten password, by email or, where there is none, only through a ricette admin. A household admin decides who is in. The recipes a member added stay when the member goes.
- Keeping a recipe: type it, paste it whole, import it from its web address or the page being read, or import one or many from a file; see a possible duplicate; add an introduction, recipe parts, pictures of the dish and of a step, servings, a yield, a source, prep time, cook time, waiting and total time; change it, delete it, and bring a deleted one back.
- Ingredient lines: put right what ricette read; choose between two items a recipe names, as in "chicken or beef", for the recipe or for one plan entry.
- Items and other lists: start from the starter set; open a page each for items, units, forms, tags, shopping categories and meal types; sort and filter the items, put one item or tag under another, and merge two that are the same.
- Finding a recipe: search by title, item or tag, misspelt or not; filter to recipes with, or without, several items or tags.
- Cooking: scale a recipe, keep the screen on, mark an ingredient line or a step as done, and on a phone take a quick look at the ingredients of the step in hand.
- Planning: put a recipe, an item such as chicken, or typed text on a day or in a week without a day, in a meal or in none; move, copy or remove one plan entry or a whole meal; choose the day a week starts on.
- Making the shopping list: add planned recipes and items, as they are planned or later; add anything by hand, eaten or not, such as baking paper; paste a whole list. What a planned recipe added follows changes to the recipe and the meal plan until it is ticked. Amounts of one item in the same form and package add up when both are volumes, both weights or both counts.
- Shopping: see the shopping list by shopping category or by recipe, filter it, tick one shopping line or all that are shown, keep one for later or for a special trip, shop at the same time as another member, copy it or print it.
- On every page: open help, undo the last change made on this device, and go on making changes on an open page while the connection is gone, which are sent when it is back.
- An export for another recipe app: a household admin exports every recipe, an editor the ones they added.

A viewer reads the household's recipes, meal plan and shopping list, and cannot change or export them. Scaling and marks made while cooking are each person's own, a viewer's too.

## Later
The order of the lists here is the plan; the goals order what is inside a list and what is not on this page.

Next after the first release:
- moving from another recipe app with everything built up there, such as ratings and items, which ricette can read from the app itself, where a file brings only recipes;
- a view made for cooking;
- a shopping list that opens with no connection;
- ratings and the cooking history.

After those, in no order:
- Recipes: one kept as only a title and a link; one from a photograph, a video or Pinterest; notes; scaling amounts inside the method; collections, a member's own among them; a recipe book that a member edits and publishes.
- Items: what is in stock, and what can be cooked from it; substitutes a recipe does not name itself; tools.
- Planning: nutrition figures and what a meal costs, and planning a week by either; giving preparation to a member.
- Shopping: stores, each with its own order of shopping categories; amounts in the units an item is sold in; adding a volume to a weight; several shopping lists; a wishlist; asking a member about a shopping line; changes by voice; ordering from a store or a delivery service.
- Sharing outside the household: a recipe or a collection with another household; the shopping list or the meal plan by a link.
- People and places: rights set screen by screen; a person in two households; signing in with an account from another service (OIDC, SAML); other countries and their languages; a hosted ricette; a phone app; other programs working with a household's recipes.
- On every page: undo of several steps, and redo.
- With no connection: opening recipes and the meal plan.
- Running ricette: under a sub-path of another site; backups on a schedule.
- Advanced: scanning a store receipt for what was purchased; perhaps controlling the appliances used for cooking.

AI comes once everything under "Next after the first release" is complete. A household's own assistant comes first, and AI built into ricette follows. Everything ricette promises works without AI.

## Context
| Neighbour | What it gives the product | What the product gives it |
| --- | --- | --- |
| Website with a recipe | The recipe, from its web address or the page a member is reading | Its full address, shown as the source |
| Book or handwritten recipe | Its text, read by the phone and pasted | Nothing |
| Text message | A list, pasted | The shopping list |
| Paper | Nothing | The shopping list |
| Another recipe app | A file of recipes | An export |
| Backup file | Everything, at a restore | Everything |
| Reverse proxy | The address ricette was reached at | Nothing |
| Email service, if set up | Nothing | An invitation, a one-time code to sign in, or a way back in |
| List of ricette's versions, if the check is on | The number of the newest version | Nothing of a household |
| Sources of the starter set | Items, when ricette is built and never while it runs | Nothing |
| Later: app a household is moving from | Everything built up there | Nothing |
| Later: program a member lets in | Changes to the meal plan | Recipes |
| Later: assistant | Changes a member asks for | Recipes, meal plan and shopping list |
| Later: person sent a link | Ticks on the shopping list | The shopping list or the meal plan |
| Later: store or delivery service | Nothing | An order |
| Later: store receipt | What was purchased | Nothing |
| Perhaps later: appliance used for cooking | Nothing | What it is to do |

## Not the product's job
- Keeping a record of what a person ate, or advising on a diet. ricette knows what a household keeps and plans, not what anyone ate.
- Saying that a recipe is safe for someone with an allergy. What ricette reads can be wrong, and it does not know what is in a package.
- Being a public place for recipes, with followers and strangers' ratings. Only members see a household's recipes, unless it shares them.
- Getting past a website that asks for a sign-in or refuses ricette. A member can send the page they are reading.
- Running a restaurant or a commercial kitchen. ricette is for a household.
- Keeping an installation reachable. The certificate, the reverse proxy and where the backup file is kept are the ricette admin's.
- Signing a household up for a hosted ricette. Whoever hosts it does that.

A request that is not on these lists, and that none of these reasons refuses, joins the Backlog, the list of features ricette might have. Being on it promises nothing until the goals choose it.

Decisions: D3, D6, D7, D8, D10, D11, D12, D14, D15, D16, D18, D19, D20, D26, D29, D35, D39, D59, D61, D66, D69, D79, D82, D84, D87, D90, D96, D97, D109, D110, D114, D120, D123, D124, D127, D128, D138, D141, D162, D168, D170, D171, D172, D174, D176. Assumed: D9, D43.
