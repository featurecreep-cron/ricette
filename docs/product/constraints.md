# Constraints
> What is given and not open to design, organisational or technical. Constraints are requirements too, and hold for many or all features. For whoever designs, to know where they are not free.

Status: draft

## Organisational constraints
- C1: One person maintains ricette and answers for all of it, whoever wrote it, which rules out anything that needs a second person to keep it working; the project's size fixes it.
- C2: ricette is built in spare time, which rules out promising a feature by a date, and a design that is of no use until a later part arrives; the maintainer's time fixes it.
- C3: No money is spent on services to build ricette, which rules out any service that costs money in building, testing or releasing it; the project's means fix it.
- C4: Once a hosted ricette exists, the person who maintains ricette also runs it and supports the households on it, which rules out anything that has to be done by hand for each household there; the project's size fixes it.

## Technical constraints
- C5: Where an installation sits behind a reverse proxy, the ricette admin chose it, which rules out needing one particular proxy or trusting that it passes everything on; the people who run their own server fix it. It does not apply to a hosted ricette.
- C6: ricette is used in the browsers people already have on their phones and computers, in versions up to two years old, which rules out needing something installed first, or a feature that only one browser has; browser makers and households fix it.
- C7: A recipe website decides which programs may fetch its pages, and changes that and the pages without notice, which rules out an import that works only from a web address or only for one page layout; the websites fix it.
- C8: The starter set is built from sources that others publish, which rules out putting in anything whose terms do not allow it to be passed on with ricette; the publishers of those sources fix it.

Decisions: D91. Assumed: D2.
