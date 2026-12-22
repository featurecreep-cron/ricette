# 7. Constraints
> What is given and not open to design, organisational or technical. Constraints are requirements too, and hold for many or all features. For whoever designs, to know where they are not free. (req42 7, Constraints; arc42 2 points here)

## Organisational constraints
- C1: One person maintains ricette, so everything about how it is built and released has to be workable by one person.
- C2: Changes to the code from outside the project are not accepted at present. Problems and ideas reported as issues are. This may change, and the repository will say so when it does.
- C3: A change reaches the released code only through a pull request into the development branch, with signed commits and every check passing, and releases are cut from there on a schedule. A pull request's title says whether it is a fix, a feature or a breaking change, because the version of the next release is worked out from the titles.
- C4: Automated checks run only on GitHub's own runners, never on a machine of the maintainer's, because a public repository would otherwise run strangers' code there. Every check therefore has to fit what those runners offer: their time limits, their memory, and the x86 and ARM machines they provide.
- C5: Nothing is published or shipped that the project has no right to distribute. That covers the real recipes collected to test how ricette reads them, which belong to the people who wrote them, and any pictures, icons, fonts or food data.
- C6: ricette is published under the GNU Affero General Public License, version 3 (AGPL-3.0). Every dependency has a licence compatible with it, and a dependency is added only with the maintainer's agreement.
- C7: The project holds no data about the people who use ricette. What a household enters stays on the installation it was entered on.
- C8: Building, testing and releasing ricette uses only services that are free for a public repository.
- C9: Requirements documents follow req42 and architecture documents follow arc42, one file a section.

## Technical constraints
- C10: The server is Django with django-ninja on Python 3.14, PostgreSQL is the only database, and the browser app is React with TypeScript.
- C11: ricette is used through a web browser, on a phone or a computer.
- C12: Docker Compose is the one supported way to install ricette.
- C13: ricette is published for x86 and ARM machines.
- C14: ricette works in full on an installation that has no email service. Without email, a household admin creates a member's account and resets a forgotten password.
- C15: ricette works behind a reverse proxy, the web server many people put in front of the software they run at home, and is tested behind four of them.
