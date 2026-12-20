# Roadmap

What ricette will become. The first release is set out below, with some questions about it still open; the rest is not ordered yet. Design work reads this first: the data model and the shared parts are designed for everything here, and each release builds its own slice.

This is a draft for the owner to approve. It records an interview with the owner, area by area. A line marked **Decided** carries the date it was settled. The [Later](#later) table is decided as the main things the model must leave room for; its order, and the design of each row, are not. What is undecided is under [Maybe](#maybe) and [Open questions](#open-questions) and must not be built on.

## What ricette is for

A household runs its own installation and keeps its recipes there. Members plan meals from those recipes and shop from a list made from the plan. Anyone who can run a container can install it.

## Principles

1. **Using ricette must not feel like work.** Nobody is made to manage data they don't care about. Structure is offered at the moment it pays off, never demanded first. *Decided 2026-12-19.*
2. **What the cook typed is the record.** Data is added on top of the text where the app can work it out. A feature that needs data it doesn't have says what it skipped and makes the fix easy on the spot. *Decided 2026-12-19.*
3. **Design wide, build narrow.** The model is designed for the whole of this document. A release builds only what it ships. *Decided 2026-12-19.*
4. **Narrow but finished.** A release has few features, and each one installs from the README, upgrades without losing data, works on a phone and is accessible. *Decided 2026-12-19.*
5. **Data is never trapped.** Export is in the first release and is never a paid feature. *Decided 2026-12-19.*

## Now: the first release

The first release is for any self-hoster, installing from the README. It is not yet meant for daily use. It shows the product working end to end.

It proves this loop:

1. Install ricette.
2. Create an account and a household. The owner adds members.
3. Add a recipe by typing it.
4. Put recipes on a meal plan.
5. Get a shopping list from the plan.
6. Export the household's data.

Something goes in only if the loop breaks without it. "Break" means a stranger could not finish the loop, would lose data, would be unsafe, or would get a wrong result. *Decided 2026-12-19.*

Import of any kind is left out on purpose: recipes are typed. No paid feature is in the first release. *Decided 2026-12-19.*

What each step contains is below. *Decided 2026-12-19, with parts and scaling added 2026-12-20. The reasons are in the sections that follow.*

1. **Install.** Docker Compose, from the README. The first person to open the installation sets it up and becomes its administrator and the owner of the first household.
2. **Accounts and members.** Sign in with email and password. Three roles: owner, editor, read-only. The owner creates a member's account, or the app emails an invitation where email is set up. A forgotten password is reset by the owner, by email, or by a command on the server.
3. **Recipes.** Typed or pasted: a title, ingredient lines and a method are enough. Drinks are recipes like any other. The app labels what it can read in each line, and the cook can correct a line by picking words. One picture per recipe. Yield, times, author and source. Named parts. Scaling by a multiplier. Tags, in a tree, with a starting set. One search box over titles, ingredient text and tags.
4. **The plan.** A week starting yesterday and a rolling list of days. An entry is a recipe or a line of text, with servings or a multiplier, on a day, optionally in a meal, with several dishes to a meal. Add from a day or from the recipe; move, copy, note, undo.
5. **The shopping list.** One list covering the days the cook picks. It adds up what the entries need, follows the plan, and keeps what the cook changed by hand. Typed items. Seen by section or by recipe. A ticked line leaves at once, with an undo and a row of recently bought items. An open list refreshes itself every few seconds. Copy as text and print.
6. **Export.** One archive: recipes as JSON-LD, the rest as JSON, pictures as image files.

## Decisions that shape the model

### When data is missing

*Decided 2026-12-20.*

- ricette has one signal, the same on every screen, for "this isn't right": the action just taken needed data, and there is none. Scaling a line whose amount couldn't be read shows it.
- As the second principle says, the fix is easy from where the signal is shown.
- A blank left on purpose never shows it. A line that says only "salt" has no amount because the cook gave none, and nothing is wrong.
- What the signal looks like and what it is called are for the design.

### Ingredient lines

*Decided 2026-12-19.*

- A line is the text the cook typed. Every line is valid as typed, and it is always shown in the cook's own words and word order.
- Data is a set of labels on parts of that text: amount, unit, food, note. No label is required. A label for the form a food is sold in is the direction taken for similar foods; see [Foods](#foods).
- More kinds of label come later without changing what is stored: the upper end of a range, a container and its size, an alternative food, and preparation, if the design of forms finds it must be told apart from other details. Unlabelled words are just words.
- A label the app worked out and nobody has confirmed is **tentative**, and is shown differently from a confirmed one.
- The app tries to label a line when it is typed, and again whenever it learns something new. It never blocks a save.
- Editing is by picking: select one or more words and choose what they are, or move a label from one kind to another. Colour is never the only sign of a label's kind, and every action works without dragging.
- A feature that needs data a line lacks says so where the cook is, and the line can be fixed there.

*Measured 2026-12-19:* simple built-in rules found an amount in 96% and a unit in 90% of the owner's 15,278 real lines, and were right in every part on about nine sampled lines in ten. The errors were small: one label on the wrong word. The findings are in `docs/proposals/002-ingredient-matching-spike.md`.

### Foods

*Decided 2026-12-19.*

- The first time the app sees a food it has no record of, it makes a **provisional** food, so the same food in two recipes can be added up on the shopping list.
- A provisional food is kept out of the foods list and out of suggestions. It becomes a real food when someone confirms it, is folded into a real food by an alias, and goes away when nothing uses it.
- Foods form one tree. A food may sit under a more general one: "rum" over "aged rum" over a named bottle. *Decided 2026-12-19, as a starting point.*
- Each food is marked as a general food, a variety or part with a name of its own (chicken thigh, cherry tomato), or a branded product. Branded products stay out of the foods list and out of suggestions unless asked for. When a line names an unknown brand of a known food, the app can place it under that food by itself. *Decided 2026-12-19, as a starting point.*
- For foods that are nearly the same (chicken, quartered chicken, chicken thigh, boneless skinless chicken thigh), a direction has been taken and not yet designed. *Decided 2026-12-19 as the direction only. The design, which may prove or replace it, is the backlog item "Similar foods and the forms a food is sold in".* The direction:
  - A food carries the forms it is sold in, drawn from one shared list of form words: chicken whole, quartered, or boneless and skinless; tomatoes fresh, canned whole or canned diced; beans dried or canned. A form is not a food of its own.
  - A form can carry what differs when the food is bought that way: the shopping section, since forms of one food are sold in different aisles; a usual pack size; and how it converts to the food's other forms.
  - On a line, the app matches the most specific food it knows. A word that names one of that food's forms is labelled as the form. Every other word is kept as a note, in the cook's wording. No combination of words ever creates a food.
  - Foods near each other in the tree, and forms of one food, are mostly interchangeable in cooking. The tree is used for that nearness: in search, on the shopping list, and later for the pantry and for substitutions.
  - The shopping list adds lines up only when the food and the form are the same, and shows the rest side by side.
- A food has aliases. When a typed name is close to a food the household already has, the app suggests that food, and the answer is remembered as an alias. The aim is a foods list with no junk in it.

### Units

*Decided 2026-12-19.*

- Units are built into the app, with their names, plurals and short forms taken from the Unicode locale data.
- A household can add a one-off unit of its own, and doing so is quick.
- Shown text uses the official short form, with a small list of corrections where that isn't what cooks write. Reading is generous: the app recognises many spellings of each unit.
- All unit conversion is free.

### Starter data

*Decided 2026-12-19.*

- ricette ships a starter set of foods with aliases.
- It is the project's own list, built from the owner's real ingredient lines, the US Department of Agriculture's public-domain food data and items drafted with AI, each checked before it ships.
- *Decided 2026-12-20.* The brands are those of the United States only. They are kept as a set apart from the general foods, and a household can switch the set off, so another country's set can be added later without touching the foods. The owner refreshes the set at releases.
- The set holds 5,000 to 10,000 foods, with some national brands. Each food has the names it goes by, a parent where it has one, and a shopping section. The owner's lines hold about 3,900 distinct foods, more than half seen once, and most of the rare ones are a common food with a brand or variety in front, so the other names and parents matter as much as the count.

### Households and recipes

*Decided 2026-12-19.*

- There is one level: the household. It owns its recipes, foods, plan and list, and no other household can see them. An installation holds some number of households.
- A recipe belongs to the household. The member who typed it is recorded, for "added by" only.
- There are no private recipes inside a household.

### Recipes

*Decided 2026-12-19.*

**The recipe standard**

- A recipe's fields follow the schema.org Recipe standard, with the same names and meanings where the standard has one. Storage is ricette's own tables, not JSON-LD documents.
- Any recipe can be written out as JSON-LD. What the standard cannot hold travels as clearly marked additions. An export always includes the plain ingredient list, so other tools can read it.
- A recipe has a yield, an author and a source.
- Tools and equipment are left for later. When they come, a tool named in a step is labelled in place, the way a food is, with no separate list to keep.

**Parts**

- A recipe is made of one or more parts. A part has an optional name, its own ingredient lines, its own method as one or more steps, and optionally a picture, times and a note. Every ingredient line still belongs to the recipe, so nothing that lists a recipe's ingredients needs to know about parts.
- A plain recipe is one unnamed part, and its editor is no more than an ingredient box and a method box. Parts must never make the plain recipe harder to write.
- Pictures are part of the product from the first release, which stores one picture per recipe. The model is designed for the full set: pictures on recipes, parts and steps, and more than one of each. Install includes a place for files, and the export holds the files as well as the data.
- The shapes a recipe can take, and the example recipes that show them, are in `docs/proposals/003-recipe-shapes-to-demonstrate.md`.
- *Decided 2026-12-20.* The first release builds parts as blocks. "Add a part" makes a named block that holds its own ingredient lines and its own steps together. A part can be renamed, moved and removed, and a line or a step can be moved from one part to another. A heading typed or pasted as a line ("For the frosting:") is offered as a new part. A recipe with one part shows none of this.
- Left for later: a part's own picture, times and note on screen, scaling one part apart from the rest, and using a part in another recipe.
- *Decided 2026-12-20.* For now a recipe's total time is what the cook typed or the import brought, and is not added up from parts. That is open again when parts have times.

**Scaling**

*Decided 2026-12-20.*

- A recipe can always be scaled by a multiplier: half, double or any number. Where the recipe's yield has a number in it (4 servings, 24 cookies), the cook can type the number wanted and the app works out the multiplier.
- *Decided 2026-12-20.* The first release scales on the recipe's page as well as through a plan entry's servings.
- A recipe with no number in its yield is treated as one batch. A plan entry for such a recipe carries the multiplier in place of servings.
- *Decided 2026-12-20.* One batch is never shown as "serves 1". The multiplier is not shown until the cook changes it.
- A line with no amount ("salt and pepper") is shown as typed at every scale, with no mark. It goes on the shopping list once, with no amount.
- *Decided 2026-12-20.* A line whose amount the app could not read ("a couple handfuls spinach") is shown as typed and, when the recipe is scaled, carries the signal described under [When data is missing](#when-data-is-missing).
- A scaled amount is the true figure, written as a kitchen fraction: half of one egg is ½ egg. Where a smaller unit gives a neat figure the app steps down, so ⅛ cup is shown as 2 tbsp. The app does not round the recipe. The line as typed stays one tap away. Rounding up what has to be bought whole belongs to the shopping list's design.

**Times**

- A recipe may have five times, none required: time that must pass before the cooking session starts (working name "ahead": marinate overnight, soak, make the day before), prep, cook, passive (waiting inside the session that isn't cooking) and total. Ahead is kept outside total.
- Times are typed the way people write them. Total is what the cook typed; if none, prep, cook and passive are added and shown as approximate.
- Time values that arrive from an import are kept as they came.

**Tags**

- Cuisine, course (the standard calls it category), keywords and diet are all tags. Tags form a tree, like foods. A tag needs no parent. A tag, or a parent, can carry a colour or an icon.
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
- The model leaves room for a food as an entry, which could go on the shopping list.
- Later: an entry can be for a period ("this week", "the weekend") in place of a single day, meaning it will be cooked some time in that period. An entry with no day and no period is a wish-list entry. All three are the same kind of entry, so narrowing a period to a day, or sending a meal back to the wish list, is a move. A period entry goes onto the first shopping list that covers any day of its period.
- Also later: copying a week, repeating entries, suggestions, and adding a recipe straight to a shopping list without planning it.

### The shopping list

*Decided 2026-12-19.*

- An item typed onto a list is plain text. It never has to be a food.
- A list line shows which recipes it is needed for.
- The list can be seen two ways. By section, which is how it opens: a short built-in set (produce, dairy, meat and fish, bakery, tins and dry goods, frozen, drinks, household, other), where each starter food carries its section, a line the app can't place goes under "other", and moving a line is remembered for those words. By recipe: each dish's lines together, each showing that dish's share.
- A ticked line leaves the list at once. An undo is offered for a few seconds. A collapsed row at the foot of the list shows how many items were bought recently; opening it shows them, and tapping one puts it back.
- There is no "done shopping" step: each tick records when it happened, and that is the record of the trip.
- Two people can use a list at once. A save changes only its own line, so nobody's change is lost. In the first release an open list refreshes itself every few seconds. Later the server pushes changes to open lists as they happen, and the refresh stays as the fallback where the connection can't be held.
- The first release's list needs a connection to the server. Later the list works fully with no signal and catches up when the connection returns. The model is built for that from the start: each line records when it last changed and what changed.
- A list can be copied as text and printed.

**What a list covers**

- A shopping list covers the days of the plan that the cook picks, any days and not only a run of them. It adds up what each day's entries need and stays linked to them. A day belongs to one list at most.
- A list can also be made by hand, with no link to the plan.
- The first release builds one list that follows the plan. Several lists, hand-made lists and grouping by shop come later; the model is designed for them now.

**Following the plan**

- When the plan is changed, the list changes with it. Changing an entry's date or servings adjusts the list, and removing an entry removes what it added.
- What the cook does to the list by hand survives those changes. Items the cook typed are never touched. A removed item stays removed. A ticked item stays ticked, and if the plan later needs more, only the extra shows as still to buy. An amount the cook changed is kept, and the line shows that the plan now differs.

### Export

*Decided 2026-12-19.*

- The household export is one archive, written down and versioned: each recipe as JSON-LD in the recipe standard with ricette's additions, the rest as JSON, and the pictures as ordinary image files. It holds everything the household has, including bought items and past plan entries, and members without their passwords.
- Nothing more is promised: ricette does not build exports shaped for other apps.
- A copy of the database is the installer's backup. The install guide describes it; the app does not build it.
- A later import and restore read the same archive.

### Roles and accounts

*Decided 2026-12-19.*

- A household starts with three roles: owner (who administers it), editor and read-only.
- Read-only means the household's shared records can't be changed: recipes, the plan, lists, settings. That includes ticking the shopping list. A read-only member can still keep what is personal to them.
- Later: things personal to a member, such as their own lists of the household's recipes and their ratings. Every role can keep these. The model allows data that belongs to a member and not to the household.
- Finer-grained permissions are a paid feature.
- A member joins in one of two ways. The owner creates the account with a first password, which the member must change when they first sign in. Or, on an installation with email set up, the app emails an invitation and the member sets their own password. Email is optional for an installation; ricette works fully without it.
- A forgotten password is reset by the owner, who sets a new first password; by email, where email is set up; and, for an owner who is locked out, by a command run on the server.

### Installing

*Decided 2026-12-19.*

- Docker Compose is the one supported way to install: one published file starts ricette and its database and keeps files in a named place. Other ways are left to the community and marked unsupported.
- Upgrading is pulling the new image and restarting. Backup instructions are in the same guide.
- The first person to open a new installation sets it up. They become its administrator and the owner of the first household. The set-up screen works only while the installation has no accounts.
- After set-up nobody can sign up by themselves. The administrator creates further households and names their owners.
- The administrator looks after the installation; an owner looks after a household. The administrator does not see inside other households.
- A free installation holds up to five households. Letting people sign up by themselves, and more households, are paid.
- *Decided 2026-12-20.* The first release enforces the limit, so that nothing has to be taken away later. The limit is made awkward to get round, accepting that open code can be changed.
- *Decided 2026-12-20.* No setting lifts the limit. It is held in the database's own rules as well as in the code, and every query that lists or picks households, on a screen or through the API, returns no more than the number the installation is allowed.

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
- The first release ships in English, covering American and British words and units. *Decided 2026-12-20:* names that differ between the two must not become two foods.
- *Decided 2026-12-20.* A food has one record and carries its names by usage (zucchini, courgette). A household picks its usage, sees that name, and a line typed with either name finds the same food. How a cup, a pint and a word with two meanings ("biscuit") are read belongs to the design item on units.
- A second language, Italian, is carried through the tests only, so the language machinery is proved. It is not offered to users until someone who speaks it has checked it.

## Later

*Decided 2026-12-19* as the main things the model is designed for; the area sections above name the rest. The rows are not ordered, and none is designed yet. Each says what the model must leave room for.

| Who | What | Why | The model must allow |
|---|---|---|---|
| A household with recipes elsewhere | Import from a web page, a file or another app | Typing is slow | A line that arrives as text only; where a recipe came from; foods met for the first time in bulk |
| Two related households | Share a recipe, or a collection of recipes, with another household | Families cook from the same recipes and plan apart | A recipe shown to a household that doesn't own it; collections |
| A cook who makes components | Use one recipe inside another, as a food with a recipe behind it or as a step | Stocks, sauces, doughs and syrups are recipes too | A recipe with a yield; a food that can point to a recipe; a step that can point to a recipe. The app never makes these links by itself. See the design backlog. |
| A cook who wants precise data | More kinds of label: ranges, containers, alternatives, and preparation if the design of forms needs it | Scaling and shopping get better as more is known | New label kinds without changing stored lines |
| A household | A pantry, in a basic form | To know what is in the house before shopping | A food held by a household, with or without an amount |
| A household that speaks another language | Translation, done by a translation system and not stored per food. Paid if it uses AI or an outside service. | To read recipes and screens in its own language | The language a recipe was written in |
| A self-hoster with an identity provider | Sign-in through OpenID Connect | One sign-in for the whole home server | An account with no password; a link to an outside identity |
| A shopper with no signal | The shopping list works fully offline and catches up afterwards | A home server often can't be reached from a shop | When each line last changed and what changed; merging two people's changes |
| A household with staples | Foods that are never added to a list ("we always have salt") | Salt and water otherwise land on every list | A mark on a food, per household |
| A shopper | An order of sections per shop; several lists; lists made by hand | Shops are laid out differently | A shop with its own order of sections; a list with no link to the plan |
| A shopper | Amounts as bought ("1 bottle", not "3 tbsp") | Shops sell packs | Pack sizes on a food, or on one of its forms if forms are kept |
| A shopper | Suggestions from what was bought before; a note, photo or priority on a line; part-bought; hiding an item until a date; sharing a list outside the household | Everyday list habits | Kept history of bought lines; extra fields on a line |
| A cook who plans loosely | Entries for a period, and a wish list | Not every meal has a night yet | An entry with a day, a period or neither |
| A cook who batch cooks | One cooking that feeds several meals: leftovers, a batch split over days | People cook once and eat twice | An entry that draws on another entry's cooking. Needs its own design. |
| A household | A "cooked" mark and the past plan as a record | To see what was eaten | A record of cooking apart from the plan. Planned never counts as cooked. |
| A household | Who is cooking, who is eating, and meals per member | Not everyone eats every meal | People on an entry |
| A planner | Saved weeks, rotations, repeating meals, copying a week; menus and events | Most weeks resemble another week | An entry that belongs to a series or a group |
| A cook | Reminders to start ahead, following the meal's date | Marinating starts the day before | The "ahead" time on a recipe; a time on a meal |
| A household | A calendar feed, a share link and a printed plan | To see the plan elsewhere | A secret address per feed |
| A household | Collections of recipes | To keep a shortlist | A named set of recipes. Decided 2026-12-20: a collection is either hand-picked or a saved search. A shared saved search says that recipes matching later are shared too. |
| A household with allergies | Warnings for a member's allergies and dislikes | Safety at the table | Foods to avoid per member. Touches health data. |
| A household | Health and nutrition data for a recipe | To know what is in a meal | Nutrition values on a food, per amount; totals worked out for a recipe |
| A planner | Automatic meal planning that does not use AI | To fill a week quickly | An entry that records it was placed by the app; rules the household sets |
| A business (paid) | Costing and price data | To price a dish | A price on a food, per amount and per shop, with a date |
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
| Three roles: owner, editor, read-only | Finer-grained permissions |
| A pantry | People signing up by themselves |
| Health and nutrition data | Costing and price data |
| Automatic meal planning that does not use AI | Recipe versioning and a history of who changed what |

## Test material

*Decided 2026-12-19.* Real recipes are collected to test how lines are read. They are kept outside the published repository and never ship. Before the ingredient design is settled the set needs everyday cooking, lines typed by hand, baking and metric recipes, and one other language, with 300 to 500 lines checked by hand as an answer key.

## What ricette won't do

- Keep a recipe private to one member of a household. *Decided 2026-12-19.*
- Require a food, an amount or a unit on any ingredient line. *Decided 2026-12-19.*
- Group households under an organisation or a shared account. *Decided 2026-12-19.*

## Open questions

Each of these blocks the part of the model or the release it names.

1. How often does the app guess right that an unknown word is a brand, and not a variety? To be measured against hand-checked lines before the ingredient design is settled.
2. What is a licence file tied to, and how is copying made harder? Put off by the owner on 2026-12-19. The proposal on the table has four layers: the paid code and its updates go only to buyers; the file is tied to the installation's identifier and its web address; it expires yearly, with automatic renewal as an option; the licensee's name shows in the administrator's screen. A lapsed licence switches paid features off after warnings and a grace period, and never touches the household's data.
3. Has the open core's licence had a legal check? It has not.
4. What are things called? Household, installation, owner and administrator are working names, and so are the names of the time fields ("ahead") and of the parts of an ingredient line. The owner wants them chosen together, from a range of options and one guiding picture of the product, after a look at what other recipe apps call the same things.
5. Does a line record that it is optional, not to be bought, or not to be scaled, and how?
6. What happens to a household made past the limit by changing the code? The suggestion on the table: its data is never deleted or changed, and it is not served.
