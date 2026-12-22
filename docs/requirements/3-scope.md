# 3. Scope
> The product and every neighbour it deals with, person or system, with what passes between them: the line between what the product decides and what it has to live with. For anyone deciding whether something is the product's job. (req42 3, Scope)

ricette covers one household's path from a recipe to the store: keeping recipes, planning meals from them, and making and using the shopping list. It also keeps what the household has done: its ratings of recipes, what it cooked, what it bought and its past meal plans. Later it also knows what the household has in the house, and it makes and restores a backup of an installation. A household's recipes, meal plan and shopping list are shared by its members.

## Context
| Neighbour | What it gives the product | What the product gives it |
| --- | --- | --- |
| A household member, in a browser on a phone or a computer | Recipes, the meal plan, changes to the shopping list | The same, shared with the rest of the household, and an export of all of it |
| An email service, where the ricette admin has set one up | Delivery of messages | Invitations to join a household, and password resets |
| A web page, or a JSON-LD file or a zip of them; later, what another recipe app exported | A recipe to import | Nothing |
| Later: another household | Recipes it shares | Recipes this household shares |
| Later: a calendar app | Nothing | The meal plan as a feed |
| Later: someone outside the household | Nothing | A shopping list or a plan they have been sent a link to |
| Later: an identity provider | Who is signing in | Nothing |

## Not the product's job
- Exports shaped for other apps. ricette exports in its own documented format.
- Keeping a recipe private to one member of a household.
- Grouping households under an organisation or a shared account.
- Household chores and tasks.
- Splitting or settling shared expenses.
- Keeping devices in step with no ricette server between them.
- Requiring an amount or a unit on an ingredient line. What was typed is enough.
