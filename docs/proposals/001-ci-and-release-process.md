# 001: CI and release process

Proposed 2026-12-17 and agreed by the owner the same day, except where marked. Workflow files for steps 1, 2, 4 and part of 6 are drafted and have not run.

Checks run on pull requests, every check always reports, and changed lines must be tested.

## Repository

- The repository is public.
- All workflows use GitHub's hosted runners. No self-hosted runner is attached to it, because anyone who opens a pull request against a public repository could run code on it.

## Branches

| Branch | Receives | How |
|---|---|---|
| feature or fix branch | work | commits |
| `develop` | feature and fix branches, Dependabot updates | pull request, squashed |
| `main` | `develop` | scheduled release, merged without squashing |

Squashing `develop` into `main` would make the two branches drift apart, so a release is a merge or a fast-forward.

## Pull requests into develop

1. A pull request is opened as a draft. Checks run on drafts, so the result is visible before anyone decides.
2. The owner marks it ready. That is the approval, for code and for design documents alike.
3. Once it is ready and every required check has passed, it merges by itself.

Dependabot's patch and minor updates merge the same way after their waiting period, without the draft step. Major updates wait for the owner.

## Where each check runs

A check that decides whether something may merge runs on GitHub. A local hook only gives faster feedback and never holds a rule that GitHub does not also check.

| When | What runs |
|---|---|
| On commit, locally | Format and lint the staged files |
| Every pull request | Lint and format. mypy and tsc. Server tests on PostgreSQL, with the database built from the migrations. These include the tenant-boundary tests and a check for a missing migration. Front-end tests, with accessibility rules. Changed-line coverage. The generated API client is up to date. |
| Pull request that touches the image, compose file, proxy configs or start-up code | Image build, and the Docker tests with one proxy |
| Pull request that touches a screen | Real-browser tests of the main flows, with contrast and layout checks at 360 px |
| Weekly, on `develop` | Docker tests with all four proxies. Mutation testing. CodeQL. Image scan. |
| Release | Everything above, plus: upgrade from the previous release with data, backup and restore, the API breaking-change check, and the image build for each platform |

A pull request that changes only documents skips the tests. The target for the every-pull-request checks is a result within ten minutes.

Dependabot raises dependency vulnerabilities, so there is no separate audit. GitHub's secret scanning blocks known provider tokens on a public repository. It does not catch passwords or private keys by default.

## What passing means

| Gate | Blocks a pull request | Blocks a release |
|---|---|---|
| Lint, format, types, all tests | yes | yes |
| Changed lines run by a test | yes, under 90% | no |
| Overall line coverage | no | yes, under the floor |
| Upgrade with data, backup and restore | no | yes |
| All four proxies, image build | only when touched | yes |
| Breaking API change | no | yes, unless the release is marked as breaking |
| Mutation score | no | no |

The overall floor is 90%, or the measured figure if today's code is below that. It has not been measured yet. The floor only moves up.

Mutation testing stays out of both gates because it is slow and its results vary between runs. It covers the code where a silent bug costs most: units, amounts and household boundaries.

## Releases and versions

- A release runs weekly. It is skipped when `develop` has no change since the last release, or only document changes.
- When every release gate passes, `develop` is merged into `main`, tagged with a semantic version, and its image is published.
- When a gate fails, nothing is released and an issue says why.
- `develop` gets a dated pre-release each night it has changed, such as `0.4.0-dev.20261217`: the next version, then the date.
- Images are published to GitHub's container registry. A release image carries its version and `latest`. A pre-release image carries its dated version and `develop`.

The release has to work out the next version without anyone typing it. Suggested rule, not yet agreed: the title of each pull request starts with `fix:`, `feat:` or `feat!:`, and the release takes the largest change since the last one, so a patch, a minor or a major version. A check on the pull request refuses a title without one of these.

## Issues opened by scheduled runs

A scheduled failure has no pull request to turn red, so it opens an issue when:

- a weekly run fails on `develop`
- a release is blocked
- the mutation score of the covered code falls below its threshold
- the image scan finds a serious vulnerability that has a fix
- a real-browser accessibility check fails
- a test passes only on a retry
- a Dependabot pull request has been open for more than two weeks

Each condition has one issue. It is updated while the condition lasts and closed when the check passes again. Nothing is opened for what Dependabot or CodeQL already report.

## Rules for the workflow files

- Trigger on pull requests, not on every push. A newer push cancels the run it replaces.
- A required workflow is never filtered by path, because GitHub would leave it pending for ever. The job runs and skips its own steps.
- Workflows get a read-only token unless a step needs more.
- Actions are pinned to an exact commit, and Dependabot keeps them current.
- `pull_request_target` is avoided.

## Decided on 2026-12-17

| Question | Answer |
|---|---|
| Linter and formatter | ruff for Python, ESLint and Prettier for TypeScript |
| Real-browser test tool | Playwright, with axe for the accessibility rules |
| Release schedule | Weekly |
| Version numbers | Semantic on `main`, dated pre-releases on `develop` |
| Where images are published | GitHub's container registry |
| Who marks a pull request ready | The owner, from the `featurecreep-cron` account |
| Mutation threshold that opens an issue | Set after the first weekly run shows a baseline |

Each tool above is a new dependency for the owner to install.

## Still to decide

- How the release picks the next version (the suggested rule is under "Releases and versions").

## Order of building

1. Every-pull-request checks for what exists today: types, tests, API client, changed-line coverage. Measure the overall coverage.
2. Branch rules on `develop` and `main`, and the merge-when-ready step.
3. Lint and format, once the tools are chosen, with the local hook.
4. Docker checks on hosted runners.
5. Real-browser tests, when the first styled screen exists.
6. Weekly runs and the issues they open.
7. The nightly pre-release image.
8. The weekly release.
