# Design backlog

Questions that need a decision before the work that depends on them. New items start as Proposed. Only the owner marks an item Ready or changes the order. The first Ready item is designed next. Items written before 2026-12-20 say "food" for what is now an item or an ingredient, and "note" for words that are now part of the item, a preparation, or the cook's text.

## How units work
- Status: Proposed
- Kind: design
- Trigger: recipes need ingredient lines, and no unit design is agreed.
- Question: what is a unit, where is each kind kept, and what does an ingredient line store?
- The design must answer:
  - which kinds exist: measures (g, cup), packages (can), pieces (clove), vague amounts (pinch), a household's own, and none ("2 eggs")
  - who can add, rename, hide, merge or delete each kind, and what happens to recipes that use it
  - names, plurals and short forms when members of one household use different languages
  - same word, different size: US and imperial pint, cup and fluid ounce
  - how typed or imported text is matched to a unit, and what happens when nothing matches
  - what converts to what, and what is shown when nothing does
  - what an export holds, so another install can read it
- Proof: run the design against the owner's 15,278 real ingredient lines and report how many it can't hold, with examples.
- Options: at least two worked designs, each shown storing the same ten hard lines.

## Where an install keeps its data
- Status: Proposed
- Kind: design
- Trigger: the code keeps the database and the secret key in Docker volumes. Nothing says how to back up, restore or move an install.
- Question: what does an install store, where, and how is it backed up, restored, moved and upgraded?
- The design must answer:
  - what is stored: the database, the secret key, and later recipe photos and backups
  - where each lives by default, and how the person running the install changes it
  - which user owns the files, and what happens when the host's permissions don't match
  - how to take a backup that is safe while ricette runs. Copying a running database's files is not.
  - how to restore, and how to move to another server
  - what happens on a ricette upgrade, a failed migration and a PostgreSQL major version
  - which hosts are supported: plain Linux, a NAS, Docker Desktop, network drives
- Proof: a Docker test that installs, adds data, backs up, destroys everything, restores and finds the data.
- Options:
  - everything in folders beside compose.yaml: visible, but invites unsafe copies of the live database, and database files are fragile on some NAS and Docker Desktop setups
  - everything in Docker volumes, as today: sturdy, but hidden, and nothing makes backups
  - the database in a Docker volume, with photos, the key and scheduled backups in a visible folder

## One list of boot settings, the same everywhere
- Status: Proposed
- Kind: design
- Trigger: setting up a test database. The password, the database address and the SSL option were heading for three different places.
- Question: which settings does ricette need before it can start, and how are they supplied?
- The owner's direction: settings are the same for a local run, Docker and CI. One list, the same names, read from the environment by the one settings module. A `.env` file at the project root supplies them locally and under Docker Compose, CI sets the same names, and a committed `.env.example` lists them without values. Everything else is set in the app.
- Still to decide: the list itself, whether ricette loads the file or leaves that to the tool that starts it, and what happens when a setting is missing or unknown.

## DATABASE_URL drops its options
- Status: Proposed
- Kind: finding
- Trigger: connecting to a PostgreSQL server that requires SSL. `_database_from_url` in ricette/settings.py reads the host, port, user, password and name, and ignores everything after `?`.
- Question: which connection options may an install set in the address? Someone whose database requires SSL would write `?sslmode=require`, and ricette would drop it without a word.
- Options: honour `sslmode` and the other libpq options and refuse one ricette does not know, or accept a fixed short list. Part of the boot-settings item above.

## Settings that should move into the app
- Status: Proposed
- Kind: design
- Trigger: the owner decided that settings live in the app unless needed at boot. Today registration and the diagnostics page are switched by environment variables.
- Question: who may change an install's settings, and on which screen? No administrator role exists yet.

## One person, several households
- Status: Proposed
- Kind: design
- Trigger: the owner decided that a person can belong to several households, that households on one install are separate, and that the database enforces it. The code allows one household per person and checks the boundary in each endpoint.
- Question: how do membership and the boundary work in the model, and how does a person switch household?

## Deleting an account
- Status: Proposed
- Kind: design
- Trigger: the owner decided that a person can delete their account and that their recipes stay with the household. The password-reset log blocks deleting the people it names.
- Question: what happens to the household they administer, to authorship shown on recipes, and to the log?

## Recipes used inside other recipes
- Status: Proposed
- Kind: design
- Trigger: the roadmap interview, 2026-12-19. Not needed for the first release; the model must leave room for it.
- Question: how does one recipe use another, and how is the used recipe scaled, shopped for and shown?
- What the owner has said:
  - A link is never made by the app by itself.
  - A food may stand for a recipe the household treats as its standard ("pesto" means our pesto recipe). Having several pesto recipes does not change that, and a household may have several pesto foods.
  - There are two uses, and nobody should be forced into one: a food that has a recipe behind it, and a recipe used as a step of another recipe. The second "needs more thought".
- The design must answer:
  - the two uses side by side: what the cook does to set each up, and what each stores
  - for a food with a recipe behind it: buy it or make it, where that choice is made, and how a jar in the pantry covers it
  - for a recipe used as a step: whether it has an amount, how its method appears inside the other recipe's method, and whether it is ever bought
  - scaling through any depth, and what is shown when the used recipe has no yield or its yield can't be compared with the amount asked for
  - what the shopping list adds, and how a cook sees where each line came from
  - a recipe that would contain itself
  - what happens to the users of a recipe when it is deleted or renamed
- Options: at least two worked designs, each shown on the same three cases: a lasagne that uses the household's pesto, a pie whose crust is its own recipe, and a stock that some dishes buy and others make.

## Similar foods and the forms a food is sold in
- Status: Proposed
- Kind: design
- Trigger: the roadmap interview, 2026-12-19. The owner's example: chicken, quartered chicken, chicken thigh, boneless chicken thigh, boneless skinless chicken thigh. Many foods have the same difficulty.
- Question: how does the model hold foods that are nearly the same, so that lines are read, searched and shopped for sensibly without anyone managing a list of combinations?
- What the owner has said:
  - All of these can be bought, so "bought or done in the kitchen" does not separate them.
  - They are mostly interchangeable from a cooking point of view.
  - Form or preparation may be a property of the food that says what can be bought.
  - Different forms of one food can be sold in different aisles.
- The direction taken, to be proved or replaced: the tree holds kinds and parts with names of their own; a food lists the forms it is sold in, drawn from one shared list of form words; any other word on a line is kept as a note.
- The design must answer:
  - how a form is told from a note when a line is read, and what happens when the app is wrong
  - what a form carries: category (written "aisle" before 2026-12-20), pack size, conversion to other forms, and what is shown when a conversion is not known
  - where the line falls between a form and a food with its own name (tomato paste, ground beef, dried herbs), with the rule written down
  - how a household adds a form it buys, and whether that stays with the household
  - what the shopping list shows for two forms of one food, for a line with no form, and how the shopper combines them
  - how nearness is used in search, and later by the pantry and by substitutions
  - how brands fit: a brand of a food, and a brand of one form of a food
  - how forms and their words work in other languages
- Options: at least two worked designs, each shown on the same cases: the chicken example, tomatoes (fresh, canned whole, canned diced, paste), beans (dried, canned), and parsley (fresh, dried).

## The ingredient line, the item and the substitute, as one model
- Status: Proposed
- Kind: design
- Trigger: the roadmap interview, 2026-12-20, and the tests in `docs/proposals/005-ingredient-lines-items-and-substitutes.md`.
- Question: what does the model store for an ingredient line, for an item, and for a substitute, so that scaling, the shopping list, the pantry, allergy checks and nutrition can each ask their question of it?
- What the owner has decided, and what is still proposed, is in the roadmap under "Ingredient lines", "Items", "Substitutes", "The meal plan" and "The shopping list".
- This item takes in "How units work" and "Similar foods and the forms a food is sold in" where they touch the line; those two keep their own questions.
- The design must answer:
  - the tables, with the 36 lines of proposal 005 stored in them
  - parts of one item that can come from the same one (the juice and the zest of a lemon), so the list does not count them twice
  - what a substitute rule's amounts are measured in, so one rule works for a line in cups and a line in grams
  - which substitute is offered first when several apply, and how the cook sees the rest
  - alternatives that span lines, a divided line that gives no shares, and an amount per person
  - a unit that is an item, and a share ("2 parts gin")
  - what is stored for each recipe so that questions asked of a whole household ("can make now", "dairy-free") do not take half a second, and what refreshes it
  - what the first release builds: what the roadmap lists under Ingredient lines
- Proof: the nine activities of proposal 005 run against the design's tables and give the right answer on every one of the 36 lines, with the five wrong answers of that test fixed.

## Tests of the desired state, written ahead
- Status: Proposed
- Kind: idea
- Trigger: the owner, 2026-12-20, after the tests in `docs/proposals/005-ingredient-lines-items-and-substitutes.md`.
- Question: should ricette keep tests of where the product is meant to end up, most of them marked as expected to fail until their feature is in scope?
- What the owner has said: "I'd also consider writing tests if the desired state with many of them marked as expected total until they are in scope." ("Expected total" is read as expected to fail.)
- The design must answer:
  - what the tests are written against before the code exists: the 36 lines of proposal 005 and the answer each activity should give are data, and could be kept as data
  - how a test is marked as not yet in scope, and what takes the mark off
  - what happens when a decision changes and a written-ahead test is now wrong
  - whether they count towards the coverage floor
- Options: the lines and their expected answers kept as a data file that tests read, each activity switched on when it is built; or full tests written now against an interface that does not exist yet.

## How the code is laid out, and what is built or borrowed
- Status: Proposed
- Kind: design
- Trigger: the owner, 2026-12-20. Nothing yet says where code goes or when a shared part is made.
- Question: what are ricette's rules for folders, modules, shared components, and choosing between a standard library and code of its own?
- The owner asked for design guidelines on folder hierarchy, components, reusability, modules, mixins, and standard libraries against what ricette builds itself.
- The design must answer:
  - the folder layout on the server and in the browser app, and what belongs in each
  - when something becomes a shared component, who may change its contract, and where the list of them is kept
  - where mixins and base classes are allowed, and where they are not
  - the test for taking a library against writing the code: what it costs to keep, what it locks in, and who decides
  - how the rules are checked, so they do not depend on being remembered
- These rules belong in `docs/standards.md`, `docs/architecture.md` and `docs/components/`, none of which exists yet.

