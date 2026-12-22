# Principles
> What this product is, and how a choice is made when nothing else decides it. For anyone about to make a choice no document covers. Seven at most. Only the owner changes them. (Neither req42 nor arc42 has this.)

## P1. Using ricette shouldn't feel like work
Nobody has to tidy, confirm or fill in data in order to use ricette. Where data is missing, a feature does what it can, and ricette offers easy nudges that improve the data a little at a time. Detailed control of the data is always available for those who want it.
Rationale: people who cook casually are likely to find forced data management annoying.
Implications: everything beyond the plain text of a recipe is optional, and features still work without it. ricette offers structure when it would help with what the cook is doing, and doesn't ask for it beforehand.

## P2. What the cook typed is kept as typed
ricette stores the cook's text exactly and shows it back as written. What it works out from the text, such as amounts and items, is stored alongside and never replaces it.
Rationale: ricette reads most lines correctly but not all, and a wrong reading must not change someone's recipe.
Implications: any line can be saved, whether or not ricette understands it. When a feature needs something ricette couldn't work out, it uses the cook's text as typed: a shopping list includes the whole line. A nudge at that place makes the fix easy.

## P3. Design for the whole roadmap, build only the current release
The data model and the shared parts are designed with every planned feature in mind. Each release builds only its own features.
Rationale: changing a data model is costly once households have data in it, and features built early are wasted if plans change.
Implications: a design is checked against the later features before it is accepted.

## P4. A release has few features, and each one is finished
Finished means it installs from the README, keeps its data through upgrades, works on a phone, is accessible and has help.
Implications: a feature that isn't finished waits for a later release.

## P5. A household can always export everything
Whatever a household puts into ricette, it can get out again in a documented format.

## P6. Workflows follow real life and take few steps
As far as possible, the steps in ricette follow how people already cook, plan and shop, and an action takes a single click, tap or gesture.
Rationale: people shouldn't have to learn a new way of doing something they already do.
Implications: a design starts from what a person does without the app. Wherever ricette shows data, it can be worked with at that place. Input spread over several screens is avoided where possible. ricette acts straight away and offers an undo; a step that can't be undone, such as deleting a household or an account, asks for confirmation first.

## P7. The UX is consistent, simple and intuitive
The same interaction works the same way everywhere, and the visual language is the same throughout: icons and colours always mean the same thing. A screen opens on the standard use, and complexity is available but tucked away by default. Where a widely accepted pattern exists, ricette uses it.
Rationale: what someone learns on one screen should work on the next.
Implications: screens are built from a small set of shared components; every dialog, for example, uses the same parent. The server does the same: models, views and serializers use standard mixins and helpers. Every setting and field has a sensible default for the standard use.
