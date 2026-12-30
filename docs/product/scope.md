# Scope
> What is in this release and what is not; every person or system the product deals with, and what passes between them; what the product will never do. For anyone deciding whether something is to be built now, or at all.

Status: accepted

## In this release
A household can keep its recipes, plan its week, make a shopping list and shop from it. This release is for the United States only.

### Running ricette
- F1: Install ricette and create the first household in the browser
- F2: Upgrade to a new version and keep all data
- F3: Back up everything and restore it

### Members
- F4: Sign in with a user name and password; an email address is optional
- F5: Add members, and make each an admin, editor or viewer
- F6: Get back in after forgetting a password
- F7: Leave a household, or remove a member

### Recipes
- F8: Type or paste a recipe
- F9: Import a recipe from its web address
- F10: Import a recipe from the page open in the browser
- F11: Import recipes from a file
- F12: Add a photo, an introduction, servings, a yield, times, an author and a source
- F13: Change or delete a recipe, and restore a deleted one
- F14: Correct what ricette read in an ingredient line
- F15: Search the full text of recipes, misspelled or not, and filter them by an ingredient, a tag or a rating
- F16: Scale a recipe
- F17: Keep the screen on while cooking
- F35: Divide a recipe into named parts, such as crust and filling, each with its own ingredient lines
- F36: Rate a recipe
- F37: Log that a recipe was cooked, and see when it was cooked before
- F38: Tag recipes, with tags in a hierarchy, and choose from the tags a website suggested

### Meal plan
- F18: Plan a recipe for a day, with servings
- F19: Plan an ingredient, such as chicken, another item, or typed text
- F20: Move, copy or remove a plan entry
- F39: Plan something for this week, or another week, without choosing a day

### Shopping list
- F21: Add planned recipes and items, with the amounts added up
- F22: Choose which ingredients of a planned recipe go on the shopping list
- F23: Keep the shopping list in step with changes to the meal plan and its recipes
- F24: Add an item by hand or paste a whole list, and choose the item where ricette doesn't know it
- F25: See the shopping list by shopping category or by recipe
- F26: Tick items, and undo a tick
- F27: Shop at the same time as another member
- F28: Copy the shopping list as text to send to someone

### Items
- F29: Start with 5,000 to 10,000 items in a hierarchy, common US brands among them, each with its aliases, shopping category and forms
- F30: Find, sort, filter, add, change and remove items on their own page, and put one under another
- F31: Merge two items that are the same
- F40: Start with units, packages, shopping categories, preparations and tags
- F41: Start with meal types, such as breakfast, lunch and dinner, and choose one for a plan entry
- F42: Add, change and remove units, packages, forms, preparations, tags, shopping categories and meal types, each on a page of its own

### On every page
- F32: Undo the last change
- F33: Keep working on an open page when the connection drops
- F34: Open help

## Not in this release
The path from recipe to shopping list comes first. The second release follows, then the features under Next. Later and AI come after those, in no set order between them. The goals order what is inside each list.

### Second release
- **Recipes:** choosing between items, as in "chicken or beef"; several photos, and photos of steps; filtering by several ingredients at once, for recipes with them or without them; possible duplicates; a peek at a step's ingredients; ticking ingredient lines and steps; scaling, planning or shopping for one recipe part; export for another recipe app
- **Meal plan:** the day a week starts on; moving or copying a whole meal, and setting its servings; notes
- **Shopping list:** keeping items for later or a special trip; filtering, and ticking all that is shown; printing
- **Items:** merging units, tags and the other lists
- **Members:** passkeys and one-time codes; email invitations; deleting an account; a ricette admin making a member an admin
- **Running ricette:** a settings page; a check for new versions; several households on one installation; installation health, a page that shows what ricette receives from the reverse proxy and what to change

### Next
- Moving from another recipe app with everything built up there
- Cook mode
- A shopping list that opens with no connection

### Later
- **Recipes:** notes; collections; linked recipes, such as the syrup in a cocktail; import from photographs and videos
- **Items:** what is in stock; recipes ready to make; substitutes
- **Meal plan:** batch cooking; nutrition; costs
- **Shopping list:** regular items, such as milk; the order of shopping categories, which differs by store; purchasable units; conversions, such as a cup of flour to ounces; several shopping lists; a wishlist; ordering from a store
- **Sharing:** with another household, or by a link
- **Members:** belonging to several households; rights for each screen; signing in with an outside account
- **On every page:** undo of several steps, and redo
- **With no connection:** recipes and the meal plan
- **Running ricette:** scheduled backups; running under a sub-path of another site, such as example.com/recipes; a hosted ricette; a phone app; access for other programs; other countries and languages

### AI
AI comes after the three next features and is never required: a household's own assistant first, then AI built into ricette.

## Context
| Neighbour | What it gives the product | What the product gives it |
| --- | --- | --- |
| Website with a recipe | The recipe, from its address or the open page | Its address, shown as the source |
| Another recipe app | A file of recipes | Second release: an export |
| Person who sends or is sent a list | A list as text | The shopping list as text |
| Email service, if set up | Nothing | A way back in after a forgotten password; second release: invitations and one-time codes |
| Reverse proxy | The address ricette was reached at | Nothing |

## Not the product's job
- Recording what a person ate, or advising on a diet: ricette knows what a household cooks, not what each person eats.
- Saying that a recipe is safe for an allergy: ricette can misread a recipe, and does not know what is in a package.
- Being a public place for recipes, with followers and strangers' ratings: only members see a household's recipes, unless it shares them.
- Getting past a website that asks for a sign-in or refuses ricette: the website decides which programs may fetch its pages. A member can still import a page open in their own browser.
- Running a restaurant or commercial kitchen: ricette is for households.
- Keeping an installation reachable: the certificate, reverse proxy and backup storage are the ricette admin's.

Any other request joins the Backlog, the list of possible features, unless one of these reasons refuses it. The goals choose from it.

Decisions: D3, D4, D6, D7, D8, D10, D11, D12, D15, D16, D18, D19, D20, D29, D39, D53, D69, D79, D84, D90, D105, D109, D110, D114, D119, D120, D123, D124, D128, D138, D141, D162, D168, D170, D171, D172, D174, D176, D190, D195, D201, D203, D204, D205, D209. Assumed: D9, D43.
