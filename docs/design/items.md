# Items: catalog, hierarchy and merging
Status: in review
Features: all

## Summary
ricette ships a read-only catalog of 5,000 to 10,000 items. Each household layers its own changes on top: a different shopping category, a different place in the hierarchy, removed items, merged duplicates, items of its own.

Catalog rows and household rows are in separate tables. A household row is a **sparse override**: it references a catalog row and stores only the values that household set. The two are combined in Python on read, in one package, `recipes/lists`: `Tree` resolves hierarchy and merges, and `resolved()` resolves values. Resolved values and places are never stored.

## Goals and non-goals
**Goals,** with the numbers of the quality requirements (Q) and principles (P)
- A release improves the catalog and never overwrites a household's change (Q8).
- Loading a new catalog takes the same time however many households there are.
- A value set on an item applies to the items below it until one has its own: put cheese in Deli counter, and cheddar follows (P2).
- Merging two duplicates is instant, and can be undone during the **restore period** without losing later edits. The period is 90 days unless the ricette admin sets another, from 7 to 365, and is the same for everything merged or deleted.
- Searching for cheese finds recipes that use any cheese. 19 of 20 searches show their first results within 1 second, with 5,000 recipes and three members at once on 2 cores and 2 GB (Q19).

**Non-goals**
- Multiple parents.
- Item names in several languages within one household.
- Substitutes and stock, which come after the first release, except the choice between two items a recipe names.
- Forms, units and ingredient-line parsing (see Ingredient lines).

## Data model
`CatalogItem` is the catalog and `Item` holds the household rows. `Item` has more columns because it also records what the household did: which values it set, what it merged, and what it removed or deleted. Names have tables of their own, `CatalogItemName` and `ItemName`, because an item has one main name and any number of aliases, and a household changes or hides each by itself. [Data model](../model/data-model.md) shows all tables.

| Table | Column | Definition |
| --- | --- | --- |
| `CatalogItem` | `id` | UUID, assigned in the repository, never reused |
| | `parent`, `shopping_category` | FKs, nullable |
| | `type`, `is_liquid`, `is_brand` | Ingredient or consumable, nullable, ingredient if none is found; nullable, an ounce of it is a fluid ounce; one maker's product, such as a named rum |
| `CatalogItemName` | `id`, `owner`, `word_list` | UUID, never reused; FK to `CatalogItem`; language and country, such as `en-US` |
| | `name`, `plural`, `use` | `use` is `main`, `short` (an abbreviation) or `other` (an alias) |
| | `normalized` | `name` in the singular, without case, accents, spaces and hyphens |
| `Item` | `id`, `household` | UUID, which the client can set; FK to `Household` |
| | `catalog_row` | FK to `CatalogItem`, unique per household. Null for an item the household added |
| | `status` | `draft` until a member changes or accepts the item, then `confirmed`. A draft without `catalog_row` is a **draft item**, a name that means no item yet |
| | `parent`, `parent_set` | FK to `Item`, nullable; boolean |
| | `shopping_category`, `type`, `is_liquid`, `is_brand` | As in the catalog, nullable, each with its own `_set` boolean |
| | `merged_into`, `merged_at`, `merged_by` | FK to `Item`, nullable; time; FK to `Membership` |
| | `removed_at`, `deleted_at` | Times. The household hides this catalog item; soft delete, for items it added |
| | `purge_started_at` | Time. From then on the merge or deletion is final |
| `ItemName` | `id`, `household`, `owner`, `name`, `plural`, `use`, `normalized` | UUID; FK to `Household`; FK to `Item`; the rest as in the catalog |
| | `catalog_name`, `removed_at` | FK to a catalog name that the household changed or hides; time it was hidden |
| | `replaces`, `deleted_at` | FK to `CatalogItem`, nullable, used after a merge (see Purging); soft delete |

- **The `_set` flag** separates "not set" (`false`, inherit) from "deliberately none" (`true` with a null value). A check constraint keeps the value null while the flag is false.
- **All foreign keys between items are `RESTRICT`.** Check constraints stop a row from being its own parent or merge target.
- **Ingredients, plan entries and the rows of the shopping list reference `Item`,** never `CatalogItem`. The household's row is created the first time it uses, changes or removes a catalog item. A row created by use alone is a draft.
- **A partial index on `household`** covers rows where `parent_set` is true, or `removed_at`, `merged_into` or `deleted_at` is not null. These are the rows `Tree` loads.

What else belongs to an item:

| What | Defined in |
| --- | --- |
| Aliases | The names tables above |
| Forms, such as frozen or canned, and the default form | Ingredient lines. Each item has its own list |
| The size of a unit, such as milliliters in a cup | Belongs to the unit, not to the item (Ingredient lines) |
| Volume to weight, such as ounces in a cup of flour | Ingredient lines, after the first release |
| Substitutes | Substitutes, after the first release; their storage is designed now |

### Example
The catalog:

| CatalogItem | Name | `parent` | `shopping_category` |
| --- | --- | --- | --- |
| s1 | cheese | | Dairy |
| s2 | cheddar | s1 | |
| s3 | cream cheese | s1 | |
| s4 | spreads | | Condiments |
| s5 | heavy cream | | Dairy |
| s6 | whipping cream | | Dairy |

One household moved cream cheese to spreads, added pimento cheese, put cheese in Deli counter, and merged whipping cream into heavy cream:

| Item | `catalog_row` | `parent` | `parent_set` | `shopping_category` | `merged_into` | Why the row exists |
| --- | --- | --- | --- | --- | --- | --- |
| i1 | s3 cream cheese | i2 | true | | | Moved |
| i2 | s4 spreads | | false | | | Target of the move |
| i3 | null, pimento cheese | i2 | true | | | Added |
| i4 | s1 cheese | | false | Deli counter | | Category changed |
| i5 | s6 whipping cream | | false | | i6 | Merged |
| i6 | s5 heavy cream | | false | | | Target of the merge |

`shopping_category_set` is true only on i4. Cheddar has no row, because the household hasn't used or changed it. The household sees:

```
cheese            Deli counter   own value on cheese
  cheddar         Deli counter   inherited from cheese
spreads           Condiments     catalog value
  cream cheese    Condiments     inherited from spreads
  pimento cheese  Condiments     inherited from spreads
heavy cream       Dairy          includes every ingredient that says whipping cream
```

### The other lists
Tags, units, forms, shopping categories and meal types have the same four tables and the same rules for names, removing and merging. A unit, like an item, can't be removed while a recipe uses it. Tags, shopping categories and meal types can (for the last two assumed). A form is removed from an item, whose own list it is on (see Ingredient lines). Only tags have a hierarchy, in the same `Tree`, and inherit nothing. Shopping categories and meal types also have a `position`, which a household can set only for meal types; its own categories come last (assumed). In the first release it can't change the size of a catalog unit. Tags, shopping categories and meal types are never drafts.

## How it works

### Item keys and names
Code and the API identify an item by its **key**: the `CatalogItem` ID, or the `Item` ID for an item the household added. Creating the household's row doesn't change the key. A change queued on a phone can arrive after its item was merged, so every key from a request goes through `current(tree, key)`, which follows merges. Only the item to be merged, unmerged or removed is found with `named(tree, key)`, which doesn't.

A text, such as the name in a new ingredient line, is looked up by `normalized` in the main names members gave, then in their aliases, the catalog's main names and its aliases, and the first of these that has it decides (main names before aliases is assumed). A `short` name counts as an alias. Names that a member changed, hid or deleted don't count, nor do those of deleted items; those of removed items do (assumed). If the text leads to no item, or after merges still to several (assumed), the line gets the household's one draft item of that name.

### Reading the hierarchy
1. `catalog_parents()` loads the catalog's parent links once per process and caches them for all households.
2. `Tree(household)` runs two queries: the rows covered by the partial index, and the names with `replaces` set. It overlays them on the cached links. Each request builds it once and discards it.
3. Callers ask `Tree` for item keys and pass the matching rows to the next query. A CI test fails if `parent` or `merged_into` is used outside `recipes/lists`.

| Method | Returns |
| --- | --- |
| `path(key)` | The item and its ancestors, nearest first, removed ones included |
| `above(key)` | The ancestors a member sees: `path` without the item and without removed ones |
| `below(key)` | The item and all its descendants, removed ones included, because other items can stand below them |
| `rows(household, keys)` | A queryset of the household's `Item` rows for those keys, merged rows included |

All recipes that use any cheese:

```python
tree = Tree(household)
cheeses = tree.rows(household, tree.below(cheese_key))
used = Ingredient.objects.filter(item__in=cheeses)
Recipe.objects.filter(pk__in=used.values("line__recipe_part__recipe"))
```

### Resolving a value
`Item.objects.resolved(household)` returns the items the household sees, without merged and removed ones, as Python objects. For each value, the first match wins:
1. the household's value on the item
2. the household's value on the nearest ancestor that has one
3. the catalog's value on the item
4. the catalog's value on the nearest ancestor that has one

A household's value on an ancestor beats the catalog's value on the item itself. The parent and the brand flag are not inherited. A removed shopping category counts as not set, and a merged one as the surviving one. An ingredient's category can differ, as for frozen peas (see Ingredient lines).

`GET /api/items` returns catalog items and the household's own as one list, without draft items. A brand is in it only if it is in a recipe, the meal plan or the shopping list, or a member added or changed it; searching for its name finds it, and a filter shows them all. The items page has search by name, sorting by name, type and category, and filters for these, for everything below an item and for the items the household uses (assumed). Sorting and filtering happen in Python; the full rows of the page shown are then loaded by ID. Removed and merged items are listed separately.

The pick list holds the items of one type, at first ingredients, and leaves out brands until a member asks for them.

### Writing
Editors and household admins can change items (the `change_lists` right). The request's body names the household. Each write is one transaction that starts with `SELECT … FOR NO KEY UPDATE` on the `Household` row, so changes within a household are serialized. A wait of more than two seconds returns 503. `Tree` is built after the lock. Every item the write names becomes `confirmed`.

Edits use an optimistic concurrency check: the request carries what the household had set on the item when the member saw it. If the value is already what the request asks for, there is nothing to do. If it has otherwise changed since, the server returns 409 and saves nothing, and the member chooses again. Changes to different items, or to different values of one item, are all kept. A request without the seen value is saved as sent (see Saving changes).

- **Move.** If the new parent is the item itself or one of its descendants, the move is rejected with 400 `parent_below_item`. Otherwise `parent` and `parent_set` are saved. Moving to the top level sets `parent` to null and `parent_set` to true.
- **Reset.** The value becomes null and its `_set` flag false. For `parent`, the check of a move applies.
- **Rename.** Changing or hiding a catalog name saves an `ItemName` with `catalog_name`. If a new alias is the main name of another item, a draft item included, the client offers to merge the two.
- **Remove.** A catalog item gets `removed_at` and can be restored at any time. An item the household added is soft-deleted. While a recipe uses the item, or one merged into it (assumed), the answer is 409 `item_in_use` with those recipes; the member changes them or merges the item into another. Deleted recipes, the meal plan and the shopping list don't block (assumed). Saving or restoring a recipe brings back the removed or deleted items its ingredients lead to, merges followed (assumed). The item's children keep their `parent` value, but are shown under, and inherit from, the next ancestor that isn't removed, or else at the top level (assumed).
- **Add.** An item needs only a name. Without a parent it starts at the top level with no category. Nothing is inferred from its name, but items with similar names are suggested, also for a draft item. A quiet question that can be ignored may ask for its parent or, where items of its kind often come in several forms, for its form.
- **A name that is taken.** The member is shown the item that has it, and takes that item or adds a second one (assumed). A removed item returns with what the household had set on it (assumed); a draft item is confirmed.

### Merging
A merge works like a soft delete with a redirect: the duplicate is hidden, and its `merged_into` points to the surviving item. Ingredients aren't updated at merge time.

| Moment | Item i5, whipping cream | An ingredient line "1 cup whipping cream" |
| --- | --- | --- |
| Merged | `merged_into` = i6 | `item` = i5 |
| Purged | Deleted; "whipping cream" is an alias of i6 | `item` = i6 |

- **Write.** `POST /api/items/<key>/merge` takes the target's key and the values to take over. A merge that would form a cycle is rejected with 400 `merge_would_form_circle`. Otherwise `merged_into`, `merged_at` and `merged_by` are set, and the values are saved in the same transaction as an ordinary edit of the surviving item.
- **Read.** `Tree` follows redirects to the end, so merging heavy cream into a third item later carries whipping cream along. The duplicate's children appear under the surviving item.
- **Values.** Only the surviving item's values count. Before the merge, the client offers to take over what the duplicate has and the surviving item lacks: shopping category, parent, type, `is_liquid` and default form. The details are assumed: both sides are compared as resolved, but without the default type, and "deliberately none" isn't lacking. Each value is taken over unless the member switches it off. A parent that the check of a move would reject isn't offered. A value that then comes with the parent isn't saved.
- **New lines.** A line saved with a name of the duplicate references the duplicate, also when the name was picked from the list.
- **Undo.** Clearing `merged_into` restores the duplicate with its own values and parent. The lines that reference it follow, also those written since the merge. Names added to the surviving item meanwhile stay with it, and so do their lines. Values taken over stay too, because a member chose them (assumed). A tag, shopping category or meal type chosen since the merge stays with the surviving one (assumed).

### Purging
A daily django-q2 job purges what is older than the restore period: deleted recipes, then merges, then the other deletions. Each of its transactions holds the household's lock. The first sets `purge_started_at`, after which undoing is rejected with 400 `purge_started`. The next repoint foreign keys, found through Django's model metadata, 500 per transaction, and the last deletes the row.

- **Merged items.** Everything that references the row moves to the item in its `merged_into`, even if that was itself merged since, so undoing the later merge stays exact. Where only one row per item is allowed, such as its link to a form, the duplicate's is deleted if both have one. The duplicate's names become aliases.
- **Merged catalog items.** Whipping cream is still in the shared catalog, so deleting i5 alone would bring it back into the list. i6 therefore gets an `ItemName` with the duplicate's main name and s6 in `replaces`, and `Tree` keeps redirecting s6 to i6. If i6 is an item the household added, and is itself deleted and purged, s6 is marked removed.
- **Deleted items.** No ingredient is left by then. Children move to the deleted item's own `parent`. Rows of the shopping list move to the item or unit its name now means, or to a draft of that name. Plan entries keep the name as text. What had a deleted tag or meal type has none afterwards, and a deleted shopping category counts as not set. All this is assumed. Deleted names go after the same period.

### Releases
The catalog is files in the repository, based on USDA FoodData Central. Its brands are major national ones, mostly as examples. Items and units of the United Kingdom and Italy are loaded only by the tests. When a new version starts, the loader runs after the migrations and writes the catalog in one transaction, repeated at the next start if it stops partway.

Loading a catalog only adds items and names and corrects values that a household has not set. It writes to no household row. If the household already has an item of the same name, both stay, and a member can merge them. Until moving, joining and withdrawing items is designed, a CI check refuses a release with a cycle, a changed parent, or a missing row of the last release.

Web and worker processes cache the catalog at first use and never refresh it. A release restarts them. A worker that starts before the loader has finished waits.

## Failures and simultaneous changes

| Situation | Result |
| --- | --- |
| Two members move cheese under spreads and spreads under cheese at the same time | The second waits for the lock and is rejected with 400. This relies on READ COMMITTED, PostgreSQL's default |
| Two members give mint different shopping categories | The second gets 409, and the first category stays until they choose again |
| A member removes whipping cream, or merges it elsewhere, after someone merged it into heavy cream | 409 |
| A member merges an item into one that was just removed | 409, because the duplicate would disappear with it |
| A queued change names an item that was purged meanwhile | 404. A catalog key still works |
| Undoing a merge would form a cycle | The restored item takes the surviving item's parent |
| The purge job stops partway | The redirect stays until the last reference has moved. The next run continues |

## Limits and measurements
Measured on 2026-12-29 with 10,000 catalog items, 500 households and generated data, on Django 6.1 and PostgreSQL 19 with two cores each. The code was a simpler version of `Tree`, without merges, removed items or cycles.

| Operation | Median, 5,000 recipes | Median, 60 recipes |
| --- | --- | --- |
| Recipes below an item | 16 ms | 5 ms |

**Correctness.** Moves, merges, undos, removals, purges and the lookup of names passed a randomized test in memory with 4,400 made-up households, and no choice of a member was lost. It ran on a longer set of rules; cut to this page, it runs again before the build, then in CI. Not covered: what changed since (new lines with a name both merged items have, removing an item in use, values taken over), `resolved()`, plurals and `short` names, repointing anything but ingredients, two writes at once, and PostgreSQL.

**Must be measured before the build:** search and the shopping list with 50 merged items, UUID keys, several requests at once, sorting 10,000 items by inherited category, and memory within 2 GB.

**What would change this design:** Python becoming the bottleneck when many households search at once, or a need to sort by inherited values in the database.

## Alternatives rejected

### Storing household changes
| Option | Why not |
| --- | --- |
| Full copy of the catalog per household | A release rewrites every copy. Improving 500 items took 2.6 s for 301 households, against 5 ms for a shared catalog |
| One table, `household` null for catalog rows | 13 fewer tables. But django-scopes, which restricts every query to one household, drops rows without one, and a release would write to the table that holds household data |

### Storing the hierarchy
The chosen form is an adjacency list. It costs at most 75 lines of our own code instead of a library, and SQL can't sort by inherited values.

| Option | Why not |
| --- | --- |
| Recursive SQL query | Each step has to choose between two tables and follow merges. Not tried |
| Materialized path | Faster: 9 ms against 16. But updating path prefixes left errors in 638 of 1,000 random households after merges |
| Closure table | Fastest: 5 ms. But a release that moved 144 items rewrote 13,643 rows |
| django-treebeard, one tree | Adding a household item writes to a shared catalog row, and the library's queries return every household's items. Not tried |

### Merging
Updating every ingredient at merge time blocks the household's other writes: 1.3 s for 1,188 ingredients and up to 6.6 s for 5,044. Undo then needs a log of every changed row, and wasn't exact after a second merge. Filling in missing values without asking would set values nobody chose. The redirect makes searches slower, 58 ms against 8 ms in a separate trial.

## Open questions
None.

Decisions: D6, D8, D21, D23, D47, D61, D62, D68, D71, D84, D92, D93, D95, D98, D100, D102, D153, D158, D164, D166, D175, D178, D179, D180, D181, D182, D183. Assumed: D152.
