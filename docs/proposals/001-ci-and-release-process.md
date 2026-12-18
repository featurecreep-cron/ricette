# 001: CI and release process

Proposed 2026-12-17 and agreed by the owner the same day, except where marked. On 2026-12-18 the owner agreed the first version, the rule below `1.0.0`, and the use of an existing tool to work the version out. Steps 1, 2 and 4 are in place and have run. The first weekly check of step 6 is in the repository and has not run yet.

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
| Every pull request | Lint and format. mypy and tsc. Server tests on PostgreSQL, with the database built from the migrations. These include the tenant-boundary tests and a check for a missing migration. Front-end tests, with accessibility rules. Changed-line coverage and overall coverage. The generated API client is up to date. |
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
| Overall line coverage, server and browser app | yes, under 90% | yes, under 90% |
| Upgrade with data, backup and restore | no | yes |
| All four proxies, image build | only when touched | yes |
| Breaking API change | no | yes, unless a title merged since the last release marks a breaking change (how a title marks one is still open) |
| Mutation score | no | no |

The overall floor is 90%. It only moves up.

Mutation testing stays out of both gates because it is slow and its results vary between runs. It covers the code where a silent bug costs most: units, amounts and household boundaries.

## Releases and versions

- A release runs weekly. It is skipped when `develop` has no change since the last release, or only document changes.
- When every release gate passes, `develop` is merged into `main`, the release is tagged with a semantic version, and its image is published.
- When a gate fails, nothing is released and an issue says why.
- `develop` gets a dated pre-release each night it has changed, such as `0.0.4-dev.20261217`: the next version, then the date.
- Images are published to GitHub's container registry. A release image carries its version and `latest`. A pre-release image carries its dated version and `develop`.

### How the next version is chosen

Nobody types a version. The release reads the commits made on `develop` since the last release. Each is a squashed pull request and carries its title. The release takes the largest change among them. Reading titles this way follows from using an existing tool: all three that were considered read commit messages.

The prefixes in this table are suggested and not yet agreed; they are an open point under "Still to decide".

| A title that starts with | Means |
|---|---|
| `feat!:`, or any prefix ending in `!:` | a breaking change |
| `feat:` | a feature |
| anything else | a fix |

A scope in brackets is allowed, as in `feat(recipes):`. Only the start of the title counts.

The first release is `0.0.1`, because ricette does not do anything useful yet. That holds as long as no breaking title is merged before it.

While the version is below `1.0.0`:

| Largest change since the last release | Example |
|---|---|
| a fix or a feature | `0.3.2` becomes `0.3.3` |
| a breaking change | `0.3.2` becomes `0.4.0` |

No title can take the version to `1.0.0`.

From `1.0.0` on, the usual meaning applies: a fix raises the last number, a feature the middle one, a breaking change the first.

Suggested, not yet agreed: the version is worked out by the `PaulHatch/semantic-version` action with its `enable_prerelease_mode` setting on, and with its patterns set so that only the start of a title counts. It is suggested over a script of our own because it needs no code here. It is a new dependency: a third-party action, pinned to an exact commit like the others. Two other tools were set aside. release-please opens its own release pull request, which the weekly merge makes unnecessary. semantic-release publishes the release itself, which the weekly release already does.

Two things the action needs:

- It reads the commits on `develop`, not the pull requests. A squash merge must therefore use the pull request's title as its message: the owner sets the repository's default squash message to "Pull request title".
- It only sees release tags on commits that `develop` contains. Where the tag goes is one of the open points below. A release tag is the version with a `v` in front, such as `v0.0.1`; the action ignores any other form.

Nightly pre-releases are names on images only. They are not tags in the repository, so the action never sees them.

Not yet proved: that the action reads this repository, which stores its history with SHA-256 names. It runs the ordinary `git` program, and its code does not assume a length, so it should. The first run will show it.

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

## Decided on 2026-12-18

| Question | Answer |
|---|---|
| First release | `0.0.1`, unless a breaking title is merged before it |
| Below `1.0.0` | A fix or a feature raises the last number, a breaking change the middle one |
| What works the version out | An existing tool, not a script of ours |

## Still to decide

Each has a suggestion, which is not yet agreed.

- Which existing tool works the version out. Suggested: the `PaulHatch/semantic-version` action, for the reasons under "How the next version is chosen".
- Which title prefixes mark a feature and a breaking change. Suggested: `feat:` for a feature and a prefix ending in `!:` for a breaking change, as in the table under "How the next version is chosen". This is the Conventional Commits form, and Dependabot's titles would count as fixes.
- How `1.0.0` is reached, since no title can do it. Suggested: the owner tags that release by hand when ricette is ready to promise stability.
- Where the release tag goes. The merge into `main` makes a commit that `develop` does not contain, and the action would never see a tag put there. Suggested: tag the commit of `develop` that was released, and build the image from it. The other ways are to move `main` forward without a merge commit, so both branches hold the same commits, or to merge `main` back into `develop` after each release.
- Whether a check refuses a pull request title with no prefix. Suggested: no check for now, because a title with no prefix counts as a fix, which is the safe reading. Add the check if titles drift.

## Order of building

1. Every-pull-request checks for what exists today: types, tests, API client, changed-line coverage, overall coverage.
2. Branch rules on `develop` and `main`, and the merge-when-ready step.
3. Lint and format, once the tools are chosen, with the local hook.
4. Docker checks on hosted runners.
5. Real-browser tests, when the first styled screen exists.
6. Weekly runs and the issues they open.
7. The nightly pre-release image.
8. The weekly release.
