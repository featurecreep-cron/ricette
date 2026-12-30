# Data model: all tables at a glance
Status: draft
Features: all

This page shows which tables ricette has and how they relate. It defines none of them: columns and rules are in the document named beside each table. A document without a link is not written yet. Tables that come with a library, such as sessions, are left out.

![The tables of ricette and how they relate](data-model.svg)

## From a recipe line to the shopping list
The numbers are those in the drawing. The example is a recipe for 4 that is planned for 8.

1. **`IngredientLine`** keeps the line as it arrived: "2 cups heavy cream".
2. **`Ingredient`** says which item the line names: heavy cream.
3. **`Amount`** says how much: 2, with the unit cup.
4. **`PlanEntry`** puts the recipe on Tuesday, for 8.
5. **`ListedPlanEntry`** says that a member put this plan entry on the shopping list.
6. When the shopping list is opened, ricette adds up the ingredients of all listed plan entries: 4 cups heavy cream, under Dairy, the shopping category of the item. What a member typed or changed by hand is added, and what was left out or ticked is taken off.

## What holds for all tables
- **Household data carries its household.** Every table with a household's data has a `household` column, and every query is limited to one household.
- **The catalog is shared and read-only.** What ricette ships is in tables whose names begin with `Catalog`. Only a release writes them. A household's row refers to the catalog row and stores only what the household set.
- **The shopping list is worked out, not stored.** Stored is what members did: put on the shopping list, left out, typed, changed or ticked. A change to a recipe or the plan therefore reaches by itself whatever isn't ticked yet.
- **Keys.** Whatever a member can create has a UUID, which the device can assign without a connection. Catalog rows have a permanent UUID. Rows that only the server creates have a sequential number.

## Tables by area

### Accounts and households
| Table | One row is | Defined in |
| --- | --- | --- |
| `User` | A person's account on the installation | Access |
| `Household` | The people who share recipes, a meal plan and a shopping list | Access |
| `Membership` | One user in one household, with a role | Access |
| `Invitation` | An invitation to join a household | Access |
| `RoleNotice` | A message to a member that a ricette admin changed a role | Access |
| `SecurityEvent` | Something that concerns security, such as a sign-in | Access |
| `ProcessedRequest` | A change already carried out, with its answer, so that sending it twice does nothing twice | Saving changes |

### Items and the other lists
| Table | One row is | Defined in |
| --- | --- | --- |
| `Item` | An item the household uses, changed or added | [Items](../design/items.md) |
| `Tag`, `ShoppingCategory`, `MealType` | The same for a tag, a shopping category or a meal type | [Items](../design/items.md) |
| `Unit`, `Form` | The same for a unit such as cup or a package such as can, which share the table `Unit`, or for a form such as frozen | Ingredient lines |
| `ItemName`, and one such table for each list | One name or alias, such as "scallions" | [Items](../design/items.md) |
| `CatalogItem`, `CatalogItemName`, and two such tables for each list | An item, or one of its names, as ricette ships it | [Items](../design/items.md) |
| `ItemForm`, `CatalogItemForm` | One form that one item is sold in, such as frozen for peas. Which form is the default is a value of the item, see open question 2 | Ingredient lines |
| `WordChoice` | A household's correction: these words mean this item, unit or form | Ingredient lines |

### Recipes
| Table | One row is | Defined in |
| --- | --- | --- |
| `Recipe` | A dish or a drink, with its title, servings, times and source | Recipes |
| `RecipePart` | A part of a recipe, such as the crust. A simple recipe has one without a name | Recipes |
| `Step` | One step of the method | Recipes |
| `Photo` | A photo of the dish or of a step | Recipes |
| `RecipeTag` | One tag on one recipe | Recipes |
| Rating | A member's score for a recipe. How this is stored is not designed yet | Recipes |
| Cooking history | One time a recipe was cooked, with its day. How this is stored is not designed yet | Recipes |
| `RecipeOpening` | When a member last opened a recipe. Not settled, see open question 3 | Recipes |
| `IngredientLine` | One line of the ingredients, as it arrived | Ingredient lines |
| `Ingredient` | One item a line names. "Salt and pepper" has two | Ingredient lines |
| `Amount` | One amount in a line, as the recipe wrote it | Ingredient lines |
| `LinePart` | Some words of a line and what they are, such as a unit or a preparation | Ingredient lines |
| `IngredientChoice` | The item a member chose in "chicken or beef", for the recipe or for one plan entry | Ingredient lines |
| `IngredientForm`, `AmountIngredient`, `LinePartIngredient` | A link between an ingredient and a form, an amount or a part of the line | Ingredient lines |

### Meal plan
| Table | One row is | Defined in |
| --- | --- | --- |
| `PlanEntry` | A recipe, an item or a typed text, on a day or only in a week | Shopping list |
| Meal | Tuesday's dinner, with the plan entries in it. Not settled, see open question 1 | Shopping list |

### Shopping list
| Table | One row is | Defined in |
| --- | --- | --- |
| `ListedPlanEntry` | A plan entry that is on the shopping list: the ingredients of its recipe, or its item | Shopping list |
| `LeftOutIngredient` | An ingredient of a listed plan entry that a member did not want on the shopping list | Shopping list |
| `TypedLine` | A line that a member typed or pasted. Its words are stored as an `IngredientLine` | Shopping list |
| `AmountChange` | How much a member raised or lowered an amount on the shopping list | Shopping list |
| `AmountChangeForm`, `AmountChangePart` | A form the changed amount was shown with; a plan entry or ingredient the change was made on | Shopping list |
| `Tick` | One thing that was ticked: an ingredient of one plan entry, a planned item or a typed line, with the item and amount shown then | Shopping list |
| `TickForm` | One form that was shown with what was ticked | Shopping list |
| Kept for later | An ingredient or a planned item that a member keeps on the shopping list after its week, for later or for a special trip. The others leave with their week (assumed). How this is stored is not designed yet | Shopping list |

### Imports
| Table | One row is | Defined in |
| --- | --- | --- |
| `Import` | One file or other source with many recipes | Recipes |
| `ImportResult` | What became of one recipe in it | Recipes |
| `SuggestedTag` | A suggested tag: a word that came with an imported recipe and is not one of the household's tags, kept for a while so that a member can make it one | Recipes |
| `MissingInformation` | One piece of missing information, such as the servings, until a member answers. Not settled, see open question 4 | Recipes |

### Installation
| Table | One row is | Defined in |
| --- | --- | --- |
| `InstallationSettings` | The settings of the installation. There is only one row | Installation |
| `StoredSecret` | A password or key for another service, encrypted | Installation |
| `InstallationAddress`, `TrustedProxy` | An address ricette is reached at; a proxy it trusts | Installation |
| `Job` | Work in the background, such as an import, an export or a backup | Installation |
| `Backup` | One backup of the whole installation | Installation |

## After the first release
Of the tables above, `Invitation`, `RoleNotice`, `IngredientChoice` and Kept for later are for features of the second release. The following are not in the drawing, and each adds tables that refer to the ones above. Other later features are in [Scope](../product/scope.md).
- **Substitutes:** what can stand in for what, such as milk and lemon juice for buttermilk. Their storage is designed now, in Substitutes.
- **Volume to weight** for an item, such as ounces in a cup of flour (Ingredient lines).
- **In stock:** what the household has at home.
- **Several shopping lists.** Until then a household has one, which needs no table of its own (assumed).

## Open questions
1. **Meal:** a meal can have its own servings, and is moved, copied and removed whole. Is it a row of its own, or only the plan entries of one day and meal type? The draft so far has no row for it.
2. **Default form:** an item with forms always has a default. Can that default be the plain item, as for chicken thighs, which are also sold boneless? Assumed so far is that it can, and that it is until a member sets a form.
3. **`RecipeOpening`:** does the app show the recipes a member opened last? If not, this table is left out.
4. **`MissingInformation`:** may ricette keep the text from a web page that an import could not place, until a member answers? Nothing of the page is kept besides the recipe and its address. Assumed so far is that only what is missing is recorded, without any text. If that is not needed either, this table is left out.

Decisions: D45, D66, D77, D87, D98, D100, D123, D124, D138, D158, D162, D163, D168, D172, D183, D203. Assumed: D136, D150, D154, D157.
