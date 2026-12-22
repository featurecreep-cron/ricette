# 6. Quality requirements
> The how well to the what: qualities that hold for many or all features, each a scenario with a measure, what it applies to and how it is checked. For whoever designs or builds anything, and the reviewer, on every change. (req42 6, Quality Requirements; arc42 10 points here)

## Q1. Functional suitability: numbers are right
Scenario: ricette scales a recipe, adds amounts together for a shopping list, or converts a unit.
Measure: the number shown is correct. Where ricette cannot work one out, it shows the cook's own text and never a guess.

## Q2. Performance efficiency: screens respond quickly
Scenario: a household with 2,000 recipes uses ricette on a machine with two processor cores and 2 GB of memory, from a phone on the home network.
Measure: a screen can be used within one second of being opened, and a change is confirmed within half a second.

## Q3. Compatibility: browsers
Scenario: a household member opens ricette in a browser on a phone or a computer.
Measure: everything works in the two most recent major versions of Chrome, Edge and Safari.

## Q4. Compatibility: an export can be read later
Scenario: a household's export, the archive a member downloads, is opened by a later release.
Measure: the later release reads it. The export format is documented and carries a version.

## Q5. Interaction capability: complete on a computer and on a phone
Scenario: a household member uses any feature on a computer, or on a phone by touch.
Measure: every feature can be used in full on both. On a phone that means a width of 360 pixels and touch alone. A screen scrolls sideways only where that is designed in, never because it doesn't fit.

## Q6. Interaction capability: few steps
Scenario: a household member does an everyday task, such as ticking an item off the shopping list or adding a recipe to the meal plan.
Measure: each feature's specification lists its everyday tasks and the number of clicks or taps each takes once the screen is open. A task that takes more than three says why in the specification, and a browser test holds each task to its stated number.

## Q7. Interaction capability: accessible
Scenario: a household member uses any screen with a keyboard only, with a screen reader, or without telling colours apart.
Measure: WCAG 2.2, level AA.

## Q8. Interaction capability: ready for other languages
Scenario: ricette is run in a second language. Italian is the test language.
Measure: no English shows on any screen, and numbers, dates and unit names follow the language's conventions.

## Q9. Interaction capability: nothing typed is lost
Scenario: a save fails, the connection drops, or a member is signed out while typing.
Measure: what the member typed is still there when they come back to it, and the message says in plain words what happened and what to do.

## Q10. Reliability: an upgrade keeps the data
Scenario: the ricette admin installs a new release over an older one.
Measure: every household has everything it had before. An upgrade that cannot finish leaves the old data as it was.

## Q11. Reliability: two people at once
Scenario: two members of a household change the same thing at the same time.
Measure: neither loses a change without being told. Changes to different lines of a shopping list are both kept.

## Q12. Reliability: a copy can be restored
Scenario: the ricette admin restores their own copy of the whole installation's data, which is not a household's export, onto a fresh installation of the same release.
Measure: every household has everything it had when the copy was made, pictures included.

## Q13. Security: sign-in and accounts
Scenario: someone tries to get into an account that is not theirs.
Measure: OWASP ASVS level 1, for authentication and session management.
Applies to: sign-in, passwords, invitations and sessions

## Q14. Security: households are separate
Scenario: a member, or the ricette admin, asks for something that belongs to a household they are not in, on a screen or through the API.
Measure: they never get it.

## Q15. Security: outside connections
Scenario: a feature connects to anything outside the installation.
Measure: the person using it is told.

## Q16. Security: personal data
Scenario: a member signs up, uses ricette, and later leaves.
Measure: ricette keeps about a person only what signing in and inviting need: a name, an email address, a password that is never stored in a readable form, their sessions and any invitation still waiting. Nothing a member typed appears in a log.

## Q17. Security: dependencies kept current
Scenario: a weakness is published in software ricette depends on.
Measure: dependency updates arrive automatically on a schedule. A published vulnerability is resolved or mitigated promptly: within seven days when it is rated high or critical, and by the next scheduled release otherwise.

## Q18. Security: enforced by the API
Scenario: someone calls the API directly for something their role does not allow, without going through a screen.
Measure: the API refuses. Every limit on what a person may see or do is enforced by the API, and a screen that hides or disables something is never the only thing stopping it. Every endpoint has a test that a caller without the right is refused.

## Q19. Maintainability: thorough tests
Scenario: a change to the code is proposed.
Measure: lint and every test pass before a release, and the tests cover at least 90% of the lines, on the server and in the browser. Every acceptance criterion in a feature's specification has a test that fails when the criterion is broken. Every fixed bug gets a test that would have caught it. Before a release, the whole loop of the first business goal is run in a browser against the built image. The code where a silent error costs most (amounts, units and keeping households apart) is put through mutation testing every week, and a fall in its score below a threshold set after the first run opens an issue.
Checked by: `.github/workflows/checks.yml`

## Q20. Maintainability: reuse before writing
Scenario: a change to the code needs something done.
Measure: where a well supported and maintained public library does it, the library is used and the capability is not written again. Where a component, class or method already in the code can do it, that one is reused and no new one is made. Something new is written only when neither exists, and the change says so.

## Q21. Flexibility: installs from the README
Scenario: someone who has never seen ricette follows the README on an x86 or an ARM machine.
Measure: ricette runs, with no step the README leaves out.
Checked by: `pytest -m docker`
