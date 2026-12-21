# Roadmap

What ricette will become. The first release is set out below, with some questions about it still open; the rest is not ordered yet. Design work reads this first: the data model and the shared parts are designed for everything here, and each release builds its own slice.

This is a draft for the owner to approve. It records an interview with the owner, area by area. A line marked **Decided** carries the date it was settled. The [Later](#later) table is decided as the main things the model must leave room for; its order, and the design of each row, are not. What is undecided is under [Maybe](#maybe) and [Open questions](#open-questions) and must not be built on. A line marked Proposed is not in the owner's words and waits for their answer.

## What ricette is for

A household runs its own installation and keeps its recipes there. Members plan meals from those recipes and shop from a list made from the plan. Anyone who can run a container can install it.

## Principles

1. **Using ricette must not feel like work.** Nobody is made to manage data they don't care about. Structure is offered at the moment it pays off, never demanded first. Nothing ever asks to be checked or managed, and never managing data never breaks anything. *Decided 2026-12-19; the last sentence 2026-12-20.*
2. **What the cook typed is the record.** Data is added on top of the text where the app can work it out. A feature that needs data it doesn't have says what it skipped and makes the fix easy on the spot. *Decided 2026-12-19.*
3. **Design wide, build narrow.** The model is designed for the whole of this document. A release builds only what it ships. *Decided 2026-12-19.*
4. **Narrow but finished.** A release has few features, and each one installs from the README, upgrades without losing data, works on a phone and is accessible. *Decided 2026-12-19.*
5. **Data is never trapped.** Export is in the first release and is never a paid feature. *Decided 2026-12-19.*

## Now: the first release

The first release is for any self-hoster, installing from the README. It is not yet meant for daily use. It shows the product working end to end.

It proves this loop:

1. Install ricette.
2. Create an account and a household. A household admin adds members.
3. Add a recipe by typing it.
4. Put recipes on a meal plan.
5. Get a shopping list from the plan.
6. Export the household's data.

Something goes in only if the loop breaks without it. "Break" means a stranger could not finish the loop, would lose data, would be unsafe, or would get a wrong result. *Decided 2026-12-19.*

Import of any kind is left out on purpose: recipes are typed. No paid feature is in the first release. *Decided 2026-12-19.*

What each step contains is below. *Decided 2026-12-19, with sections, scaling, what a line reads, the question asked on adding a recipe, the review before list lines are written and help identifying items added 2026-12-20. The reasons are below.*

1. **Install.** Docker Compose, from the README. The first person to open the installation sets it up. They become the ricette admin, who runs the installation, and the household admin of the first household.
2. **Accounts and members.** Sign in with email and password. Every account in a household is a member. A member's role is household admin, User or Viewer; the last two names are placeholders. The household admin creates a member's account, or the app emails an invitation where email is set up. A forgotten password is reset by the household admin, by email, or by a command on the server.
3. **Recipes.** Typed or pasted: a title, ingredient lines and a method are enough. Drinks are recipes like any other. The app labels what it can read in each line, and the cook can correct a line by picking words. It reads what changes the shopping list: amounts, sizes, and words such as frozen or boneless. It also labels preparations such as chopped. One picture per recipe. Yield, times, author and source. Named sections. Scaling by a multiplier. Tags, in a tree, with a starting set. One search box over titles, ingredient text and tags.
4. **The plan.** A week starting yesterday and a rolling list of days. An entry is a recipe or a line of text, with servings or a multiplier, on a day, optionally in a meal, with several dishes to a meal. Add from a day or from the recipe; move, copy, note, undo. Adding a recipe asks whether to add it to the shopping list.
5. **The shopping list.** One list covering the days the cook picks. It adds up what the entries added to it need, follows the plan, and keeps what the cook changed by hand. Where a recipe's lines have no item marked, the cook is helped to identify them or to confirm the app's choices, and can leave them as text. Lines typed by hand. Before the plan's lines are written to the list, the cook can review them, or not. Seen by category or by recipe. A ticked line leaves at once, with an undo and a row of recently bought lines. An open list refreshes itself every few seconds. Copy as text and print.
6. **Export.** One archive: recipes as JSON-LD, the rest as JSON, pictures as image files.

## Decisions that shape the model

### Names

*Decided 2026-12-20.*

- The picture behind the names is the household's kitchen. The names as a whole are not approved yet. These are.
- A **household** has **members**. A member is an account. What a member may do is a role, held apart from membership.
- The roles are **household admin**, **User** and **Viewer**. User and Viewer are placeholders.
- The person who runs the installation is the **ricette admin**.
- The running copy has no name of its own on screen: it is "ricette". "Server" is used only for the machine, in the install guide.
- A named block of a recipe is a **section**. It can be a thing (the crust) or a phase (the marinade, the cooking, the assembly).
- What a recipe line names is an **ingredient**, and the line is an **ingredient line**. "Food" is not used on screen.
- An **item** is a thing a household buys or uses: butter, skewers. In a recipe it is an ingredient. What is on a shopping list is usually an item; a line the cook typed can stay as plain words. An item has a type: an ingredient is eaten; a supply is used up and not eaten (skewers, baking paper). Equipment and tools can be further types later.
- An **aisle** is a real aisle of a shop ("1A"). Shops and their aisles are in the Later table. Items have an order and a group within an aisle. The list's built-in groups (produce, dairy) are called categories here, as a working name.
- A recipe has four times: prep, cook, waiting and total.

### When data is missing

*Decided 2026-12-20.*

- ricette has one signal, the same on every screen, for "this isn't right": the action just taken needed data, and there is none. Scaling a line whose amount couldn't be read shows it. The signal reports what was skipped. It does not ask for anything, and the action still finishes.
- As the second principle says, the fix is easy from where the signal is shown.
- A blank left on purpose never shows it. A line that says only "salt" has no amount because the cook gave none, and nothing is wrong.
- What the signal looks like and what it is called are for the design.

### Ingredient lines

*Decided 2026-12-19. What a line can say was worked through with the owner on 2026-12-20 and is written up here for review. A line marked Proposed is not in the owner's words.*

- A line is the text the cook typed. Every line is valid as typed, and it is always shown in the cook's own words and word order.
- Data is added on top of that text, and none of it is required. Something is stored only where a feature works something out from it; the one exception is the preparation, below. What the cook sees and handles on screen is a separate question and belongs to the line editor's design.
- A line can say:
  - **Amounts**, one or more. An amount is a number or words ("a little"). It can have an upper end, a unit, the size of each one ("about 6 oz each", "(15 oz) can") and how it was measured ("packed"). A further amount says the first again another way ("(227g)") or adds to it ("plus 2 tablespoons"). An amount can be counted in another item: "juice of 1 lemon" is an amount of lemon juice, counted in lemons. "To taste" is not an amount; it is an instruction and stays in the cook's text.
  - **Ingredients**, one or more ("salt and pepper"). The ingredient is the most specific item ricette knows, and the words that make it specific belong to it: "unsalted butter" is one ingredient, and so is "120-proof rum".
  - A **preparation**: what the cook does to it, or how it should be when used ("chopped", "softened", "at room temperature"). It is kept as data, and from the first release it is read, stored and shown as a label the cook can correct. *Decided 2026-12-20.* Like every label, it is shown as tentative until confirmed and never asks for the cook's attention. *Proposed:* preparations later feed a prep list and a list of what to start ahead.
  - Words that change what is bought (frozen, boneless, unsalted; toasted, as in toasted almonds) belong to the item. Any word that is none of the things in this list (good-quality, ripe, to taste) stays as the cook's text and is never data. *Decided 2026-12-20.*
  - **Substitutes**: another ingredient the line names, with its own amount where the line gives one. See [Substitutes](#substitutes).
  - **Use**: what it is for (garnish, for serving, for frying).
  - Whether it is **optional**.
  - *Proposed:* a pointer to another recipe ("recipe follows").
- Joining words carry no data of their own: "preferably", "such as", "or", "from", "and". They show how the other words relate.
- "Divided" means the line is used in more than one place. The line stays as typed and the shopping list sees one amount; a step can show its share.
- A heading typed among the lines ("For the sauce:") is a section, not a line.
- Data the app worked out and nobody has confirmed is **tentative**, and is shown differently from confirmed data. Every feature uses tentative data just as it uses confirmed data.
- The app tries to read a line when it is typed, and again whenever it learns something new. It never blocks a save.
- Editing is by picking: select one or more words and choose what they are, or move a label from one kind to another. Colour is never the only sign of a label's kind, and every action works without dragging.
- A feature that needs data a line lacks says so where the cook is, and the line can be fixed there.
- *Decided 2026-12-20.* The first release reads and stores anything that changes the shopping list. That includes the amount with its unit, an amount added to it, an amount said again another way ("1 cup (227g)"), a range, the size of each one or of the pack ("15 oz can"), the ingredient, and the words that change what is bought (frozen; boneless, skinless chicken breast). Which other parts of a line change shopping is for the design. The first release also reads and stores preparations.

*Measured 2026-12-19:* simple built-in rules found an amount in 96% and a unit in 90% of the owner's 15,278 real lines, and were right in every part on about nine sampled lines in ten. The errors were small: one label on the wrong word. The findings are in `docs/proposals/002-ingredient-matching-spike.md`.

*Tested 2026-12-20:* 36 hard lines were stored in an earlier form of this and scaled, shopped for, checked for allergens and matched against a pantry. What worked, what gave wrong answers and how long it took are in `docs/proposals/005-ingredient-lines-items-and-substitutes.md`.

### Items

*Decided 2026-12-19.*

- The first time the app sees an ingredient it has no item for, it makes a **provisional** item, so the same ingredient in two recipes can be added up on the shopping list.
- A provisional item is kept out of the items list and out of suggestions. It becomes a real item when someone confirms it, is folded into a real item by an alias, and goes away when nothing uses it.
- Items form one tree. An item may sit under a more general one: "rum" over "aged rum" over a named bottle. *Decided 2026-12-19, as a starting point.*
- Each item is marked as a general item, a variety or cut with a name of its own (chicken thigh, cherry tomato), or a branded product. Branded products stay out of the items list and out of suggestions unless asked for. When a line names an unknown brand of a known item, the app can place it under that item by itself. *Decided 2026-12-19, as a starting point.*
- For items that are nearly the same (chicken, quartered chicken, chicken thigh, boneless skinless chicken thigh), a direction has been taken and not yet designed. *Decided 2026-12-19 as the direction only. The design, which may prove or replace it, is the backlog item "Similar foods and the forms a food is sold in", which keeps its first title.* The direction:
  - An item carries the forms it is sold in, drawn from one shared list of form words: chicken whole, quartered, or boneless and skinless; tomatoes fresh, canned whole or canned diced; beans dried or canned. A form is not an item of its own.
  - A form can carry what differs when the item is bought that way: the category, since forms of one item are sold in different parts of a shop; a usual pack size; and how it converts to the item's other forms.
  - On a line, the app matches the most specific item it knows. A word that names one of that item's forms is read as the form. A word for what the cook does, or for how it should be when used, is a preparation, unless it changes what is bought (toasted, as in toasted almonds), when it belongs to the item. Every other word stays in the cook's text. No combination of words ever creates an item.
  - Items near each other in the tree, and forms of one item, are mostly interchangeable in cooking. The tree is used for that nearness: in search, on the shopping list, and later for the pantry and for [substitutes](#substitutes).
  - The shopping list adds lines up only when the item and the form are the same, and shows the rest side by side.
- An item has aliases. When a typed name is close to an item the household already has, the app suggests that item, and the answer is remembered as an alias. The suggestion can be ignored, and the line is saved as typed either way. The aim is an items list with no junk in it.
- *Decided 2026-12-20.* Things that are bought and used up but not eaten (skewers, baking paper) are items too, of the type supply. They go on a shopping list like any ingredient.

### Substitutes

*Decided 2026-12-20. Nothing here is in the first release. The model is designed for it.*

- A substitute is something that can stand in for an ingredient. There are three kinds:
  - **By the tree.** A brand stands in for its item. One kind stands in for another where their parent says so. Nothing is stored for these but the tree.
  - **Universal.** A rule kept on an item, which holds in every recipe that uses the item. It also holds for the items under it: a rule on butter works for unsalted butter. *Proposed:* the nearest rule comes first.
  - **Recipe-specific.** A rule that holds in one recipe, from the recipe's own words ("butter or margarine"). It is kept on the ingredient line that names it.
- A universal and a recipe-specific substitute are the same kind of record: for this much of an item, use these items in these amounts, with a note ("leave out other salt"). Two things together can stand in for one (milk and lemon juice for buttermilk). *The shape is the one tested in proposal 005; the design may change it.*
- The tree runs one way by itself: a more specific item covers a line that asks for a general one. Unsalted butter is butter.
- Each parent item says whether the kinds under it stand in for each other. The starter data sets this parent by parent (butter yes, flour no). A parent a household makes itself starts as yes.
- A general item in the house ("butter") covers a line that asks for a specific kind only where the parent says its kinds stand in.
- A substitute by the tree reaches up as far as every parent on the way says yes, and stops at the first that says no. A rule runs one step: its ingredients can be met by the tree or by the item they come from (a lemon for lemon juice), never by another rule.
- Nothing worked out from these is stored. What the things in the house can stand for is worked out when it is asked.
- Evidence is used only to suggest a rule. A substitute seen on recipe lines, or picked by the cook more than once, can be offered for saving to the item. It is never made universal without the cook saying so.
- The cook's choice of substitute is kept on the plan entry. See [The meal plan](#the-meal-plan).

### Units

*Decided 2026-12-19.*

- Units are built into the app, with their names, plurals and short forms taken from the Unicode locale data.
- A household can add a one-off unit of its own, and doing so is quick.
- Shown text uses the official short form, with a small list of corrections where that isn't what cooks write. Reading is generous: the app recognises many spellings of each unit.
- All unit conversion is free.

### Starter data

*Decided 2026-12-19.*

- ricette ships a starter set of items with aliases.
- It is the project's own list, built from the owner's real ingredient lines, the US Department of Agriculture's public-domain food data and items drafted with AI, each checked before it ships.
- *Decided 2026-12-20.* The brands are those of the United States only. They are kept as a set apart from the general items, and a household can switch the set off, so another country's set can be added later without touching the items. The owner refreshes the set at releases.
- The set holds 5,000 to 10,000 items, with some national brands. Each item has the names it goes by, a parent where it has one, and a category. The owner's lines hold about 3,900 distinct ingredients, more than half seen once, and most of the rare ones are a common ingredient with a brand or variety in front, so the other names and parents matter as much as the count.

### Households and recipes

*Decided 2026-12-19.*

- There is one level: the household. It owns its recipes, items, plan and list, and no other household can see them. An installation holds some number of households.
- A recipe belongs to the household. The member who typed it is recorded, for "added by" only.
- There are no private recipes inside a household.

### Recipes

*Decided 2026-12-19.*

**The recipe standard**

- A recipe's fields follow the schema.org Recipe standard, with the same names and meanings where the standard has one. Storage is ricette's own tables, not JSON-LD documents.
- Any recipe can be written out as JSON-LD. What the standard cannot hold travels as clearly marked additions. An export always includes the plain ingredient list, so other tools can read it.
- A recipe has a yield, an author and a source.
- Tools and equipment are left for later. When they come, a tool named in a step is labelled in place, the way an ingredient is, with no separate list to keep. A tool can then be an item of its own type.

**Sections**

- A recipe is made of one or more sections. A section has an optional name, its own ingredient lines, its own method as one or more steps, and optionally a picture, times and a note. Every ingredient line still belongs to the recipe, so nothing that lists a recipe's ingredients needs to know about sections.
- A plain recipe is one unnamed section, and its editor is no more than an ingredient box and a method box. Sections must never make the plain recipe harder to write.
- Pictures are part of the product from the first release, which stores one picture per recipe. The model is designed for the full set: pictures on recipes, sections and steps, and more than one of each. Install includes a place for files, and the export holds the files as well as the data.
- The shapes a recipe can take, and the example recipes that show them, are in `docs/proposals/003-recipe-shapes-to-demonstrate.md`.
- *Decided 2026-12-20.* The first release builds sections as blocks. "Add a section" makes a named block that holds its own ingredient lines and its own steps together. A section can be renamed, moved and removed, and a line or a step can be moved from one section to another. A heading typed or pasted as a line ("For the frosting:") is offered as a new section. A recipe with one section shows none of this.
- Left for later: a section's own picture, times and note on screen, scaling one section apart from the rest, and using a section in another recipe.
- *Decided 2026-12-20.* For now a recipe's total time is what the cook typed or the import brought, and is not added up from sections. That is open again when sections have times.

**Scaling**

*Decided 2026-12-20.*

- A recipe can always be scaled by a multiplier: half, double or any number. Where the recipe's yield has a number in it (4 servings, 24 cookies), the cook can type the number wanted and the app works out the multiplier.
- *Decided 2026-12-20.* The first release scales on the recipe's page as well as through a plan entry's servings.
- A recipe with no number in its yield is treated as one batch. A plan entry for such a recipe carries the multiplier in place of servings.
- *Decided 2026-12-20.* One batch is never shown as "serves 1". The multiplier is not shown until the cook changes it.
- A line with no amount ("salt and pepper") is shown as typed at every scale, with no mark. It goes on the shopping list once, with no amount.
- *Decided 2026-12-20.* A line whose amount the app could not read ("a couple handfuls spinach") is shown as typed and, when the recipe is scaled, carries the signal described under [When data is missing](#when-data-is-missing).
- A scaled amount is the true figure, written as a kitchen fraction: half of one egg is ½ egg. Where a smaller unit gives a neat figure the app steps down, so ⅛ cup is shown as 2 tbsp. The app does not round the recipe. The line as typed stays one tap away.
- *Decided 2026-12-20.* Every amount on a line scales together: "1 cup (227g)" doubled is 2 cups and 454 g. Words do not scale. The size of each one does not scale: "2 (15 oz) cans" doubled is 4 cans of 15 oz.
- *Decided 2026-12-20.* The cook can mark one amount "keep as written", so scaling leaves it alone ("1 bay leaf"). The model holds the mark from the start. The control to set it comes after the first release.

**Times**

- *Decided 2026-12-20.* A recipe may have four times, none required: prep, cook, waiting and total. Waiting is time when nothing needs doing, before the cooking or during it: marinating overnight, soaking, proving, resting.
- Times are typed the way people write them. Total is what the cook typed. Waiting is shown beside the total.
- Time values that arrive from an import are kept as they came.

**Tags**

- Cuisine, course (the standard calls it category), keywords and diet are all tags. Tags form a tree, like items. A tag needs no parent. A tag, or a parent, can carry a colour or an icon.
- ricette ships with a starting tree of tags. A few of its roots are known to the app (cuisine, course, diet), which is how an export knows which of the standard's fields a tag belongs in. Other tags export as keywords.
- A diet tag is set by hand. Working a diet out from ingredients would be a separate, later feature.

**Deleting**

- Removing something offers an undo; it does not ask "are you sure?". This holds across the app.
- When a recipe is deleted, its plan entries stay as text entries carrying its title, and what they added to the shopping list is removed. The delete says which days it touches, and its undo puts the recipe, the links and the list lines back.

### The meal plan

*Decided 2026-12-19.*

- A plan entry is a recipe or a line of typed text ("leftovers", "pizza night"). Either kind has a number of servings. *Decided 2026-12-20:* a recipe with no number in its yield carries a multiplier in their place. A text entry adds nothing to the shopping list. An entry can carry a note.
- An entry has a date. For a recipe, the servings set how much it adds to the shopping list. It may also have a meal, from a list the household can change. A meal is not required. ricette ships with starter meals.
- A meal on a day can hold several dishes, in an order the cook sets.
- There is no separate part of the day: the meal is the part of the day. A meal may have a usual time, and an entry may have its own in its place. Both are optional. The first release builds meals without times.
- In the first release a recipe reaches the plan from a day on the plan or from the recipe's own page, and an entry can be moved or copied to another day.
- The first release has two views of the plan: one week starting yesterday, and a rolling list of days. Both are available on every screen. A wide screen opens on the week and a phone opens on the list.
- The model leaves room for an item as an entry, which could go on the shopping list.
- *Decided 2026-12-20, for when substitutes are built.* The plan entry is where the cook's choice of substitute is kept, and nowhere else. The choice can be made on the plan, or on the shopping list, which writes it to the plan entries that needed that line. A recipe opened from the plan shows the substitute in the ingredient's place, with the amount its rule gives, marked as a swap; what the recipe says is one tap away, and the cook can pick a different substitute there quickly. The recipe itself, opened from anywhere else, is as written.
- Later: an entry can be for a period ("this week", "the weekend") in place of a single day, meaning it will be cooked some time in that period. An entry with no day and no period is a wish-list entry. All three are the same kind of entry, so narrowing a period to a day, or sending a meal back to the wish list, is a move. A period entry goes onto the first shopping list that covers any day of its period.
- Also later: copying a week, repeating entries, suggestions, and adding a recipe straight to a shopping list without planning it.

### The shopping list

*Decided 2026-12-19.*

- A line typed onto a list is plain text. It never has to be an item in the model. *Decided 2026-12-20.*
- A list line shows which recipes it is needed for.
- The list can be seen two ways. By category, which is how it opens: a short built-in set (produce, dairy, meat and fish, bakery, tins and dry goods, frozen, drinks, household, other), where each starter item carries its category, a line the app can't place goes under "other", and moving a line is remembered for those words. By recipe: each dish's lines together, each showing that dish's share.
- A ticked line leaves the list at once. An undo is offered for a few seconds. A collapsed row at the foot of the list shows how many lines were bought recently; opening it shows them, and tapping one puts it back.
- There is no "done shopping" step: each tick records when it happened, and that is the record of the trip.
- Two people can use a list at once. A save changes only its own line, so nobody's change is lost. In the first release an open list refreshes itself every few seconds. Later ricette pushes changes to open lists as they happen, and the refresh stays as the fallback where the connection can't be held.
- The first release's list needs a connection to ricette. Later the list works fully with no signal and catches up when the connection returns. The model is built for that from the start: each line records when it last changed and what changed.
- A list can be copied as text and printed.

**What a list covers**

- A shopping list covers the days of the plan that the cook picks, any days and not only a run of them. It adds up what the entries the cook added to it need, and stays linked to them. How an entry the cook said no to is added later is for the design. A day belongs to one list at most.
- *Proposed 2026-12-20, waiting for the owner's answer:* the list is a view of the plan and nothing is copied into it. It is worked out from the entries that are on the list and dated within the next X days, plus the lines typed by hand. The shopper sets X and can change it at any time. What is kept is on the plan entry: whether it is on the list, and what the cook did to its share. A repeating entry is one rule, and only its dates inside the X days count. A day that has passed drops out. The question on adding a recipe is asked whatever its day, and the answer waits until the day comes into view. This would replace "the days the cook picks" and the proposal below that the question is asked only when a list covers that day. It would also change what is said about lines being written to the list, a day belonging to one list, a period entry going onto the first list that covers it, and where a line's changes are kept. The owner asked whether planned meals are moved to a list or the list is purely virtual.
- A list can also be made by hand, with no link to the plan.
- The first release builds one list that follows the plan. Several lists, hand-made lists and grouping by shop come later; the model is designed for them now.

**Following the plan**

- What is on the list changes with its plan entry without asking: changing an entry's date or servings adjusts the list, and removing an entry removes what it added. *Decided 2026-12-20:* adding a recipe to the plan asks whether to add it to the shopping list, and whether to review the list first. The question must be answered, and its defaults do most of the work. Where the recipe's ingredient lines have no item marked, the cook is helped to identify the items or to confirm the provisional choices. This is in the first release: data or free text, at the cook's discretion, is what sets ricette apart. A line can stay as text: identifying is never required, and a line with no item goes on the list as its text. How the question and that help look is not designed yet. *Proposed:* the question does not break the first principle, because it is a choice about what the cook has just done and not a request to look after data. *Proposed, for that design:* only the lines that need it are shown; a line confirmed once is not shown again; the question is asked only when a list already covers that day.
- What the cook does to the list by hand survives those changes. Lines the cook typed are never touched. A removed line stays removed. A ticked line stays ticked, and if the plan later needs more, only the extra shows as still to buy. An amount the cook changed is kept, and the line shows that the plan now differs.

**What a list line shows**

*Decided 2026-12-20.*

- Lines for the same item become one line by themselves.
- A general item and a specific kind of it ("butter" and "unsalted butter") stay two lines, placed next to each other. The cook can replace a list line with anything that stands in for it: a specific kind, a brand or a substitute. Replacing "butter" with the "unsalted butter" already on the list makes them one line.
- A list never changes what a recipe says. Replacing a line with a substitute writes the choice to the plan entries that needed it.
- Where a recipe gives a range, the list adds up and shows the upper end. The line's detail shows the range.
- The list shows the true sum and rounds nothing: "2½ lemons", "½ can (14 oz) coconut milk". Rounding to what is sold comes with purchase sizes and not before.
- In the end the list is worked out from what is in the house, which needs the pantry. Until then the cook has the option to review, or not, what the plan is about to add. No line and no item carries a "don't buy" mark.
- Adding to the list has an optional review step before the lines are written. *Proposed:* in it the cook drops what is already at home, and a line dropped there stays dropped when servings change.

### Export

*Decided 2026-12-19.*

- The household export is one archive, written down and versioned: each recipe as JSON-LD in the recipe standard with ricette's additions, the rest as JSON, and the pictures as ordinary image files. It holds everything the household has, including bought lines and past plan entries, and members without their passwords.
- Nothing more is promised: ricette does not build exports shaped for other apps.
- A copy of the database is the ricette admin's backup. The install guide describes it; the app does not build it.
- A later import and restore read the same archive.

### Roles and accounts

*Decided 2026-12-19.*

- *Decided 2026-12-20.* Every account in a household is a member. Household admin is a role, and a member who holds it administers the household. More than one member can hold it, and giving it is a deliberate act. The other roles are User and Viewer; both names are placeholders. A household always has a household admin: the only one cannot give up the role, be removed or delete their account until another member holds it (D102). If that person is gone for good, the ricette admin names a new one.
- A Viewer can't change the household's shared records: recipes, the plan, lists, settings. That includes ticking the shopping list. A Viewer can still keep what is personal to them.
- Later: things personal to a member, such as their own lists of the household's recipes and their ratings. Every role can keep these. The model allows data that belongs to a member and not to the household.
- Finer-grained permissions are a paid feature.
- A member joins in one of two ways. The household admin creates the account with a first password, which the member must change when they first sign in. Or, on an installation with email set up, the app emails an invitation and the member sets their own password. Email is optional for an installation; ricette works fully without it.
- A forgotten password is reset by the household admin, who sets a new first password; by email, where email is set up; and, for a household admin who is locked out, by a command run on the server.

### Installing

*Decided 2026-12-19.*

- Docker Compose is the one supported way to install: one published file starts ricette and its database and keeps files in a named place. Other ways are left to the community and marked unsupported.
- Upgrading is pulling the new image and restarting. Backup instructions are in the same guide.
- The first person to open a new installation sets it up. They become the ricette admin and the household admin of the first household. The set-up screen works only while the installation has no accounts.
- After set-up nobody can sign up by themselves. The ricette admin creates further households and names their household admins.
- The ricette admin looks after the installation; a household admin looks after a household. The ricette admin does not see inside other households.
- A free installation holds up to five households. Letting people sign up by themselves, and more households, are paid.
- *Decided 2026-12-20.* The first release enforces the limit, so that nothing has to be taken away later. The limit is made awkward to get round, accepting that open code can be changed.
- *Decided 2026-12-20.* No setting lifts the limit. It is held in the database's own rules as well as in the code, and every query that lists or picks households, on a screen or through the API, returns no more than the number the installation is allowed.
- *Decided 2026-12-20.* A household made past the limit by changing the code is kept whole and never served, and the one that drops out is the oldest household.
- *Decided 2026-12-20.* When a licence for more households lapses there is a grace period, with a clear warning of what will happen. After it the limit applies in the same way, until the ricette admin deletes households. The ricette admin can always sign in.

### Finding a recipe

*Decided 2026-12-19.*

- One search box matches titles, the text of ingredient lines and tags. Because the typed line is the record, a recipe can be found by an ingredient whether or not the app understood the line.
- Search ignores accents and capitals and forgives misspellings.
- Tags are built in the first release: tagging a recipe, and narrowing the list by tag.
- The plan uses the same search when the cook adds a recipe to a day.

### Languages

*Decided 2026-12-19.*

- Internationalisation is built in from the start: screen text goes through translation keys, and numbers, dates and unit names follow the locale.
- Reading typed lines is driven by word lists per language from the start, so adding a language does not mean rewriting the matching.
- The first release ships in English, covering American and British words and units. *Decided 2026-12-20:* names that differ between the two must not become two items.
- *Decided 2026-12-20.* An item has one record and carries its names by usage (zucchini, courgette). A household picks its usage, sees that name, and a line typed with either name finds the same item. How a cup, a pint and a word with two meanings ("biscuit") are read belongs to the design item on units.
- A second language, Italian, is carried through the tests only, so the language machinery is proved. It is not offered to users until someone who speaks it has checked it.

## Later

*Decided 2026-12-19, with rows added 2026-12-20,* as the main things the model is designed for; the area sections above name the rest. The rows are not ordered, and none is designed yet. Each says what the model must leave room for.

| Who | What | Why | The model must allow |
|---|---|---|---|
| A household with recipes elsewhere | Import from a web page, a file or another app | Typing is slow | A line that arrives as text only; where a recipe came from; ingredients met for the first time in bulk |
| Two related households | Share a recipe, or a collection of recipes, with another household | Families cook from the same recipes and plan apart | A recipe shown to a household that doesn't own it; collections |
| A cook who makes components | Use one recipe inside another, as an item with a recipe behind it or as a step | Stocks, sauces, doughs and syrups are recipes too | A recipe with a yield; an item that can point to a recipe; a step that can point to a recipe. The app never makes these links by itself. See the design backlog. |
| A cook who wants precise data | What a line can say that does not change shopping, other than preparations, which the first release reads. The design says which parts those are. | Prep lists and later features use it | New data on a line without changing stored lines |
| A cook missing an ingredient | Substitutes, and "what can I make now" | The shop is closed, or out of buttermilk | Substitute rules on items and on lines; a mark on a parent item; a choice kept on a plan entry |
| A cook getting ready | *Proposed 2026-12-20, from the tests:* a prep list and a list of what to start ahead, from a plan | "Softened" and "at room temperature" mean starting early | Preparations kept as data |
| A household | A pantry, in a basic form. The shopping list is then worked out from what is in the house. | To know what is in the house before shopping | An item held by a household, with or without an amount |
| A household that speaks another language | Translation, done by a translation system and not stored per item. Paid if it uses AI or an outside service. | To read recipes and screens in its own language | The language a recipe was written in |
| A self-hoster with an identity provider | Sign-in through OpenID Connect | One sign-in for the whole home server | An account with no password; a link to an outside identity |
| A shopper with no signal | The shopping list works fully offline and catches up afterwards | A home server often can't be reached from a shop | When each line last changed and what changed; merging two people's changes |
| A shopper | A shop's own aisles, in order, with items in order within an aisle; several lists; lists made by hand | Shops are laid out differently | A shop with its aisles in order; where a category or an item sits in them; a list with no link to the plan |
| A shopper | Amounts as bought ("1 bottle", not "3 tbsp"), and rounding up to them | Shops sell packs | Purchase sizes on an item, or on one of its forms if forms are kept |
| A shopper | Suggestions from what was bought before; a note, photo or priority on a line; part-bought; hiding an item until a date; sharing a list outside the household | Everyday list habits | Kept history of bought lines; extra fields on a line |
| A cook who plans loosely | Entries for a period, and a wish list | Not every meal has a night yet | An entry with a day, a period or neither |
| A cook who batch cooks | One cooking that feeds several meals: leftovers, a batch split over days | People cook once and eat twice | An entry that draws on another entry's cooking. Needs its own design. |
| A household | A "cooked" mark and the past plan as a record | To see what was eaten | A record of cooking apart from the plan. Planned never counts as cooked. |
| A household | Who is cooking, who is eating, and meals per member | Not everyone eats every meal | People on an entry |
| A planner | Saved weeks, rotations, repeating meals, copying a week; menus and events | Most weeks resemble another week | An entry that belongs to a series or a group |
| A cook | Reminders to start ahead, following the meal's date | Marinating starts the day before | The waiting time on a recipe; a time on a meal |
| A household | A calendar feed, a share link and a printed plan | To see the plan elsewhere | A secret address per feed |
| A household | Collections of recipes | To keep a shortlist | A named set of recipes. Decided 2026-12-20: a collection is either hand-picked or a saved search. A shared saved search says that recipes matching later are shared too. |
| A household with allergies | Warnings for a member's allergies and dislikes | Safety at the table | Items to avoid per member. The tests in proposal 005 found the answer needs four values: in it; in it but can be left out or swapped; only if a substitute is used; free. Touches health data. |
| A household | Health and nutrition data for a recipe | To know what is in a meal | Nutrition values on an item, per amount; totals worked out for a recipe; what one of an item weighs, by size and by pack (from the tests in proposal 005) |
| A planner | Automatic meal planning that does not use AI | To fill a week quickly | An entry that records it was placed by the app; rules the household sets |
| A business (paid) | Costing and price data | To price a dish | A price on an item, per amount and per shop, with a date |
| A business (paid) | Recipe versioning and a history of who changed what | A kitchen with staff needs to know | Earlier versions of a recipe; who made each change |
| Anyone (paid) | Features that use AI; native apps; connections to third-party apps | They cost money to build or run | A place in the open core where separate closed code attaches; an interface the browser app and a native app can both use |

## Maybe

Ideas the owner has raised and not decided.

- **Data from the community**, such as the aisle order of a particular shop.
- **Credits for contributing**, which pay for a licence.

## Free and paid

*Decided 2026-12-19.*

A feature is paid when it is uniquely useful to a business or an organisation. Three kinds of feature are also paid because they cost money to build or run: everything that uses AI, native apps, and connections to third-party apps. Everything else is free.

- The first release has nothing paid in it.
- Never paid: security, backup, export, accessibility.
- Paid features are closed source. They are kept in separate code from the open core, and the open core is complete without them.
- A self-hosted installation can buy paid features. It shows it has paid with a signed licence file that it checks by itself. No installation is required to contact a central service.

| Free | Paid |
|---|---|
| The built-in reading of ingredient lines | Anything that uses AI |
| All unit conversion | Native apps |
| Sign-in through OpenID Connect | Connections to third-party apps |
| Up to five households on an installation | More than five households |
| Household admins, Users and Viewers | Finer-grained permissions |
| A pantry | People signing up by themselves |
| Health and nutrition data | Costing and price data |
| Automatic meal planning that does not use AI | Recipe versioning and a history of who changed what |

## Test material

*Decided 2026-12-19.* Real recipes are collected to test how lines are read. They are kept outside the published repository and never ship. Before the ingredient design is settled the set needs everyday cooking, lines typed by hand, baking and metric recipes, and one other language, with 300 to 500 lines checked by hand as an answer key.

## What ricette won't do

- Keep a recipe private to one member of a household. *Decided 2026-12-19.*
- Require an ingredient, an amount or a unit on any ingredient line. *Decided 2026-12-19.*
- Group households under an organisation or a shared account. *Decided 2026-12-19.*

## Open questions

Each of these blocks the part of the model or the release it names.

1. How often does the app guess right that an unknown word is a brand, and not a variety? To be measured against hand-checked lines before the ingredient design is settled.
2. What is a licence file tied to, and how is copying made harder? Put off by the owner on 2026-12-19. The proposal on the table has four layers: the paid code and its updates go only to buyers; the file is tied to the installation's identifier and its web address; it expires yearly, with automatic renewal as an option; the licensee's name shows in the ricette admin's screen. A lapsed licence switches paid features off after warnings and a grace period, and never touches the household's data.
3. Has the open core's licence had a legal check? It has not.
4. What are the remaining things called? Decided so far are under [Names](#names). Still to choose, from a range of options and with the kitchen as the picture: the two member roles, where User and Viewer are placeholders; the list's built-in groups, where category is a working name; the second way of grouping recipes besides tags; the plan's words (meal, "this week", the wish list); the signal for missing data; "tentative"; amount or quantity.
5. Three ways of writing a line have no place in the model yet: alternatives that span lines ("either these two or that one"), a divided line that doesn't give its shares, and an amount per person and not per batch. Five answers in the 2026-12-20 tests were wrong and need the design to fix them. They are listed in proposal 005 under "Wrong answers". Because the first release now reads what changes shopping, the design of sizes and of forms (the backlog item "Similar foods and the forms a food is sold in") is needed before the first release's recipes are built.
6. Does the line editor hold up on a real phone? Three throwaway editors kept labels on their words at a few milliseconds a keystroke in a desktop browser. None was tried with a phone's keyboard, its autocorrect, or a screen reader.
7. How is a word that changes what is bought told apart from a preparation? "Toasted" belongs to the item in toasted almonds, and toasting is also something a cook does. The ingredient line's design must say how such a word is read and how the cook corrects it.
