# 12. Risks and assumptions
> The risks that could stop or change the plan, worst first, and what has been taken as true without proof as the basis for a decision. For the owner, to decide what to test or settle first. (req42 12, Risks & Assumptions)

## Risks
| Id | Risk | Probability | Damage | Possible measures |
| --- | --- | --- | --- | --- |
| R1 | The planned work is more than one person can finish, so releases slip or ship unfinished features. | High | High | Each release has few features and each is finished (P4). Releases go out on their date with what is ready. The roadmap is cut before a date is moved. The first working path, from a typed recipe to a shopping list, is built before anything later is designed in detail. |
| R2 | Few people find ricette or choose it over the established recipe apps, and the adoption goal is missed. | High | Medium | Build first what sets ricette apart: no data to manage. Make installing from the README quick. Say plainly in the README who ricette is for. |
| R3 | Support: the maintainer cannot keep up with questions and bug reports from people running ricette, and they go unanswered. | High | Medium | Every feature has help (P4). Installing from the README is tested at each release. An issue form asks for what is needed to reproduce a problem. The README says what support to expect. |
| R4 | ricette reads an ingredient line wrongly and the shopping list shows a wrong amount. | Medium | High | Measure reading against 300 to 500 hand-checked lines before the ingredient design is settled. Keep the line as typed and show it. Mark what ricette worked out as draft. Mutation testing of amounts and units. |
| R5 | The ingredient line editor is hard to use on a phone. It has been tried only in a desktop browser. | Medium | High | Try it on a phone, with autocorrect on and with a screen reader, before the recipes feature is designed. |
| R6 | The one maintainer is away or stops, and ricette gets no fixes or releases. | Medium | High | Everything needed to build and release is in the repository and automated. The licence lets anyone carry the code on. Dependency updates and releases run on a schedule without a person. |
| R7 | Security: a weakness in ricette exposes a household's data on an installation that can be reached from the internet. | Medium | High | Meet the sign-in and API requirements (Q13, Q18). Switch on private reporting of weaknesses. Fix a reported weakness within the times in Q17. Every endpoint has a test that a caller from another household is refused. Mutation testing of the code that keeps households apart. |
| R8 | Supply chain: a dependency, a build tool or a base image is compromised, and a release carries harmful code to every installation. | Low | High | Lock files fix the exact version of every dependency. An update arrives as a pull request that runs every check. Build steps are fixed to an exact version. The code and the image are scanned every week. |
| R9 | A household loses its data: an upgrade loses or damages it, or the installation fails and nobody had made a copy. | Low | High | Every release is tested by upgrading from the release before it with data in place. The export and the restore of a copy are tested at each release. The install guide says how to copy the data until ricette makes backups itself. |
| R10 | A library ricette depends on stops being maintained. ricette uses a library wherever one exists, so it depends on many. | Low | Medium | Choose well supported and maintained libraries. Automatic updates show a stalled library early. Keep each library behind a small part of ricette's own code. |
| R11 | Legal: ricette ships a recipe, a picture, a font, starter data or a dependency that the project has no right to distribute under its licence. | Low | Medium | Record where everything shipped came from (C5). A check in CI fails when a dependency's licence is not on an allowed list (C6). Keep the collected test recipes outside the repository. |

## Assumptions
| Id | Assumption |
| --- | --- |
| A1 | Simple built-in rules read ingredient lines well enough to build on. Measured on 15,278 real lines: an amount was found in 96% and a unit in 90%. |
| A2 | One model of an ingredient line, an item and a substitute can carry scaling and the shopping list now, and allergens, nutrition and what is in stock later. |
| A3 | A starter set of 5,000 to 10,000 items is large enough that most ingredient lines match an item without anyone adding one. |
| A4 | Households that run their own software can run Docker Compose and are willing to. |
| A5 | People will choose a recipe app because it asks them to manage less data, and not only for its list of features. |
| A6 | The whole household uses one installation, and a person belongs to one household, until a later release changes that. |
