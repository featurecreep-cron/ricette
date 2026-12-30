# Risks and assumptions
> The risks that could stop or change the plan, worst first, and what has been taken as true without proof as the basis for a decision. For the owner, to decide what to test or settle first.

Status: accepted

## Risks
| ID | Risk | Likelihood | Impact | Response |
| --- | --- | --- | --- | --- |
| R16 | The first release is too large for one person to finish in time for the 2027 goals | High | High | Release the path from recipe to shopping list first, and the rest in later releases |
| R11 | Supporting both plain text and structured data makes every feature more complex | High | High | Prototype the first two features with both kinds of recipe before building more |
| R14 | Importing is blocked by websites or misses ingredients and steps | High | High | Test on websites not used during development, and offer the open browser page or pasted text as other ways in |
| R12 | People use an AI assistant instead of a recipe app | Medium | High | Compare an assistant's shopping lists with ricette's in a trial before building |
| R13 | Another app is the first to offer a shopping list that adds up differently worded ingredient lines without upkeep | Medium | High | Build the path from recipe to shopping list first |
| R4 | Moving from another app takes too much effort | High | Medium | Study real exports from other apps before the data model is final |
| R15 | Keeping the catalog accurate is too much work for one person | Medium | Medium | Add and check the 1,000 most common items before the rest, and track corrections |
| R5 | A hosted ricette exposes or loses a household's data | Low | High | Test household separation and backup restore before opening it |

## Assumptions
| ID | Assumption | If it's wrong | How we'll check |
| --- | --- | --- | --- |
| A9 | Households will use a shopping list made from their recipes | Rethink what ricette is built around | Reviews of similar apps, then the first households |
| A2 | Enough people run their own recipe app for 20 new households to adopt ricette by the end of 2027 | Offer a hosted ricette sooner | Activity in similar projects |
| A6 | People avoid recipe apps because of data entry | Rethink which users come first | Reviews of similar apps, then the first households |
| A10 | Recipes nobody has reviewed still give an accurate shopping list | Leave drafts off the shopping list until confirmed | A trial with new recipes |
| A11 | Recipe amounts are good enough to shop from | Show purchasable units sooner | Reviews of similar apps |
| A13 | People don't mind leaving items they already have off the shopping list | Track what's in stock sooner | Reviews of similar apps |
| A12 | Most recipes are on a web page or can be pasted | Import recipes from photos and videos sooner | Reviews of similar apps |
| A5 | Phones have a connection in the store | Open the shopping list offline sooner | The first households |

Decisions: D10, D20, D38, D45, D54, D109, D114, D177, D197, D198, D199, D201, D202.
