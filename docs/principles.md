# Principles
> What this product is, and how a choice is made when nothing else decides it. For anyone about to make a choice no document covers. Seven at most. Only the owner changes them. (Neither req42 nor arc42 has this.)

**A recipe app that works the way each of you does.**

One of you saves a recipe and stops there. Another gets every detail right. You share the recipes, meal plan and shopping list, so one person's care helps everyone, and fewer shopping trips end an onion short. Plan your meals and ricette works out what to buy, even from recipes nobody has checked, and says where it's unsure.

Where two principles pull against each other, the earlier one wins. None of them is a reason to lower security or to risk losing what a household keeps.

## P1. Leave people in charge of what is theirs
What people give ricette, and what they decide, belongs to their household. A person has the last word, not ricette, and every editor's counts the same. People trust software only while they can overrule it. What a household keeps goes to an outside service only where the household has turned on a feature that needs it, and ricette says beforehand what is sent and to whom.

This stops at what is not the household's: the words a website put on a recipe to sort it need not be kept.

Cost: what arrives is kept as it came, so recipes and items are less tidy and the code is less simple.

- ricette keeps the original of every ingredient line, whatever it reads in it.
- Importing a recipe adds no tag to the household's tags unless a member takes it.

## P2. Offer a draft, and leave the deciding to people
ricette puts what it worked out to use at once, shows it as its own and leaves it open to change. Only a person makes it a fact, because a wrong fact nobody saw spreads into everything built on it. A new item, unit or tag, or a recipe on the meal plan or the shopping list, waits for a member's choice. Until then a new item is used as a draft, and it joins the household's items only when a member takes it.

What a member decides about an item holds wherever that item is used, and for the items under it until one is given its own. What they decide about the reading of one ingredient line, such as which item it means, reaches other recipes, now or later, only as a draft, and never changes what a member set by hand.

This stops at arithmetic: a sum or a total time is not a draft, but one that rests on a draft shows it.

Cost: every draft is kept apart from what people confirmed, everywhere it shows.

- A word ricette does not know in an ingredient line shows as a draft of a new item, and still adds up on the shopping list.
- Two recipes that may be the same are shown side by side, and both stay until a member decides.

## P3. Work with whatever is there
A person can finish what they came to do with plain text alone. Structured data makes the result more exact and is never asked for first. An app that waits for it is used only by the person who fills it in.

Cost: every capability is built to work both ways, and some answers are less exact.

- A recipe that is only plain text goes on the shopping list as whole lines.
- A search finds a recipe by the words of an ingredient line ricette could not read.

## P4. Do the work so people don't have to
When a piece of work could fall to ricette or to a person, ricette takes it, because each thing asked of people is a reason to stop using it. Hard work is built later, as the goals decide, and never left to a person.

This stops where the choice is the household's own.

Cost: fewer features, later, each with more code to look after.

- The starter set holds 5000 to 10000 items, so no household builds its own.
- An upgrade brings stored data up to date with no command.

## P5. Give everyone the simple version first, and keep the rest within reach
An addition passes when someone who will never use it can go on without filling in, choosing or dismissing anything new, and someone who wants it finds it from where they are. The person least willing to adapt decides whether a household uses ricette at all.

ricette has one behaviour for all and no setting that switches it, except to turn on a feature that sends what a household keeps to an outside service. Each household and person uses as much of it as they want. A household arranges what is its own, such as its tags and meal types.

Cost: the people who want the most take an extra step, and no household can have planned recipes go on the shopping list without being asked.

- There is a page for items, and nobody has to open it.
- Planning a recipe shows every household the same small offer to add it to the shopping list. It can be left alone, and the whole week added later.

## P6. Add new concepts sparingly
A new capability is built from the things people already understand. A new sort of thing is added only when those are shown not to do the job, because everyone has to learn it.

Cost: some needs get a solution a little less tailored.

- A party is a meal on the meal plan.
- The starter set has no tags for a recipe's main ingredient, because recipes can be filtered by item.

## P7. Design the whole, release a part
A part is ready when it does its whole job for the people it is meant for, and nothing in it has to be undone to build the rest. A cut-down version that fits nobody has to be built twice.

Cost: fewer features at any moment.

- Items and units from the United Kingdom and Italy are tested from the start, though the first release is American.
- A household cannot order its shopping categories until each store can have its own order, because one for all stores suits none.
