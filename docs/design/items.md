# Items: catalog, hierarchy and merging
Status: in review
Features: all

## Summary
ricette ships a read-only catalog of 5,000 to 10,000 items. Each household layers its own changes on top: a different shopping category, a different place in the hierarchy, removed items, merged duplicates, items of its own.

Catalog rows and household rows are in separate tables. A household row is a **sparse override**: it references a catalog row and stores only the values that household set. Resolved values and places are never stored. The two are combined in Python on read, in one package, `recipes/lists`: `Tree` resolves hierarchy and merges, and `resolved()` resolves values. Loading a new catalog therefore writes to no household row. Tags have tables of the same structure and use the same `Tree`. Units, forms, shopping categories and meal types use the same override scheme without a hierarchy.

## Goals and non-goals
**Goals,** with the numbers of the quality requirements (Q) and principles (P)
- A release improves the catalog and never overwrites a household's change (Q8).
- Loading a new catalog takes the same time however many households there are.
- A value set on an item applies to the items below it until one has its own: put cheese in Deli counter, and cheddar follows (P2).
- Merging two duplicates is instant, and can be undone during the **restore period** without losing later edits. The period is 90 days unless the ricette admin sets another, from 7 to 365, and is the same for everything that can be brought back.
- Searching for cheese finds recipes that use any cheese. 19 of 20 searches show their first results within 1 second, with 5,000 recipes and three members at once on 2 cores and 2 GB (Q19).

**Non-goals**
- Multiple parents. An item has one parent or none.
- Item names in several languages within one household.
- Substitutes, which are covered in Substitutes, and stock. Both come after the first release, except the choice between two items that a recipe names.
- Forms (dried, canned), units and ingredient-line parsing. They are covered in Ingredient lines.

## Data model
`ShippedItem` is the catalog and `Item` holds the household rows. Names are stored the same way, in `ShippedItemName` and `ItemName`.

| Table | Column | Definition |
| --- | --- | --- |
| `ShippedItem` | `id` | UUID, assigned in the repository, never reused |
| | `parent` | FK to `ShippedItem`, nullable |
| | `shopping_category` | FK to `ShippedShoppingCategory`, nullable |
| | `type` | `ingredient`, `consumable` or `tool`, nullable. An item for which none is found, on it or above it, is an `ingredient` |
| | `is_liquid` | Boolean, nullable. An ounce of a liquid is a fluid ounce (see Ingredient lines). An item for which none is found, on it or above it, isn't a liquid. That it is stored this way is assumed |
| | `is_brand`, `retired` | Booleans. One maker's product, such as a named rum; an item that a release withdrew |
| | `replaced_by` | FK to `ShippedItem`, nullable. Set when a release joins two catalog items |
| `ShippedItemName` | `shipped`, `word_list` | FK to `ShippedItem`; the language and country the name belongs to, such as `en-US` |
| | `name`, `plural`, `use` | `use` is `main`, once per item and word list; `short`, an abbreviation such as "tbsp"; or `other`, an alias |
| | `normalized` | `name` without case, accents, spaces and hyphens. B-tree and trigram index |
| `Item` | `id`, `household` | UUID; FK to `Household` |
| | `shipped` | FK to `ShippedItem`, unique per household. Null for an item the household added |
| | `status` | `draft` for a name read from a recipe that is not in the catalog and that nobody has confirmed, otherwise `confirmed`. A catalog item is therefore `confirmed` even where no member chose it, which is wider than the word in Terms. What was read in an ingredient line has a status of its own |
| | `parent`, `parent_set` | FK to `Item`, nullable; boolean |
| | `shopping_category`, `shopping_category_set` | FK to `ShoppingCategory`, nullable; boolean |
| | `type`, `type_set`; `is_liquid`, `is_liquid_set`; `is_brand`, `is_brand_set` | As in the catalog, nullable; booleans |
| | `merged_into`, `merged_at`, `merged_by` | FK to `Item`, nullable; time; FK to `Membership`, null if ricette merged |
| | `removed`, `deleted_at` | The household hides this catalog item; soft delete, for items the household added |
| | `purge_started_at` | Time, nullable. Once it is set, the merge or deletion is final |
| `ItemName` | `id`, `household`, `owner` | UUID; FK to `Household`; FK to `Item` |
| | `name`, `plural`, `use`, `normalized` | As in the catalog |
| | `shipped_name`, `removed` | FK to `ShippedItemName`, nullable, for a catalog name the household changed or hides |
| | `replaces` | FK to `ShippedItem`, nullable, unique per household among names not deleted (see Merging) |
| | `deleted_at` | Soft delete |

- **The `_set` flag** separates "not set" (`false`, inherit) from "deliberately none" (`true` with a null value). A check constraint keeps the value null while the flag is false.
- **All foreign keys between items are `RESTRICT`,** and so are those from household rows to the catalog. A name's key to its item is `CASCADE`. Check constraints stop a row from being its own parent or merge target. `removed` is allowed only when `shipped` is set, and `deleted_at` only when it is null.
- **Ingredients, amounts, plan entries and ticks reference `Item`,** never `ShippedItem`. The household's row is created the first time it uses, changes or removes a catalog item, or moves or merges another item into it.
- **A partial index on `household`** covers rows where `parent_set` or `removed` is true, or `merged_into` or `deleted_at` is not null. These are the rows `Tree` loads. It gets the catalog IDs of parents and merge targets through joins, so those rows need no index entry.
- **A household has one draft for each unknown name.** When it first uses a catalog item whose name a draft has, the draft gets `shipped` and the status `confirmed`, and no second row is made. What was read in the ingredient lines stays a draft. Drafts that aren't merged and that nothing references are deleted daily.
- **Names have no language in a household.** It sees the catalog names of its word list, `en-US` in the first release, and its own. A name can belong to two items; which one a line means is covered in Ingredient lines.

### Example
The catalog:

| ShippedItem | Name | `parent` | `shopping_category` |
| --- | --- | --- | --- |
| s1 | cheese | | Dairy |
| s2 | cheddar | s1 | |
| s3 | cream cheese | s1 | |
| s4 | spreads | | Condiments |
| s5 | green onions | | Produce |
| s6 | scallions | | Produce |

One household moved cream cheese to spreads, added pimento cheese, put cheese in Deli counter, and merged scallions into green onions:

| Item | `shipped` | `parent` | `parent_set` | `shopping_category` | `merged_into` | Why the row exists |
| --- | --- | --- | --- | --- | --- | --- |
| i1 | s3 cream cheese | i2 | true | | | Moved |
| i2 | s4 spreads | | false | | | Target of the move |
| i3 | null, pimento cheese | i2 | true | | | Added |
| i4 | s1 cheese | | false | Deli counter | | Category changed |
| i5 | s6 scallions | | false | | i6 | Merged |
| i6 | s5 green onions | | false | | | Target of the merge |

`shopping_category_set` is true only on i4. The household has no row for cheddar, because it hasn't used or changed it. Every other household still sees the catalog unchanged. This one sees:

```
cheese            Deli counter   own value on cheese
  cheddar         Deli counter   inherited from cheese
spreads           Condiments     catalog value
  cream cheese    Condiments     inherited from spreads
  pimento cheese  Condiments     inherited from spreads
green onions      Produce        includes every ingredient that says scallions
```

### The other lists
Each has the same four tables: `ShippedTag`, `ShippedTagName`, `Tag`, `TagName`, and so on. They have the columns above except `parent`, `shopping_category`, `type`, `is_liquid`, `is_brand` and `status`. The table lists what each adds. An added value is a column in the catalog table, and a column with a `_set` flag in the household's. What follows about names, removing, merging and releases holds for all six lists, and what it says about the hierarchy for tags too.

| List | Adds | Difference |
| --- | --- | --- |
| `Tag` | `parent` | Has the partial index, and `Tree(household, Tag)`. Tags inherit nothing |
| `ShoppingCategory`, `MealType` | `position`, an integer | No hierarchy |
| `Unit`, `Form` | The values in Ingredient lines; `status`, in the household's table only, without a flag | No hierarchy |

### Used from other documents
| Document, not written yet | Names |
| --- | --- |
| Ingredient lines | `Ingredient.item`, `Ingredient.line`, `IngredientLine.recipe_part`; `Amount`; `ItemForm`, the link between an item and a form; `WordChoice`, a household's correction of a word; `default_form`, one more inherited value of `ShippedItem` and `Item` |
| Recipes, Shopping list | `Recipe`, `RecipePart.recipe`, `RecipeTag`; `PlanEntry`, `Tick` |
| Access | `Household`, `Membership`, the `change_lists` right |
| Saving changes | The columns in every household table for who created, changed or deleted a row, and when; the request key; the household's change counter; the client's replacing of an `id` by the key from the answer |
| Installation | `InstallationSettings.restore_days`, the restore period; `InstallationSettings.loaded_release` |

## How it works

### Item keys
Code and the API identify an item by its **key**: the `ShippedItem` ID, or the `Item` ID for an item the household added. Creating the household's row doesn't change the key. Linking a draft or another item of the household to a catalog item does: its key becomes the catalog ID (see Releases).

A change queued on a phone can therefore arrive with an outdated key. Every key from a request goes through one of two functions. Both first look for a household row with that ID, one query, and take the catalog ID from its `shipped`. For a key that leads to no item they return `None`.
- `current(tree, key)` also follows merges. It is used wherever `named` isn't.
- `named(tree, key)` doesn't. It finds the item to be merged, unmerged or removed.

In the lists without a hierarchy, `resolved()` looks up keys in the same two ways.

### Reading the hierarchy
1. `shipped()` loads the catalog's parent links once per process and caches them. All households share them.
2. `Tree(household)` runs two queries: the rows covered by the partial index, and the names with `replaces` set. It overlays them on the cached links. A third query runs only if a release joined another item into a removed one.
3. Callers ask `Tree` for item keys and pass the matching rows to the next query. Each request builds `Tree` once and discards it.

| Method | Returns |
| --- | --- |
| `path(key)` | The item and its ancestors, nearest first, removed ones included |
| `above(key)` | The ancestors a member sees: `path` without the item and without removed ones |
| `below(key)` | The item and all its descendants, removed ones included, because ingredients can still reference them |
| `rows(household, keys)` | A queryset of the household's `Item` rows for those keys, merged rows included |

All recipes that use any cheese. In the example, `cheese_key` is s1, `below` returns s1 and s2, and `rows` returns i4:

```python
from core.recipes.lists.tree import Tree
from core.recipes.models import Ingredient, Recipe

tree = Tree(household)
cheeses = tree.rows(household, tree.below(cheese_key))
used = Ingredient.objects.filter(item__in=cheeses)
recipes = Recipe.objects.filter(pk__in=used.values("line__recipe_part__recipe"))
```

### Resolving a value
`Item.objects.resolved(household)` returns the catalog's items and the household's own as Python objects, not a queryset. Iterating over it leaves out merged and removed items, retired ones the household has no row for, and catalog items without a name in the household's word list. Looking up a key also finds merged and removed items, because ingredients still reference them: a merged item gives the surviving one, a removed item its own values. For each value, the first match wins:
1. the household's value on the item
2. the household's value on the nearest ancestor that has one
3. the catalog's value on the item
4. the catalog's value on the nearest ancestor that has one

A household's value on an ancestor beats the catalog's value on the item itself. If the catalog put cheddar in Dairy explicitly, cheddar would still follow cheese to Deli counter here. `shopping_category`, `type`, `is_liquid` and `default_form` are inherited; the item's parent and its brand flag are not. A value that names a merged shopping category means the surviving one; one that names a removed category counts as not set. Sorting and filtering by a resolved value happen in Python; the full rows of the page shown are then loaded by ID. An ingredient's shopping category can differ from its item's, because frozen peas aren't sold beside fresh ones. Code that needs it calls `category_for`, described in Ingredient lines.

`GET /api/items` returns catalog items and the household's own as one list, sorted, filtered and paged together. It includes brands, can be filtered by `is_brand`, and leaves out drafts. `household` is an optional filter; without it, the list covers every household the member belongs to. Each entry has its key, its household, the resolved values, and `left_out`, true for an item that `Tree.left_out()` returns because a cycle was cut there. The sort orders, the other filters and the page size are settled with the items page. The pick list, offered while a recipe is written, leaves brands out until a member asks for them.

### Writing
Editors and household admins can change items (the `change_lists` right). A catalog ID is the same in every household, so a request with one as its `<key>` names the household with `?household=<id>`, and is rejected with 400 without it. For any other key, the household's row gives it.

| Request | Body | Does |
| --- | --- | --- |
| `POST /api/items` | `household`, `name`, optionally `id` | Add |
| `PATCH /api/items/<key>` | The changed fields; `previous`, the values the member saw | Move, reset, change a value; confirm a draft with `status`; link to a catalog item with `shipped` (see Releases) |
| `DELETE /api/items/<key>`; `POST …/restore` | | Remove; clear `removed` or `deleted_at` |
| `POST /api/items/<key>/merge`; `POST …/unmerge` | `target`, a key; none | Merge; undo the merge |
| `POST /api/items/<key>/names`; `PATCH` and `DELETE …/names/<name key>`; `POST …/names/<name key>/restore` | `name`, `plural`, `use`, with `previous` for `PATCH`; none for the others | Add, rename, delete or hide a name; bring it back. A name's key is its catalog ID if it has one |

Each write is one transaction that starts with `SELECT … FOR NO KEY UPDATE` on the `Household` row, so changes within a household are serialized. A wait of more than two seconds returns 503. `Tree` is built after the lock. Edits use an optimistic concurrency check: the server compares `previous` with the current resolved value. If they differ, it returns 409 and saves nothing. The member sees the current value and can choose again. ricette's own client always sends `previous`; a request from another program without it is saved as sent. Each write also raises the household's change counter, so that open lists reload. A repeated request with the same request key gets the first answer. Both are covered in Saving changes.

- **Move.** The value checked is the parent the member saw, the first of `above(key)` or none. If the new parent is the item itself or one of its descendants, the move is rejected with 400 `parent_below_item`. Otherwise the household's rows for both are created if needed, and `parent` and `parent_set` are saved. Moving to the top level sets `parent` to null and `parent_set` to true.
- **Reset.** Clearing the household's value sets it to null and its `_set` flag to false. The value is then resolved as above. For `parent`, the cycle check of a move applies.
- **Rename.** Changing or hiding a catalog name saves an `ItemName` with `shipped_name`, so a release doesn't bring the old name back. If a new alias is the name of a draft, the draft is merged into the item in the same transaction.
- **Remove.** A catalog item gets `removed` set, because its catalog row is shared and would otherwise reappear. An item the household added is soft-deleted, and purged after the restore period. In both cases its children keep their `parent` value, but are shown under, and inherit from, the next ancestor that isn't removed. With none left, they are shown at the top level.
- **Add.** An item needs only a name. It starts at the top level with no category. Nothing is inferred from its name. Quiet questions that can be ignored may ask what kind of item it is (assumed) and, where items of its kind often come in several forms, such as fresh or dried herbs, which form it is, as described in Ingredient lines. While a member types it, items with similar names are suggested, by trigram similarity on `normalized`. If the name already leads to an item in the list, as its main name or an alias, the request is rejected with 400 `item_exists` and that item's key. Until the purge, the names of a merged item count as names of the surviving one. Otherwise the name of a removed catalog item clears `removed`, and a draft of that name is merged into it. If there is only a draft, it is confirmed. The answer has the item's key, which can then differ from the `id` sent. Before sending further changes, the client replaces the sent `id` in them with the key from the answer, also after `item_exists`.

### Merging
A merge works like a soft delete with a redirect: the duplicate is hidden, and its `merged_into` points to the surviving item. Ingredients aren't updated at merge time.

| Moment | Item i5, scallions | An ingredient line "2 scallions" |
| --- | --- | --- |
| Before | `merged_into` null | `item` = i5 |
| Merged | `merged_into` = i6 | `item` = i5 |
| Purge begun, the merge is final | `purge_started_at` set | `item` = i5, or already i6 |
| Purged | Deleted; "scallions" is an alias of i6, with `replaces` = s6 | `item` = i6 |

- **Write.** A merge that would form a cycle, including one into the item itself or its own descendant, is rejected with 400 `merge_would_form_circle`. Otherwise `merged_into`, `merged_at` and `merged_by` are set.
- **Read.** `Tree` follows redirects to the end, so merging green onions into a third item later carries scallions along. The duplicate's children appear under the surviving item. Only the surviving item's values and parent count. A category that only the duplicate had is not carried over, and is lost at the purge.
- **Undo.** Clearing `merged_into` restores the duplicate with its own values and parent. Its ingredients follow. New lines that say scallions are still matched to i5 by name until the purge, so they return as well (assumed, see open question 4). If ricette had made the merge, the undo also sets a draft to `confirmed`, so the drafts job (see Releases) doesn't repeat it.

### Purging
A daily django-q2 job reads `restore_days` and takes the merges, then the deletions, that are older, so a shorter period also applies to earlier ones. For each row, its first transaction checks that it is still due and sets `purge_started_at`. The following ones change 500 references each, and the last one deletes the row. Each holds the household's lock. A row with `purge_started_at` is always finished, even if the period was lengthened meanwhile. From then on, undoing the merge or restoring the item is rejected with 400 `purge_started`, also after the purge if the key still leads to an item. For a joined item (see Releases), one such row is enough. If there is nothing to undo, the request changes nothing and returns 200. For merges, the job finds the references through Django's model metadata, so a new table can't be missed.

| What references the row | Merged: becomes | Soft-deleted: becomes |
| --- | --- | --- |
| `parent` of other items | The surviving item | The deleted item's own `parent` |
| `merged_into` of other items | The surviving item | Doesn't occur: their merges are older and purged first |
| Ingredients, amounts, ticks | The surviving item | The one item that now has its name, such as one added again since. Otherwise the household's draft of that name, created if there is none. A draft takes the deleted item's `parent` unless it has a place of its own |
| Plan entries | The surviving item or meal type | Null; an entry for an item keeps its name as text |
| Names | The surviving item; a `main` name becomes `other` | Deleted with it |
| `ItemForm`, `WordChoice`; for a tag, `RecipeTag` | The surviving item. Where only one row is allowed and both items have it, the duplicate's is deleted | Deleted with it |
| Values that name it: a shopping category, or a form in `default_form` | The surviving row | Not set |

- **One step.** The surviving item is the one the redirect in force leads to, normally the row's own `merged_into`. References move to it, or to the deleted item's `parent`, even if that was itself merged or removed. If green onions went into onions on day 80, the scallions lines move to green onions on day 90, and undoing the second merge on day 95 brings green onions back with them. An item that would become its own parent, which is possible only after a cycle, gets null.
- **Merged catalog items.** Scallions is still in the shared catalog, so deleting i5 alone would bring it back into the household's list. To prevent that, the name that was its main one gets s6 in `replaces` as it becomes an alias of i6. If the household has no row for that name, one is created from the catalog. `Tree` keeps redirecting s6 to i6. A name that hides a catalog name goes on hiding it. Deleting the alias puts scallions in the list again, and the lines stay with green onions.
- **One redirect.** A catalog item has a household row, or one name that replaces it, or neither, but never both; deleted names don't count. Restoring the alias therefore redirects s6 again only if s6, joined items included, has neither by then. Otherwise `replaces` is cleared, and only the name comes back. Only a release that joins items can leave several redirects for one (see Failures). When the one in force is purged, `replaces` is cleared on the item's other names. If it is a name of a deleted item, s6 is removed at that item's purge: every row of the joined items gets `removed` and the deleted item's `parent`, and loses `merged_into`.

### Releases
The catalog is files in the repository. It is based on USDA FoodData Central, with brands and hierarchy chosen by the project; openfoodfacts.org is only used to check it. A CI test refuses a cycle in it and a retired item that has children. When a new version starts, the loader runs after the migrations. It writes the catalog and `loaded_release` in one transaction and touches no household rows. An item the household never moved takes its new catalog parent; a moved item keeps its place. No catalog row is deleted: a withdrawn item gets `retired`, and only households that have a row for it still see it.

- **Drafts.** A job that the loader starts, and that also runs daily, looks for drafts, neither merged nor deleted, whose name matches exactly one catalog item, and sets their `shipped` and the status `confirmed`. The draft gains the catalog's category, and its parent unless it has a place of its own; what was read in the ingredient lines stays a draft. If the household already has a row for that catalog item, or a name that replaces it, the draft is merged into the item `current()` gives, or left alone if that is removed. The job then deletes the unused drafts. A confirmed item with the same name is left alone, and ricette offers to join the two. If a member accepts, the household's item gets the catalog ID in `shipped` and keeps the values set on it. If the catalog item already has a household row or a name that replaces it, the household's item is merged into the one `current()` gives instead. While that one is removed, ricette doesn't offer to join the two, and a `PATCH` with that `shipped` is rejected with 400.
- **Joined items.** If the release joins two catalog items, `replaced_by` points to the survivor. A household with rows for both sees one item. Unlike a member's merge, it keeps the values the household set on either row. If both rows set the same value, the survivor's counts. If a member had merged one of the two into a third item, both follow that merge. The item is hidden only if the survivor's row is `removed` and the household hasn't kept the other. A new value is saved on the survivor's row; reset, remove, restore and unmerge apply to both rows.
- **Process cache.** Web and worker processes cache the catalog in memory at first use and never refresh it. A release restarts them. A worker that starts before the loader has finished waits until `loaded_release` is its own version.

## Failures and simultaneous changes

| Situation | Result |
| --- | --- |
| Two members move cheese under spreads and spreads under cheese at the same time | The second waits for the lock, sees the first move, and is rejected with 400. This relies on READ COMMITTED, PostgreSQL's default |
| A member moves an item that someone else moved, or whose parent was removed, since the page loaded | 409, because the parent shown has changed. Nothing is saved. The same if the target of a move or merge was removed |
| A member merges or removes scallions after someone else merged them into green onions | 409, and nothing is saved, because `named` and `current` differ. Following the redirect would merge or remove green onions |
| A queued change names an item whose row was purged meanwhile | `None`: 404 if the key is in the URL, 400 if it is in the body. A catalog key still works |
| A release and a household's own move together form a cycle | `Tree` skips one link of the cycle: a catalog link if there is one, otherwise a household link, and the lowest key if several qualify. That item appears at the top level and the items page marks it, so a member can move it. No row is changed |
| A release and a household's merges together form a cycle | All items in the cycle are shown as one, the one with the lowest key |
| A release joins two items that the household merged into different ones | One redirect is in force for both: the `merged_into` of the survivor's row; without one, a name's `replaces`, of two the name with the higher ID; otherwise the other row's `merged_into` |
| Undoing a merge would form a cycle | The restored item takes the surviving item's parent |
| The purge job or the loader stops partway | The redirect stays until the last reference has moved, so both routes lead to the same item, and the next run continues. The loader's transaction rolls back and is repeated at the next start |
| The drafts job stops partway | Each household is one transaction under its lock. Drafts not yet reached stay items of their own until the next run |
| Code reads `parent` or `merged_into` directly | It would silently miss moves and merges. A CI test fails if either column is used outside `recipes/lists` |

## Limits and measurements
Measured on 2026-12-29 with 10,000 catalog items, 500 households and generated data, on Django 6.1 and PostgreSQL 19 with two cores each, one request at a time. The code was a simpler version of `Tree`, without merges, removed items or cycles, and with integer keys.

| Operation | Median, 5,000 recipes | Median, 60 recipes |
| --- | --- | --- |
| Recipes below an item | 16 ms | 5 ms |
| Recipe count for every branch | 236 ms | 5 ms |

- **Correctness.** `Tree`, `named()` and `current()` passed a randomized test against a simple reference implementation: 3,400 households with about 123,500 moves, merges, undos, purges, removals and releases, in memory, without the database. 9,252 of these were purges of merges and 4,583 of deletions, and none changed what a member sees, cycles left aside. Not run: a purge that stops between two batches, the drafts for ingredient lines, and the other tables that reference items. The test stays in CI. `rows()` and tags were run only on the example above, on SQLite. `resolved()`, the purge job with its batches, the drafts job and the loader are not written yet.
- **Must be measured before the build:** search and the shopping list with the current code, 50 merged items and UUID keys; several requests at once; and memory within 2 GB. Sorting 10,000 items by inherited category is measured when the items page is built.
- **What would change this design:** Python becoming the bottleneck when many households search at once, or a need to sort by inherited values in the database. Each row would then also store a list of its ancestors, a variant of the materialized path below. It would be rebuilt from `parent`, which stays the source of truth.

## Alternatives rejected

### Storing household changes
| Option | Why not |
| --- | --- |
| Full copy of the catalog per household | A release rewrites every copy. Improving 500 items took 2.6 s for 301 households, against 5 ms for a shared catalog. The copies took 396 MB |
| Copy the catalog's values into the rows of items a household uses | A release rewrites those rows in every household, about a minute for 300, and must be resumable |
| Copy an item when the household changes it | Simplest to write, but a changed item never receives another improvement |
| One table, `household` null for catalog rows | Needs 13 fewer tables across items, tags, units, forms, categories and meal types. But django-scopes, the library that restricts every query to one household, drops rows without one. We'd write that filter ourselves, and a release would write to the table that holds household data. Not compared in a trial |

### Storing the hierarchy
The chosen form is an adjacency list. Its cost is about 70 lines of our own code for `Tree`, `named()` and `current()` instead of a library, and no sorting or paging by inherited values in SQL. In exchange there is no derived data to go stale, so a bug is fixed in code and never by repairing rows.

| Option | Why not |
| --- | --- |
| Recursive SQL query | Each step has to choose between two tables, follow merges and break cycles. Not tried |
| Materialized path | Faster: 9 ms against 16. But moves, merges and releases must rewrite descendants. Updating path prefixes left errors in 337 of 1,000 random households after releases, and in 638 after merges. Rebuilding from the parents was correct, at 3.1 s per release for 500 households |
| Closure table | Fastest: 5 ms. But a release that moved 144 items rewrote 13,643 rows |
| django-treebeard, one tree | Adding a household item writes to a shared catalog row, and the library's queries return every household's items. Not tried |
| django-treebeard, a catalog tree and a household tree joined by a pointer | After each release, household rows must be repositioned. Skipping that left errors in 293 of 1,000 random households; doing it left none. The trial did not use the library and covered no merges, cycles or timing. Two simultaneous `add_root` calls choose the same path |

### Merging
Updating every ingredient at merge time blocks the household's other writes: 1.3 s for 1,188 ingredients and up to 6.6 s for 5,044. Undo then needs a log of every changed row, and wasn't exact when a release or second merge came in between. The redirect makes searches slower, 58 ms against 8 ms in an earlier, separate trial. Deciding by age alone whether a merge can be undone needs no `purge_started_at`. But if the restore period is lengthened after a purge stopped partway, an undo would leave part of the ingredients behind.

### Inheritance, names and drafts
| Chosen | Rejected | Why not |
| --- | --- | --- |
| Values are inherited on read | Copy a value to the items below when it is set | Changing cheese's category later would leave cheddar where it was |
| One item, names in word lists | One item per language, linked to its translations | Almost every item would need links |
| `word_list` from the first release | Add it when a second language comes | Every existing name would then have to be assigned one |
| A draft becomes the catalog item | It waits for a member | A household that used the name before the release would be worse off than one that uses it after |

## Open questions
1. **Cycle after a release:** is moving the item to the top level and flagging it acceptable? The alternative keeps its old place, at the cost of one more stored value. Assumed so far, not confirmed.
2. **Workers in a separate container:** the Compose file has to stop them before a release's migrations run. Not tried yet.
3. **A value only the duplicate had:** is it right that a merge doesn't carry it over? The alternative fills the surviving item's gaps from the duplicate, and a value then appears on an item where nobody set it. Assumed so far, not confirmed.
4. **Lines added after a merge:** it is decided that undoing the merge lists the recipes added since, so that the member chooses which item each one means. This page proposes to change that decision: lines that say scallions return to scallions by themselves, because the word on the line already shows which item is meant, and nobody has to go through a list. Is the change accepted? If not, the undo lists the lines created after `merged_at`. Assumed so far: they return by themselves.
5. **Brands:** does the items page leave brands out until a member asks for them, as agreed earlier, or does the one list of every item include them? Assumed so far: it includes them, and they can be filtered out.
6. **Household in a request:** otherwise the ID of a record tells which household is meant, but a catalog item has the same ID in all of them. May a request with a catalog ID name the household as `?household=<id>`? The alternative puts it in the body, which a `DELETE` would then need too. Assumed so far: yes.
7. **A name that is taken:** when a member adds an item whose name is already another item's name or alias, should ricette refuse and show that item, or show it and still let them add a second one? Refusing means that scallions, once merged, can be an item of its own again only after the merge is undone or, once purged, after its alias is deleted. Assumed so far: it refuses.

Decisions: D21, D23, D47, D58, D61, D62, D68, D71, D84, D92, D93, D100, D158, D164, D166, D175. Assumed: D153, D165, D173.
