# 11. Roadmap
> Which features come in what order: Now, Next, Later, Maybe, Never. One line a feature, in the words of the people who use the product, ticked when it ships. For the owner and those users; it may be public. (req42 11)

## Now
- [ ] Install: a ricette admin starts ricette and its database from one published Compose file by following the README, so trying it takes minutes.
- [ ] First set-up: the first person to open a new installation creates their own sign-in and the first household on a screen, so nothing more is typed at a command line.
- [ ] Upgrade: a ricette admin pulls the new image and restarts, and every household keeps its data, so staying current is one step.
- [ ] More households: a ricette admin creates another household and names its household admin, so relatives or friends can share one installation.
- [ ] Sign in: a member signs in with an email address and a password, with the protections a careful web app has, so a household's data stays its own.
- [ ] Adding a member: a household admin adds a member with a first password that the member must change, so a household needs no email service.
- [ ] Invitation by email: where email is set up, a household admin invites a person, who sets their own password, so no password is passed around.
- [ ] Roles: a household admin makes a member an editor, a viewer or another household admin, so each person can do what suits them and no more.
- [ ] Forgotten password: a household admin resets a member's password, email does it where set up, and a locked-out admin uses a command, so nobody is shut out.
- [ ] Leaving: a member deletes their own account, and a person alone in a household deletes the household with it, after being offered the export and typing the household's name.
- [ ] Removing a member: a household admin removes a member, and what that member added stays with the household.
- [ ] Typing a recipe: a member types or pastes a title, ingredient lines and a method and saves, so keeping a recipe takes no form-filling.
- [ ] Importing from a web page: a member gives the address of a recipe on a website and ricette brings it in, so a recipe found online is kept without retyping.
- [ ] Importing from a file: a member brings in recipes from a JSON-LD file, or a zip of them, so a collection kept elsewhere arrives in one step.
- [ ] Imported recipes: an imported recipe keeps its ingredient lines as they came and they are read like typed ones, so it works in the meal plan and the shopping list at once.
- [ ] Reading ingredient lines: ricette marks the amount, unit, item and preparation it finds in each line, as draft, so amounts can be added up without the cook doing anything.
- [ ] Correcting a line: a member puts right what ricette read by picking words in the line, so a wrong reading is fixed where it is seen.
- [ ] Recipe parts: a member names parts of a recipe, such as the crust and the filling, each with its own ingredient lines, so a long recipe reads as it would in a book.
- [ ] Recipe details: a member adds a yield, times, an author and a source, none of them required, so a recipe carries what its writer gave.
- [ ] Recipe picture: a member adds one picture to a recipe, so it can be recognised at a glance.
- [ ] Scaling: a cook changes how much a recipe makes and every numeric amount follows, so half a recipe or a double one needs no arithmetic.
- [ ] Cooking from a recipe: the screen stays awake while a recipe is open, so a cook with busy hands does not have to unlock the phone.
- [ ] Changing and deleting a recipe: a member edits or deletes a recipe and can undo either, so a mistake costs nothing.
- [ ] Tags: a member tags a recipe and narrows the recipes shown by tag, starting from the tags ricette ships with, so recipes can be sorted the household's way.
- [ ] Search: a member finds a recipe by typing part of its title, an ingredient or a tag, misspelt or not, so any recipe is a few keystrokes away.
- [ ] Meal plan week: a meal planner sees the days from yesterday onward, so what is coming is on one screen.
- [ ] Planning a recipe: a meal planner puts a recipe on a day, from the day or from the recipe, with servings and optionally in a meal, so the household knows what it will cook.
- [ ] Planning without a recipe: a meal planner types a line such as "leftovers" on a day, so the meal plan holds every meal and not only those with a recipe.
- [ ] Changing the meal plan: a meal planner moves, copies, annotates or removes what is on a day and can undo it, so a changed week takes seconds.
- [ ] Meals: a household changes the meals a day is divided into, starting from those ricette ships with, so the meal plan matches how it eats.
- [ ] Adding from the meal plan: a member adds a planned recipe to the shopping list, and ricette adds the amounts up. Nothing is added unless a member chooses.
- [ ] Shopping for the coming days: a member says how many days to shop for, sees a summary of what that adds, and accepts it as it is or first removes what the household already has.
- [ ] From meal plan to shopping list: adding a recipe to the meal plan offers to add it to the shopping list, with a review first for whoever wants one, so the two stay in step.
- [ ] Following the meal plan: lines added from a planned recipe stay linked to it, so a change to its date or servings, or its removal, shows on the shopping list. What a member changed by hand is kept.
- [ ] Naming items: where a shopping list line has no item, a member picks one or accepts what ricette suggests, or leaves the line as typed, so the list is right without being a chore.
- [ ] Adding by hand: a member adds an item, or types anything, onto the shopping list with no recipe or meal plan behind it, so the list is useful on its own.
- [ ] Shopping list views: a grocery shopper sees the shopping list by shopping category or by recipe, so it suits the store or the kitchen.
- [ ] Ticking off: a grocery shopper ticks a line and it leaves at once, with an undo and a row of what was just bought, so the list shows only what is left.
- [ ] Shopping together: an open shopping list shows another member's changes within seconds, so two people can shop from it at once.
- [ ] Copy and print: a member copies the shopping list as text or prints it, so it can go where a phone does not.
- [ ] Starter set: ricette ships with items and their aliases, shopping categories, units, tags and meals, so a new household starts with nothing to set up.
- [ ] American and British English: a household picks its usage and sees its own words and units, and either spelling finds the same item.
- [ ] Nudges: where ricette could not work something out, such as the item of an ingredient line, a member is offered a fix that takes one step, and nothing stops working if they ignore it.
- [ ] Help: a member opens help for a feature from where the feature is used, so nobody leaves ricette to learn it.
- [ ] Export: a household admin downloads everything the household has entered as one archive, so its data is never trapped.

## Next
- [ ] Importing from other recipe apps: a member brings in what another recipe app exported, so moving from that app loses nothing.
- [ ] Cooking view: a cook follows a recipe in larger text and ticks ingredients and steps as they are done, so the place is never lost.
- [ ] Shopping list without a connection: a grocery shopper uses the shopping list where the phone cannot reach the installation, so it works inside any store.
- [ ] Backup and restore: the ricette admin makes a backup of the installation and restores it, so a failed machine does not cost a household its recipes.
- [ ] Ratings and history: a member rates a recipe and the household sees what it cooked, bought and planned before, so past meals help choose the next ones.

## Later
- [ ] Undoing a deletion: a deleted account or household can be brought back within a grace period, so a deletion made by mistake is not final.
- [ ] Regular items: a member sets an item to come back onto the shopping list at an interval, so staples are not added by hand every week.
- [ ] In stock: a member marks an item as in stock, so the shopping list leaves out what the household already has.
- [ ] Substitutes: a cook sees what can stand in for a missing ingredient, and which recipes can be made now, so a missing item does not stop a meal.
- [ ] Collections: a member keeps named sets of recipes, picked by hand or as a saved search, so finding a recipe is quick.
- [ ] Sharing between households: a household shares a recipe or a collection with another household, so relatives and friends pass recipes on.
- [ ] Recipes inside recipes: a cook uses one recipe as an ingredient of another, so a sauce or a dough is written once.
- [ ] Stores: a grocery shopper puts shopping categories in the order of each store, keeps several shopping lists and makes one by hand, so the list matches the walk.
- [ ] Amounts as bought: the shopping list shows what to buy as it is sold, such as one bottle, so the shopper does not convert spoonfuls.
- [ ] Batch cooking and leftovers: a meal planner spreads one cooking over several meals, so the meal plan and the shopping list match what is really cooked.
- [ ] Repeating meal plans: a meal planner saves a week, repeats meals and copies a week, so planning does not start from nothing.
- [ ] Getting ready: a cook gets a list of what to prepare and what to start ahead, with reminders, so nothing is forgotten the day before.
- [ ] Who is eating: a meal planner records who cooks and who eats each meal, so amounts fit the people at the table.
- [ ] Allergies and dislikes: a household is warned when a recipe holds something a member cannot or will not eat, so nobody is served it by mistake.
- [ ] Nutrition: a member sees nutrition figures for a recipe, so the household can plan to its needs.
- [ ] Other languages: a household uses ricette, its starter set included, in its own language.
- [ ] Sign-in through an identity provider: a ricette admin connects the installation to the sign-in service they already run, so members use one sign-in.
- [ ] Sharing outside the household: a member sends a shopping list or a meal plan by link, to a calendar or to paper, so someone without ricette can use it.
- [ ] Automatic meal planning: a meal planner asks ricette to fill a week from the household's recipes, so a plan takes one step.

## Maybe
- [ ] Shared store data: households share the order of shopping categories in a particular store, so the next household does not set it up.
- [ ] Native apps: a member uses ricette as an app on a phone, so it behaves like the phone's other apps.
- [ ] Suggestions from ricette: a member is offered recipes, meal plans or corrections that ricette worked out, so less is typed and chosen by hand.
- [ ] Costs: a household sees what a recipe or a week costs, so it can plan to a budget.
- [ ] Recipe history: a member sees how a recipe changed and who changed it, so an edit can be undone long after.

## Never
- [ ] A recipe private to one member: everything a household keeps is the household's.
- [ ] Organisations: households are not put under a shared parent.
- [ ] Household chores and tasks: ricette is about food.
- [ ] Splitting or settling shared expenses: ricette is about food.
- [ ] Keeping devices in step with no ricette installation between them: a household's data lives on its installation.
- [ ] Exports shaped for other apps: ricette exports in its own documented format.
- [ ] Requiring an amount or a unit on an ingredient line: what was typed is enough.
