# Quality requirements
> The how well to the what: qualities that hold for many or all features, each a scenario with a measure, what it applies to and how it is checked. For whoever designs or builds anything, and the reviewer, on every change.

Status: draft

These qualities matter most, in order:
1. What a household keeps is never lost, and never shown to another household it did not share with. This gives way to nothing.
2. The shopping list comes out right, as Q16 measures it.
3. ricette can be used without being taught and without filling anything in.
4. It is quick in a store.

Simple code gives way to all four. Two pairs must both hold:
- The shopping list is right, and nobody is asked for anything: what ricette worked out is used as a draft, and a member can correct it.
- A tick shows at once and is never lost: the phone keeps it until it can be sent.

Where one maintainer cannot meet every measure, a feature waits and the measure stays.

People check Q2, Q3, Q4, Q16 and Q17 before the first release, and again when a release changes what they cover. A machine checks the rest at every release, except Q12, which says when, and Q19, which is checked once a month and before a major release.

## Q5. Security
Scenario: a person asks for, or tries to change, something of another household's or something their role does not allow.
Measure: every type of request is tried signed out, in each role and as a ricette admin. Every one that asks for another household's data, or for something that person may not do, is refused.

## Q12. Security
Scenario: households that do not know each other share one installation.
Measure: ricette meets OWASP ASVS 5.0 level 2, checked before a hosted ricette opens and at every release after.

## Q14. Reliability
Scenario: ricette stops suddenly, or the connection drops, just after a member saved or ticked something.
Measure: ricette is stopped 20 times while two members are at work, one on a phone that also loses its connection. All that had shown as saved or ticked is there afterwards, and ricette answers again within 2 minutes, unaided.

## Q8. Reliability
Scenario: an installation is upgraded, releases skipped or not, or a backup is restored on the same or a newer release.
Measure: from every earlier release, all a household had is the same afterwards: members, roles, recipes, originals, pictures, items, aliases, units, tags, shopping categories, meal types, meal plan and shopping list.

## Q16. Functional suitability
Scenario: a shopping list is made from recipes nobody has tidied.
Measure: 200 ingredient lines, new for each check, come equally from 20 widely used recipe websites, and at least 50 share an item with another. At most 1 shopping line in 20 has an item or amount that a person reading the originals would not write. Every shopping line that rests on a draft shows it.

## Q18. Functional suitability
Scenario: a member puts right what ricette read, once.
Measure: after ricette reads the same recipes again, and after an upgrade, it is as the member left it.

## Q21. Reliability
Scenario: two members change the same recipe, shopping line or day of the meal plan at the same time.
Measure: neither change disappears without its member being told. Two ticks of one shopping line count as one.

## Q1. Interaction capability
Scenario: a person keeps a recipe, plans it and adds to the shopping list.
Measure: to go on, nobody has to answer or dismiss a question about an amount, unit, item, tag or setting, in a new household or one with 100 recipes and nothing confirmed.

## Q2. Interaction capability
Scenario: a person who has never seen ricette opens it on their own phone, with an account already made.
Measure: 4 people of 5 save a recipe from a website, plan it and have it on the shopping list within 10 minutes, unaided. Every feature has help, which opens from its screen in one action and leaves the person there.

## Q3. Interaction capability
Scenario: a person looks at something ricette knows more about, such as an ingredient line with a draft in it.
Measure: what ricette knows, and what can be done about it, shows there or in a panel over the same screen.

## Q17. Compatibility
Scenario: a member imports a recipe from its web address or, where the website refuses, from the page they are reading.
Measure: of 40 live recipes not used while building, two from each of 20 widely used websites, 36 arrive with the title, every ingredient line and the whole method.

## Q7. Performance efficiency
Scenario: a member in a store opens a shopping list of 100 shopping lines that this phone has opened before.
Measure: in 19 of 20 tries it can be read and ticked within 2 seconds, a tick shows within a tenth of a second, and it shows on another member's open shopping list within 5 seconds of being sent. This is on an Android phone sold three years before for 200 to 300 US dollars, at 1.6 megabits a second down, 0.75 up and 150 milliseconds of delay.

## Q19. Performance efficiency
Scenario: a household keeps 5,000 recipes.
Measure: with 2 processor cores, 2 GB of memory, a home network and three members using ricette, 19 of 20 searches show their first recipes within 1 second.

## Q22. Compatibility
Scenario: a household leaves.
Measure: another program that reads JSON-LD (schema.org Recipe) finds in every exported recipe the title, ingredient lines, method in steps and pictures, and any servings, yield, times, source and tags.

## Q4. Interaction capability
Scenario: a person uses a screen reader, a keyboard alone, or text at twice its size.
Measure: every screen meets WCAG 2.2 at level AA, in a phone's browser and a computer's.

## Q10. Flexibility
Scenario: ricette opens to another country, after the first release.
Measure: from the first release on, reading, adding up and scaling pass their tests with the units and items of the United States, the United Kingdom and Italy.

Decisions: D3, D26, D46, D47, D54, D63, D68, D90, D111.
