# DevOps session: `develop` branch and the CodeArtifact release pipeline

**Date:** 2026-11-25
**Related:** `RELEASING.md`, `ai-docs/decisions/0013-release-tooling-release-it-vs-changesets.md`, `ai-docs/diagrams/pxg-cd-diagram-v3.md`, `ai-work/meetings/2026-10-release-process-team-session.md`

> The sections after "Meeting outcome" were written before the meeting. Where they conflict with the outcome (the `release/current` merge step, the manual trigger with parameters), the outcome wins. Those places are marked "superseded". The implementation plan for the repository side is `ai-work/plans/EOA-18870-jenkins-develop-release-pipeline.md`; its task T1 tracks every open decision.

## Meeting outcome (2026-11-25)

### Decisions

1. Every new PR targets `develop`. There is no more `release/current` branch.
2. DevOps will create a first job that tests installation and runs the unit tests.
3. DevOps waits for us to specify which commands the job runs and in which scenarios (commit, push, PR).
4. The release job is not triggered manually from Jenkins: it is triggered by a tag that the team pushes on `develop`.
5. The release job runs `pnpm release:all`, so versioning and publish order stay under release-it.

### What changes compared with the earlier notes

| Decision | Effect |
| --- | --- |
| PRs target `develop` | The step "Jenkins merges `release/current` into `develop`" disappears. `release/current` is hardcoded in `requireBranch` of the four `.release-it.json` files (web-components, react, vue, style-guidelines) and in `RELEASING.md`, `README.md` and `CONTRIBUTING.md`. Bitbucket's default branch, branch permissions and open PRs also need to move. |
| Release triggered by a tag | The job parameters (`INCREMENT`, `SCOPE`, `DRY_RUN`, `DEPLOY_STORYBOOK`) no longer exist. The tag push is the gate. Dry runs stay possible locally (no credentials needed). The 1.0.0 bump needs another route (problem 4). |
| `pnpm release:all` in the job | Aligned with what we proposed. Order, versioning and the `workspace:*` handling stay as they are. |

### Problems to solve

1. **Loop on the tag trigger.** release-it pushes its own tags (`@pxglobal/<package>@<version>`) to `develop` after publishing. If the job triggers on any tag, its own tags start another run. The trigger must be a distinct pattern and must exclude `@pxglobal/*`. Proposal: `release-YYYY-MM-DD`, with `-2`, `-3` for extra releases the same day. release-it keeps finding its last tag through `tagMatch`, so trigger tags do not interfere.
2. **Detached HEAD.** Jenkins checks out the tag as a commit, and release-it refuses to run unless it is on the `develop` branch. The job must check out `develop` by name (and `git fetch origin --tags`).
3. **A moving `develop`.** Everyone now merges to `develop`, and the release takes several minutes (builds, `validate:pack` about a minute each for React and Vue, publish). If a PR merges mid-run, release-it's final push is rejected after the publish, which leaves a package published without a tag. The job should fail at the start unless `origin/develop` is exactly the tagged commit, the team should not merge during a release, and a failed push must alert someone. The service account also needs permission to push directly to a protected `develop`.
4. **No parameters.** For 1.0.0 or a one-package release, either encode it in the tag name (for example `release-major-…`, which DevOps must parse), or keep a second manually parameterized job for exceptions.
5. **Who can push tags.** The tag is now the gate, so Bitbucket should restrict who can create tags matching the release pattern, if it can.
6. **Settled after the meeting** (see "Details confirmed after the meeting"): CodeArtifact only, no earlier versions, Node 26 image, Storybook pending. **Still open:** the proxy certificate, the tag pattern, exceptional releases, who may push tags, the service account's rights, and the CodeArtifact repository and test repository (tracked in the plan's task T1).

### Details confirmed after the meeting

- **Only CodeArtifact.** Public npm is not a release target. This settles question 12. The npm-specific parts of `RELEASING.md` (staged publishing, tokens, `0.0.0-stage`) become obsolete and need rewriting.
- **No earlier versions.** No backfill and no baseline. CodeArtifact starts with whatever the first Jenkins release publishes (see "First release" below).
- **Node 26** is the image for the Jenkins jobs. Decided 2026-11-25: the repository pin (`.node-version` and `.nvmrc`, 22.23.3 today) moves to 26.13.1 (plan task T13) and the wide `engines.node` range stays (`^22.22.2 || ^24.15.0 || >=26.0.0`), so local runs match Jenkins and contributors on Node 22 or 24 are not blocked. The packages' `@types/node` lines follow in plan task T13b.
- **Initial scope:** validation gates, unit tests and package releases only. Storybook deployment (`pnpm deploy:docs`, needs `CHROMATIC_PROJECT_TOKEN`) is pending, so Job 2 has no Storybook step for now.
- **Our plan scope:** all 27 tasks of the implementation plan are in scope (T13e, a browser support follow-up, is deferred), including the ones first labelled optional or deferred: the local-publish guard (T14), the root `verify` script (T15), the `[skip ci]` marker (T16) and the repository side of the Storybook deployment (T17). Only the Jenkins Storybook stage stays pending.

### `pnpm ci` instead of `pnpm install --frozen-lockfile`

- pnpm's documentation says `pnpm ci` "validates that `pnpm-lock.yaml` exists and is up to date before removing `node_modules`" and then runs `pnpm clean` followed by `pnpm install --frozen-lockfile`. `pnpm ci --help` on our pnpm 12.18.0 says the same ("Runs clean then install with a frozen lockfile"). The page does not say which pnpm version introduced it.
- It is not identical: it removes `node_modules` from every workspace project first. On a fresh Jenkins workspace that is a no-op. On a reused workspace it guarantees no stale dependencies. The lockfile check runs before anything is removed.
- It does not remove build outputs (`dist`, `.stencil`, `.turbo`, `www`, `storybook-static`). A fresh checkout (clean workspace step) per build is the better guard.
- `--frozen-lockfile` is already the default when pnpm detects CI, but `pnpm ci` does not rely on that detection.
- Set `HUSKY=0` on the agents: the root `prepare` script runs `husky` on install, and the hooks would otherwise be installed and run when release-it commits.
- Verified on 2026-11-25 in a clean worktree of `origin/develop` with Node 22.23.3 and pnpm 12.18.0: `pnpm ci` exits 0 in 3.5 s (store cached) and leaves the working tree clean.
- Recommendation: use `pnpm ci` in Job 1 and Job 2.

### First release: dry-run findings (2026-11-25)

Run on a worktree of `origin/develop` (`2eeb04c7`) with `release-it --dry-run --ci --no-git.requireBranch --no-git.requireCleanWorkingDir --no-git.requireUpstream --no-npm.publish` per package:

| Case | Result |
| --- | --- |
| `develop` as it is (HEAD is the last release commit) | All four packages: "No new version to release". The current versions read from the tags are web-components 0.17.0, react 0.18.0, vue 0.18.0 and style-guidelines 0.15.0, so the tags are reachable and consistent. A tag on `develop` right now would release nothing. |
| A local `feat(web-components)` commit touching web-components | web-components 0.17.1, react 0.18.1, vue 0.18.1. The wrappers follow web-components. style-guidelines is skipped. The `feat` bump is a patch because of the pre-1.0 `preMajor` setting. |
| A local `fix(react)` commit touching only React | React alone gets 0.18.1. web-components and vue are skipped. |

Consequence of the last case, with no earlier versions in CodeArtifact: React pins web-components at an exact version (`workspace:*` becomes exact at publish). If the first release is a React-only change, CodeArtifact would hold `react@0.18.1` pointing at `web-components@0.17.0`, which does not exist there. So the first release must include a releasable change in web-components (the wrappers then come with it). `style-guidelines` is only a devDependency of web-components, so consumers do not need it published. The commits were local throwaways in a disposable worktree and were not pushed.

### Node 26 check (2026-11-25)

Run in a clean worktree of `origin/develop` (`2eeb04c7`) with Node 26.13.1 (corepack 0.34.7, pnpm 12.18.0 resolved through it), `HUSKY=0` and the turbo cache bypassed (`TURBO_FORCE=true`):

| Gate | Result |
| --- | --- |
| `pnpm ci` | Pass |
| `pnpm build` | Pass (all workspaces), working tree clean afterwards |
| `pnpm lint` | Pass: 0 errors, 9 warnings (docs) and 50 (web-components), same as the baseline |
| `pnpm peers check` | Pass |
| web-components `test:coverage` | Pass: 395 suites, 5,816 tests, coverage 93.89 / 86.34 / 93.29 / 95.27 (statements, branches, functions, lines) |
| Other workspaces' tests | Pass: `scripts-boreal` 45, `style-guidelines` 33, `vue-testapp` 14 |
| `pnpm validate:all` | Pass (React and Vue consumer simulation, about 41 s) |
| `pnpm format:check` (all workspaces) | Fails only on the three `react-testapp` files above, which were flagged before this work. Not related to Node 26 |

Conclusion: the repository builds, lints and tests on Node 26 with no change. `.node-version` (22.23.3) still differs from the Jenkins image, so until plan task T13 merges, CI and a developer on the pin run different Node majors. Decided: the pin moves to 26.13.1 and the wide `engines.node` range stays. This check did not run the release itself (the dry run above used the pinned Node 22.23.3), so T13 repeats the canonical dry run on Node 26 before the pin moves. The packages' `engines` floors all allow 26.

**Finding: turbo cache can leave the wrappers without generated sources.** The web-components build writes generated files into `../boreal-react/lib/components` and the Vue equivalent (output targets), but the `build` task in `turbo.json` does not declare those paths as outputs. A cache hit on the web-components build then restores only its own outputs, and the React and Vue builds fail with `Cannot find module './components'`. It reproduced in a fresh worktree that shares a warm cache (turbo reports "using shared worktree cache"), on Node 22 and Node 26 alike, and disappears with `TURBO_FORCE=true`. A fresh Jenkins checkout with a cold cache is not affected, but it would be with remote caching or a `.turbo` cache kept between builds while the sources are cleaned. For DevOps: do not share or persist a turbo cache across builds, or build with `TURBO_FORCE=true`, and never publish from cached build outputs. Refinement from plan task T3 (2026-11-25): a plain `pnpm build` passes when the wrapper builds are cache hits too; it fails when a wrapper task has to run while the web-components build is a hit, and `validate:pack:*` (which builds the wrapper outside turbo's cache) fails every time in that state, so `validate:all` and the release hooks fail on a warm cache. The repository fix, declaring the two generated files as outputs of the web-components build with `$TURBO_ROOT$` paths in a package-level `turbo.json`, was tested and works (plan task T4, waiting for the user's choice of approach).

### Jobs and commands

The commands below are the **target state**, after the plan's tasks are merged into `develop`. Where a step depends on a task that has not landed, the row says what to do until then, and "Repository tasks each job depends on" (end of this section) lists what must be merged before each job goes live.

**Job 1: validation.** Runs on every push to a branch, every PR update, and every merge to `develop`.

| Step | Command | Why |
| --- | --- | --- |
| 1 | `corepack enable && pnpm ci` (with `HUSKY=0`) | Clean, reproducible install (`pnpm clean` then `pnpm install --frozen-lockfile`). Fails if the lockfile is out of sync with a manifest. |
| 2 | `pnpm build` | Generates the Stencil types that lint needs, and builds the wrappers and docs. Must run before lint. Until plan tasks T3 and T4 land, do not share or persist a turbo cache across builds (or set `TURBO_FORCE=true`): a cache hit leaves the React and Vue builds without their generated sources. |
| 3 | `pnpm lint` | 0 errors required. Husky hooks do not run in CI. |
| 4 | `pnpm format:check` | lint-staged formats only on a developer's machine, so CI must check. This is the plain root command once plan task T2 has fixed the three `react-testapp` files that fail today (`.vite/deps/_metadata.json`, `tsconfig.json`, `vite.config.ts`). Until T2 merges, use `pnpm --filter @pxglobal/boreal-web-components --filter @pxglobal/boreal-docs format:check`, or the first run is red. |
| 5 | `pnpm --filter @pxglobal/boreal-web-components test:coverage` | The main suite with the 80% thresholds. The pre-push hook runs the tests without enforcing coverage. |
| 6 | `pnpm exec turbo run test --filter='!@pxglobal/boreal-web-components'` | The other workspaces' tests: `scripts-boreal`, `style-guidelines`, and the Vue wrapper tests in `vue-testapp`. React and Vue packages have no tests of their own. |
| 7 | `pnpm peers check` | Catches peer-dependency drift. It is fast. |
| 8 | `pnpm validate:all` | Consumer simulation for React and Vue: packs the wrappers and builds the test apps against them (about 41 s on Node 26). It covers the wrapper-generation gate of umbrella task P5, so it belongs in the PR job. It needs a clean committed tree, which a CI checkout is. |

Steps 2 to 8 are one repository script, `pnpm verify` (plan task T15: same order, stops at the first failure), so the job runs `pnpm ci` and then `pnpm verify`. The commands then change with a PR instead of in the Jenkins configuration. Until T15 merges, the job lists steps 2 to 8 itself.

On PR builds, add a PR title check if Jenkins exposes the PR title (`CHANGE_TITLE` in Bitbucket multibranch builds): `echo "$CHANGE_TITLE" | pnpm exec commitlint`. The squash message drives the versions, and ADR 0013 noted that nothing could validate it. This is not verified: it depends on their Bitbucket plugin providing the variable.

**Job 2: release.** Runs on a tag matching the release pattern (the pattern is decided in plan task T1). Environment: `HUSKY=0` and a fresh checkout per build.
1. Guards: the tag matches the pattern, `git checkout develop`, `git fetch origin --tags`, and fail unless `develop`'s tip equals the tagged commit.
2. `pnpm ci` and `pnpm verify`: the same gates as Job 1. A publish cannot be undone, so the gates run again on the exact commit.
3. Write the `.npmrc` and the CodeArtifact token.
4. `pnpm release:all`. React and Vue run `validate:pack` through their `prerelease` hook, and web-components runs its custom-elements check. With the plan's tasks merged:
   - `requireBranch` is `develop` in the four `.release-it.json` files (T5). Until T5 merges, release-it refuses to run from `develop`, because it still requires `release/current`.
   - `npm.skipChecks` skips the npm preflight that CodeArtifact does not support (T6).
   - The release scripts refuse to run unless the pipeline variable is set (T14; proposal: `JENKINS_URL`, which Jenkins sets on every build).
   - The release commits carry `[skip ci]` (T16), as a second layer next to skipping by author.
   - The custom-elements check reads the published manifest from the registry through the npm CLI (T7). Until T7 merges it compares with the last public version on unpkg, which is informational and never fails the release.
5. Storybook (`pnpm deploy:docs`) is pending and not part of the initial job. The repository side is prepared in plan task T17: `deploy:docs` works with the token taken from the environment and no `.env` file (checked on 2026-11-25), and the conditions for the stage are documented.

**Job 3: scheduled (weekly, non-blocking).** `pnpm audit --prod --audit-level high` (policy: high and critical findings within two weeks), and `pnpm outdated -r`. `pnpm validate:all` is in Job 1: it took about 41 s on Node 26, so it does not need a weekly slot.

#### Repository tasks each job depends on

| Job | Plan tasks to merge before it goes live |
| --- | --- |
| Job 1 (validation) | T2 (a green format baseline, otherwise the first run is red), T3 and T4 (the turbo output fix; until then no shared turbo cache), T15 (`pnpm verify`; until then the job lists the steps) |
| Job 2 (release) | T1 (tag pattern and the other decisions), T5 (`requireBranch`), T6 (`npm.skipChecks`), T7 and T8 (CEM check against the registry; informational), T9 (`RELEASING.md`), T14 (guard), T14b and T14c (the release tag helper and the tag format check, which fix the regex DevOps uses in the Jenkins filter), T16 (`[skip ci]`); then the T19 rehearsal against the CodeArtifact test repository |
| Job 3 (scheduled) | None |

The plan merges T5, T6 and T9 to T12 together as one PR at the cutover (T20), so Job 2 goes live only after that PR and the rehearsal. T2 to T4, T7, T8, T13, T13b, T14, T14b, T14c, T15 and T16 can merge earlier as separate PRs to `develop`.

### Does Job 1 run once per merge?

No, by design it runs twice:
1. While the PR is open: every push to the PR branch starts a PR build (the PR's changes, in many setups merged with the current tip of `develop`).
2. After the merge: Bitbucket squash-merges into `develop` as a new commit, so Jenkins builds `develop` once for it. It tests what `develop` actually contains, which can differ from what the PR build tested because other PRs may have merged since, and `develop` is what the release is cut from.

If cost becomes a problem and Bitbucket can require PRs to be up to date and green before merging, the post-merge run can be reduced to install, build, lint and the unit tests. The release job runs the gates again anyway.

### Release commits must not start builds

release-it pushes up to four `chore(release)` commits per release, one push each. Each push would start Job 1 on `develop`. It is harmless (tests only, no publish) but wasteful. Options:
- **Skip by author (preferred, no repository change).** The release commits come from the git identity that runs release-it, which under Jenkins is the service account. DevOps skips Job 1 for commits from that account. The account only makes release commits now that the `release/current` merge step is gone.
- **`[skip ci]` marker in `commitMessage`** of the four `.release-it.json` files (plan task T16), as a second layer next to the author rule. It is harmless where Jenkins does not recognize it. Checked here: `chore(release): * release @pxglobal/boreal-web-components v0.17.0 [skip ci]` passes commitlint (about 75 characters, under the header limit), the changelog parser reads it as type `chore`, scope `release`, and the existing `CHANGELOG.md` files contain no release commits (the `chore` type is not listed), so the marker cannot reach them. Not verified: whether their Jenkins recognizes the marker (it needs a plugin such as SCM Skip) and whether release-it's own `git commit` runs the commit-msg hook there.
- Also enable "abort previous build on the same branch" for Job 1 on `develop`, so a pile of merges only builds the newest commit. Not for the release job.
- Job 1 triggers on branches and PRs only, never on tags. The tag belongs to Job 2.

### Changes on our side

Tracked task by task in `ai-work/plans/EOA-18870-jenkins-develop-release-pipeline.md` (27 tasks; T1 to T4, T13 and T13b are done, T13c and T13d are ready to commit, T13e is deferred). Summary:

1. `requireBranch` from `release/current` to `develop` in the four `.release-it.json` files (T5), and `npm.skipChecks: true` for CodeArtifact (T6, umbrella task P3).
2. A green validation baseline: the three `react-testapp` files that fail `format:check` and the tracked `.vite/` folder (T2), and the turbo outputs for the wrapper generated sources (T3, T4).
3. The custom-elements comparison script reading the published manifest from the release registry, with its tests (T7, T8).
4. Documentation: `RELEASING.md`, `README.md` and `CONTRIBUTING.md` (T9, T10) go in the cutover PR. The `ai-docs` diagrams and guidelines (T11) and the agent, skill and memory files that name `release/current` (T12) are git-excluded, local-only files: they are edited in the main checkout and reach no PR. The code-reviewer scripts use `release/current` as their default diff base.
5. Moving the Node pin to 26.13.1 (T13) and aligning `@types/node` (T13b; five workspaces move to the 26 line and web-components stays on 22 until its `tsconfig` `lib` or its three `.at(` calls change, T13c), a local-publish guard (T14), the release tag helper `pnpm release:tag` with a malformed-tag check in the pre-push hook (T14b, T14c), a root `verify` script for the validation steps (T15), the `[skip ci]` marker (T16), and the repository side of the Storybook deployment (T17; the Jenkins stage stays pending).
6. Bitbucket: default branch to `develop`, branch permissions (the service account may push to `develop`), restrict who can push release tags, retarget open PRs (T20).

### Open points to send to DevOps

A. The trigger tag pattern (our proposal: `release-YYYY-MM-DD`), with `@pxglobal/*` excluded.
B. How to pass an exceptional release (1.0.0, one package): tag name or a second manual job.
C. Can Bitbucket restrict who creates release tags?
D. Can the service account push directly to a protected `develop`?
E. Does the release job also run `pnpm deploy:docs`, and with which credential for Chromatic?
F. Skip Job 1 by author for the service account (or the `[skip ci]` marker).
G. "Abort previous build" for Job 1 on `develop`, and no concurrent release runs.
H. Does their Bitbucket plugin expose `CHANGE_TITLE` for the PR title check?
I. The questions from the list below that the meeting did not answer (registry, backfill, Node version, certificate).
J. Two repository items for DevOps to confirm: `pnpm verify` (the job runs `pnpm ci` and then `pnpm verify`, plan task T15) and the variable the local-publish guard checks (`JENKINS_URL`, plan task T14).
K. Bitbucket: report the validation job's build status so the merge check "Minimum successful builds" can be enabled on `develop`, and whether the installed External Merge Check Hook plugin can be used to validate the PR title.

## Non-negotiables for DevOps

The items that break or corrupt a release if missed. Items 1, 3, 4 and 8 first: a mistake there causes a bad or missing release that cannot be undone.

1. **Release tool and order.**
   - Run the existing `pnpm release:all`, not a custom publish loop. It keeps the order (web-components, then React and Vue), the version rules and the changelogs.
   - React and Vue must be published by pnpm, which rewrites `workspace:*` to exact versions. Plain `npm publish` leaves `workspace:*` in the published manifest and breaks consumers.
2. **Git and branch.**
   - Check out `develop` by name (not a detached HEAD) with full history and all tags (`git fetch origin --tags`). A shallow clone or missing tags gives the wrong version.
   - Superseded: PRs now target `develop`, so there is no merge from `release/current`. Make sure the tagged commit is exactly `origin/develop` before releasing (see "Meeting outcome").
   - `requireBranch` is `release/current` in each `.release-it.json`. It must change to `develop` (a repository change on our side) or be overridden with a flag.
   - The service account needs push rights for commits and tags on `develop`, and a git identity.
3. **No loops, no races.**
   - One release at a time on `develop` (concurrent builds disabled).
   - release-it pushes up to four `chore(release)` commits and tags per run. The pipeline must not re-trigger on those commits, those tags or its own merge commits.
4. **Registry and credentials.**
   - A generated `.npmrc` points the `@pxglobal` scope at CodeArtifact, and the token comes from `aws codeartifact get-authorization-token` on every run (it expires, 12 hours by default).
   - CodeArtifact versions are immutable, so a version can never be published twice. Use a test repository first.
5. **Environment.**
   - Node 26 (the Jenkins image; the repository builds, lints and tests on 26.13.1). pnpm 12.18.0 through corepack. `pnpm ci` with `HUSKY=0`.
   - Behind a proxy with a custom CA, pnpm 12 ignores `NODE_EXTRA_CA_CERTS` and needs its own certificate setting (see `RELEASING.md`).
6. **Gates before publishing.** The Job 1 steps (see "Jobs and commands"): `pnpm ci`, build, then lint (it needs the generated types), the format check, the unit tests with coverage (80% thresholds), `pnpm peers check` and `pnpm validate:all`. Any failure blocks the publish. Do not share or persist a turbo cache across builds, or build with `TURBO_FORCE=true`.
7. **Trigger.** Superseded: the release is triggered by a tag pushed on `develop` (see "Meeting outcome"). Earlier proposal: manual by default, with parameters (`INCREMENT`, `SCOPE`, `DRY_RUN`, `DEPLOY_STORYBOOK`), restricted to a few roles, with a dry run available. Not a release on every merge, because the squash PR title decides the version and nothing enforces it.
8. **Failure handling.**
   - Publish happens before commit, tag and push. A failed push after a successful publish leaves a package published with no tag, and the next run fails on the existing version. It needs an alert and a documented recovery.
   - A failed run can leave an uncommitted version bump, so the job must start from a clean checkout.
9. **Storybook.** Pending, not in the first job. When added: deploy after a successful release (`pnpm deploy:docs`), with `CHROMATIC_PROJECT_TOKEN` as a Jenkins credential.
10. **Publishing rights.** Decide who can publish to CodeArtifact (only the Jenkins role?) and what the break-glass path is.

## Goal

Agree with DevOps how Jenkins will run unit tests and publish all packages to CodeArtifact, with `develop` as the artifact branch, without losing what the current manual release guarantees: the publish order, versions that follow the changes, and one tag per released package.

## Current state

- `origin/develop` was created on 2026-11-23 at `4096b632`. On 2026-11-24 it was fast-forwarded to `2eeb04c7`, the same commit as `origin/release/current` (it included the text-editor merge and the four `chore(release)` commits of that day). The latest tag of each package is now reachable from `develop`. It is not the default branch yet. Since PRs now target `develop`, it replaces `release/current` at the cutover (plan task T20); anything merged into `release/current` before then must be synced into `develop` again.
- `release/current` is the working branch where PRs merge. `main` exists but is stale (0 commits ahead, 1,749 behind) and is not used.
- No repository change has been made for the pipeline: no `.npmrc`, no registry setting, and every `.release-it.json` still has `requireBranch: release/current`.
- All packages publish to the default registry (npmjs.com) today. `RELEASING.md` covers that manual process.

## DevOps position (from their reply)

For all new AWS-based projects they use `develop` as the main branch, with a git tag defining the version of the artifact. The pipeline can run unit tests from other branches, but the artifact is created from `develop`. Their commitment: run the full unit tests and publish all packages, nothing more.

## How the current release works

| Aspect | Today |
| --- | --- |
| Command | `pnpm release:all`: `pnpm --filter "./packages/*" --workspace-concurrency=1 run release`, which runs `release-it` in each package, one at a time |
| Order | web-components, then React and Vue. It comes from the workspace dependencies (`workspace:*`), not from a hand-written list |
| Version | One bump per package from the conventional commits since that package's last tag. The highest level wins. A package with no releasable commit prints "No new version to release" and is skipped |
| Steps per package | build (and the custom-elements check), bump and changelog, publish, commit, tag, push |
| Publish tool | React and Vue publish with pnpm (`publishPackageManager: pnpm`), which rewrites `workspace:*` to the exact version. React and Vue run `validate:pack` first (a `prerelease` hook) |
| Branch lock | Each `.release-it.json` has `"requireBranch": "release/current"` and `"requireCleanWorkingDir": true` |
| Tag | `tag: latest` on publish, and a git tag `@pxglobal/<package>@<version>` per released package (64 tags today) |
| Commit message | `chore(release): * release @pxglobal/<package> v<version>` |
| Push | `--follow-tags --no-verify` straight to `origin` on `release/current` |
| Order of effects | Publish first, then commit, tag and push. A failed push leaves a published package without a tag |
| Changelog | Generated per package with Bitbucket links by `scripts-boreal/bin/link-changelog-heading.js` |
| Trigger | Manual. The CD diagram says the manual trigger is the gate, not an automatic run on merge |

### What the tags do today

1. **Anchor for the next version.** release-it finds the last tag of each package (`tagMatch: @*/boreal-<package>@*`) and looks at the commits since then. A missing tag makes the dry run propose a wrong version.
2. **Changelog range and links.** The compare link is built from the previous and the new tag.
3. **Version to commit mapping,** used for recovery and for `RELEASING.md` check 7.
4. Nothing else consumes them today, because there is no CI yet.

## What was learned from the AWS project (`reactjs_unified_portal`)

- It is an application, not a library. The infrastructure builds three tarballs (QA, staging, production), uploads them to S3, and a Python script switches CloudFront distributions (blue/green style). There is no package publishing and no CodeArtifact usage there.
- **Branches:** PRs merge to `release/current`. A Jenkins service account then creates "Merge branch release/current into develop" commits. `develop` is fed by the pipeline.
- **Versioning (verified in the history):** `VERSION.txt` holds the release line, a monthly counter (`14.11`). Jenkins moves it once a month near month end, in a commit that also resets `BUILD.txt` to 1 (for example `jenkins: Updating to 14.11.1` on 2026-10-26: `VERSION.txt` 14.10 to 14.11, `BUILD.txt` 8 to 1). After each build Jenkins commits `jenkins: Updating to 14.11.9`, which changes only `BUILD.txt` (+1). No human edits either file. `package.json` stays at `0.1.0` and is not used. The artifact name is `VERSION-BUILD` (`14.11-9`), built by `buildspec.yml`.
- **Tags (verified with `git ls-remote`):** monthly `cut-*` tags exist on the remote up to `cut-14.11`. They point to Jenkins commits. `cut-14.10` is on `14.10.4`, not the last 14.10 build (`14.10.8`), while `cut-14.11` is on the latest build `14.11.9`. How and when the tag is created or moved is not visible from the repository. The local clone only looked stale because its tags were not fetched.
- **Node and certificates:** Node 24.21.0 (Dockerfile and `.nvmrc`). The Dockerfile sets `npm config set cafile ./docker/cert_Palo_Alto.crt`, so traffic goes through a proxy with its own CA.
- **Not visible:** there is no Jenkinsfile in the repository, so the job logic (bump, merge, tag, triggers, loop prevention) is unknown.
- **Caveat:** the portal infrastructure was read only in part (the deploy scripts and the Lambda files were not read in full).

## Proposal for boreal-ds (superseded in part: PRs now target `develop` and the trigger is a tag)

```mermaid
flowchart LR
  PR[PR merged to release/current] --> T[Jenkins: unit tests and gates]
  T --> M[Jenkins merges release/current into develop]
  M --> R{Manual trigger}
  R --> E[pnpm release:all on develop]
  E --> P[Publish to CodeArtifact in order: web-components, react, vue]
  P --> C[release-it commits and tags on develop]
```

1. PRs keep targeting `release/current`. Jenkins keeps `develop` in sync by merging `release/current` into it, as in the other AWS project.
2. Tests run on every PR and every branch push (DevOps already supports this).
3. The artifact is produced on `develop` by running the existing `pnpm release:all`, with the registry and the token overridden for CodeArtifact. This keeps the order, the `workspace:*` handling and the changelogs.
4. release-it creates the version, the commit and the per-package tag on `develop`.
5. The release is a manual trigger (a button with a dry-run option), not a run on every merge.

### Why release-it and not a version counter

- A library's version is a contract. A counter bumps the patch on every build, so a breaking change and a typo fix look the same, and someone must raise the line by hand.
- There are four packages with independent versions (web-components 0.16.0 or later, React and Vue 0.17.0 or later). A single counter means lockstep versioning and a version reset.
- Changelogs and package-scoped tags would be lost, or release-it would still be needed for them.
- The decision to use release-it is recorded in ADR 0013 (Accepted 2026-10-01, implemented, two real releases).

### Alternatives if Jenkins must not use release-it

| Option | Trade-off |
| --- | --- |
| Changesets | A changeset file per PR. Handles order and `workspace:*`. It was Option B in the ADR and needs a workflow change and a release config rewrite. The files cannot be enforced in the pipeline |
| semantic-release | Built for one package per repo. Monorepos need extra plugins. Publishes on every merge |
| Nx or Lerna release | A new tool with the same conventional-commit logic underneath |
| Custom script in `scripts-boreal` | The most work and risk, because it re-implements release-it |
| Jenkins counter (the portal's pattern) | Simplest for Jenkins. Versions stop reflecting the changes |

## Questions for DevOps

Status after the meeting: **answered** 1 (`develop` is the integration branch), 2 (release-it through `pnpm release:all`), 3 (a tag on `develop` triggers the release), 7 (Node 26) and 12 (CodeArtifact only). **Superseded:** 14 and 18 (there is no manual parameterized job; the tag is the trigger) and 15 (Storybook is pending). **Still open:** 4, 5, 6, 8, 9, 10, 11, 13, 16 and 17, and the portal questions 19 and 20. Open points A to I above are the shorter list to send, and the plan's task T1 tracks every answer.

1. **Purpose of `develop`:** only the place where artifacts are built, or the new integration branch where PRs merge? Who merges `release/current` into `develop` and when?
2. **Can Jenkins run `release-it`** (through the existing `pnpm release:all`) instead of its own version bump?
3. **Trigger:** is it acceptable that releases are manual (a button) and that every merge only runs tests? We do not want a release per merge (see "Release per merge" below).
4. **Loop and race protection:** how does the pipeline avoid re-triggering on the `chore(release)` commits and tags that release-it pushes, and on its own merge commits? Can concurrent builds on `develop` be disabled?
5. **Tags:** can their tooling work with one tag per package (`@pxglobal/boreal-react@0.17.0`)? Does anything derive the artifact version from a tag? If so, it must read the version from `package.json`.
6. **Test repository:** is there a CodeArtifact test repository we can publish to first? Versions are immutable.
7. **Node and pnpm on the agents:** Node `^24.15`, 22.22.2 or later, or 26 (the repository pin is 22.23.3), pnpm 12.18.0 through corepack. Which Node does the build image use?
8. **Proxy and certificates:** is there a custom CA on the agents (the Palo Alto certificate in the other project)? pnpm 12 ignores `NODE_EXTRA_CA_CERTS`, so the certificate needs the pnpm setting documented in `RELEASING.md`.
9. **Credentials:** how is the CodeArtifact token provided? It is temporary (12 hours by default) and must be fetched on each run.
10. **Rights:** does the service account have push rights (commits and tags) on `develop`, and do the branch permissions allow it?
11. **Failure alerts:** can a failed push after a successful publish alert someone? It leaves a published version without a tag, and the next run fails because the version already exists.
12. **Does real release publishing** also move to CodeArtifact, or does public npm stay the release target? Our proposal: CodeArtifact only, because Jenkins cannot publish cleanly to public npm (see "Public npm is not a release target"). If both, the job needs two registries and two sets of credentials.
13. **Jenkinsfile:** can we see one for a project that publishes npm packages to CodeArtifact?
14. **Parameterized job:** can Jenkins offer a manual job with parameters (`INCREMENT`, `SCOPE`, `DRY_RUN`, `DEPLOY_STORYBOOK`) and restrict who can run it?
15. **Storybook:** can the same job run `pnpm deploy:docs` after a successful release, with `CHROMATIC_PROJECT_TOKEN` stored as a Jenkins credential?
16. **Who can publish to CodeArtifact?** Only the Jenkins role, or also named people? This decides whether a laptop release stays possible.
17. **Break-glass path:** what is the way to release when Jenkins is down or an urgent fix is needed?
18. **Dry run and approval:** can the dry run be a mode of the same job, with an optional approval step before the real publish?
19. **The `cut-*` tags in the portal:** what creates them, and when? Are they created once per release line or moved to a later build? (`cut-14.10` sits on `14.10.4` while the last 14.10 build was `14.10.8`, and `cut-14.11` sits on the latest build `14.11.9`.)
20. **The monthly bump of `VERSION.txt`:** is it on a schedule or triggered manually, and who decides the next release line?

## What Jenkins must handle (requirements)

1. A full clone with all tags (`git fetch origin --tags`). A shallow clone without tags makes release-it compute the wrong version.
2. Check out `develop` by name and pull it. A detached HEAD fails release-it's branch check.
3. Non-interactive mode (`--ci`), with a CodeArtifact token and no 2FA prompts.
4. Git identity (name and email) configured on the agent.
5. Push rights for commits and tags on `develop`.
6. No concurrent release runs on the same branch.
7. A rule to ignore builds from `chore(release)` commits and the release tags.
8. Registry and token overrides without editing the repository: a generated `.npmrc` (or the `NPM_CONFIG_*` variables) that points the `@pxglobal` scope at CodeArtifact. `"access": "public"` in `publishConfig` is ignored by CodeArtifact.
9. Snapshot publishing is out of scope. For rehearsals only, the overrides are CLI flags: `--no-git.commit --no-git.tag --no-git.push` and a prerelease increment. `--git.requireBranch` and `--npm.tag` are not needed once `requireBranch` is `develop` and the dist-tag is `latest`.

## Release per merge: expected behavior

Not recommended for now.

- Each merge would run `release:all`. Only packages with releasable commits (`feat`, `fix`, `perf` or a breaking change) get a version. `docs`, `chore`, `style`, `test` and `build` merges end with "No new version to release" and publish nothing.
- Every `feat` or `fix` would release. Per the ADR a web-components change is orchestrated with the wrappers, so one PR could publish up to three packages (a commit and a tag each).
- Risks: version churn for consumers, no human gate on breaking changes (the CD diagram says the manual trigger is the gate), and PR titles decide the bump with no automated check (Bitbucket generates the squash commit). A wrong title would silently publish the wrong version, and versions cannot be reused.
- More commits and tags on `develop` raise the loop, race and publish-but-push-failed risks.

| Event | Jenkins does |
| --- | --- |
| PR or any branch push | Validation job (Job 1), no publish |
| Merge to `develop` | Validation job again on the merge commit |
| Release tag pushed on `develop` | Release job (Job 2): `pnpm release:all`, publish to CodeArtifact |

A scheduled release (for example weekly) is a middle option that batches changes and keeps a review step.

## Version continuity: continue, never reset

- The versions already published and recorded in the tags are the baseline. CodeArtifact versions are immutable and registries need ever-increasing versions, so a "reset" would break `latest` and range resolution. The only natural reset is semver's own (a minor bump zeroes the patch).
- release-it needs no counter or version file: it reads each package's last tag (`tagMatch`) and `package.json`, reads the conventional commits since that tag in the package's paths (the highest level wins), writes the new version, updates the changelog, publishes, then commits and tags. A package with no releasable commits is skipped. The pre-1.0 setting (`preMajor: true`) is already configured.
- It is automatic only if: all tags are fetched (full clone with `git fetch origin --tags`), the last tag matches `package.json` (`RELEASING.md` check 7, run it once on `develop` before the first Jenkins release), and the tags are reachable from `develop` (they are, because `develop` was cut from `release/current`).
- Stays manual: the 1.0.0 decision, the first release of a package that has no tag (it needed `--increment=minor` for Vue), and a wrong or missing conventional commit title (the squash title is generated by Bitbucket and not enforced).

## Bumping to 1.0.0 with Jenkins

- It is a deliberate team decision. The pipeline must not do it on its own, and release-it will not do it automatically while `preMajor` applies.
- Mechanism: release-it accepts an explicit increment or version: `release-it major --ci` or `release-it 1.0.0 --ci`, run per package (for example `pnpm --filter @pxglobal/boreal-web-components exec release-it 1.0.0 --ci`). After 1.0.0, breaking changes bump the major automatically.
- With a tag trigger there are no job parameters, so this needs the route decided in problem 4 of the meeting outcome (a tag name that encodes the increment, or a second manual job), for example an `INCREMENT` with the values `auto` (default), `patch`, `minor`, `major` or an explicit version. An explicit increment applied to every package would also release packages with no commits, so scope it: one package, or only the web-components stack (`release:wc-stack` exists and excludes apps and examples).
- Decide first whether web-components, React and Vue move to 1.0.0 together (the wrappers follow web-components per ADR 0013) and whether style-guidelines moves with them.
- Always run the dry run first and compare the proposed version. Whether flags pass through `pnpm release:all -- <flags>` is not tested.

## Manual trigger (superseded: the trigger is a tag pushed on `develop`)

Yes, the job should be manually triggerable, and manual should be the default trigger (see "Release per merge"). Cases that need it: the 1.0.0 bump, recovery after a publish whose push failed, a hotfix, a dry run, re-running after a failed package (a package already released has no new commits after its tag, so it is skipped), and a scheduled or batched release.

Suggested job parameters:

| Parameter | Values |
| --- | --- |
| `INCREMENT` | `auto` (default), `patch`, `minor`, `major`, or an explicit version |
| `SCOPE` | all packages (default), web-components stack, or one package |
| `DRY_RUN` | yes or no; `yes` runs the dry run and publishes nothing |
| `DEPLOY_STORYBOOK` | yes (default) or no |

The branch stays fixed to `develop`. Only a restricted set of roles should be able to run the job, because a release cannot be undone (versions are immutable).

## Manual release with Jenkins: the job is the manual path (superseded in part: the person triggers it by pushing a tag)

"Manual release" should mean manually triggering the Jenkins job, not running release-it on a laptop as today. CodeArtifact credentials are one reason, not the only one.

Reasons:
1. **Credentials.** CodeArtifact tokens are temporary (12 hours by default) and come from AWS IAM (`aws codeartifact get-authorization-token`). Publishing is usually limited to the pipeline's IAM role. If DevOps restricts it that way, a laptop release is impossible by design.
2. **One release owner.** `RELEASING.md` warns that two releases from the same branch can race and create duplicate release commits and tags. One job with concurrency disabled removes that.
3. **Push rights and environment.** The job has the service account's push rights to `develop`, the right Node, pnpm 12 and certificate setup, and fresh tags.
4. **Audit trail.** The Jenkins log records who triggered what, with which parameters.

Flow:
1. PRs merge to `develop`. The validation job runs on the PR and on the merge.
2. A person rehearses locally with the canonical dry run (no credentials needed) and reads the proposed versions.
3. The team pushes the release tag on `develop`.
4. The job checks that the tag matches the pattern and that `origin/develop` is the tagged commit, checks out `develop` with tags, installs, runs the gates, fetches the CodeArtifact token, runs `pnpm release:all`, and pushes the commits and tags.
5. Verification: `npm view` against CodeArtifact and the tags. Storybook is not part of the first job.

What stays in the repository: the scripts. Jenkins runs `pnpm release:all`, so the order, the `workspace:*` handling and the changelogs are the same. Dry runs also stay local, because they need no registry credentials (`--no-npm.publish`, the command is in `RELEASING.md`).

`RELEASING.md` follow-up: it says a laptop release stays available as the exception path (pipeline down, urgent fix, finishing a partial release, forcing 1.0.0, rehearsals, debugging). That only holds if some people keep publish rights. If CodeArtifact publishing is limited to Jenkins, those cases become "run the job with parameters" and the document needs revising. Public npm publishing, if it continues, is a separate question.

### If `release:all` runs locally after the switch to `develop`

This is how release-it behaves with the current configuration and `RELEASING.md`. It was not run.

| Where it runs | What happens |
| --- | --- |
| On `release/current` | Fails right away at the branch check (`requireBranch`), nothing changes |
| On `develop`, default npm config, with npm credentials | Publishes to public npm (not CodeArtifact), then commits, tags and pushes to `develop` |
| On `develop`, default npm config, no npm credentials | Fails at the publish step |
| On `develop`, CodeArtifact `.npmrc` but no publish permission | Fails at the publish step (401 or 403) |
| On `develop`, CodeArtifact `.npmrc` and permission | Works like the Jenkins job. It does not deploy Storybook (only `release:publish` does) |

Details:
- The web-components build and the custom-elements check run first, and React and Vue run `validate:pack` (about a minute each) even when a package is then skipped.
- The version comes from the local tags and commits. Without fetched tags the proposed version is wrong. A dirty tree or a missing upstream also fails the checks.
- Publish happens before the commit and tag. A failed publish typically leaves the version bump and changelog uncommitted (check `git status` and discard them). The run stops at the first failing package.
- The push is `--follow-tags --no-verify` straight to `develop`. Without push rights, or with a protected branch, the push fails after the publish and leaves a published package without a tag.

The two real dangers:
1. **A local run publishes to the wrong registry.** With default npm settings, a successful publish goes to npmjs.com, and release-it still commits, tags and pushes the same version to `develop`. The next Jenkins run finds no releasable commits ("No new version to release"), so that version never reaches CodeArtifact even though the tag says it was released.
2. **Racing Jenkins.** A run at the same time as the job creates duplicate release commits and tags.

Mitigations:
- Use `--dry-run` locally (command in `RELEASING.md`). It needs no credentials and publishes nothing.
- A guard in the release scripts refuses to run unless the pipeline's variable is set (plan task T14; proposal: `JENKINS_URL`, which Jenkins sets on every build; DevOps to confirm). A `--dry-run` still works without it.
- Limit CodeArtifact publish permission to the Jenkins role (question 16).

### Retiring local publish rights on public npm

Open point, to settle after the decision on where releases are published (question 12). Recommended order:
1. Confirm that Jenkins publishes to CodeArtifact successfully (steps 1 to 5 of the test sequence).
2. Then reduce the npm side: remove individual write and publish access to the `@pxglobal` packages, revoke automation or granular tokens, keep two owners for break-glass, and keep 2FA required.
3. Do not unpublish anything. Deprecating published versions (`npm deprecate`) only makes sense once consumers have a real replacement, because it prints a warning on every install.
4. Removing npm rights does not control CodeArtifact. That is AWS IAM (question 16), so both registries need their own control.
5. If public npm stays a release target (it is public for alpha), do not remove the rights. Instead decide whether Jenkins also publishes there, with a scoped token (see the `RELEASING.md` section on tokens).

## First CodeArtifact release: versioning and earlier versions

> Decided 2026-11-25: no earlier versions are copied, so the backfill options below are not used. The versioning and consumer-resolution points still apply, and the first-release rule is in "First release: dry-run findings".

- release-it computes each version from the git tags and `package.json`, not from the registry. An empty CodeArtifact repository does not change the numbers: the next versions continue from the last tags (web-components 0.17.0, react and vue 0.18.0, style-guidelines 0.15.0 as of 2026-11-24), provided the tags are reachable from `develop`.
- Tags are repository-wide refs, so they do not need syncing. They only need to be reachable from `develop`. As of 2026-11-24 `release/current` is 5 commits ahead of `develop` (the text-editor merge and the four `chore(release)` commits), and the latest tag of each package is reachable from `release/current` but not from `develop`. Merge `release/current` into `develop` before the first release on `develop`, or release-it computes versions that were already published. After the switch, new release commits and tags live on `develop` and never flow back, so `release/current` lags (versions, changelogs, `git describe`).
- The catch is what consumers can resolve. CodeArtifact holds only what was published to it. The wrappers pin web-components at an exact version (`workspace:*` becomes exact at publish), pre-1.0 caret ranges are narrow (`^0.17.0` means `>=0.17.0 <0.18.0`), and a package with no releasable commits is skipped, so `latest` may not exist in CodeArtifact for every package after the first run.
- The version tags to backfill are few: 19 (web-components 5, react 6, vue 6, style-guidelines 2), starting at 0.14.0.

| Option | What it takes | Notes |
| --- | --- | --- |
| Upstream to npmjs | CodeArtifact repository with an external connection to public npm | No republishing. CodeArtifact package origin controls can stop it from pulling a package name from upstream once the same name is published internally. DevOps must confirm |
| Republish the tarballs | `npm pack` then `npm publish <tarball>` to CodeArtifact, in dependency order | At most 19 versions, a short script, no git changes, no release-it. Publish old versions with `--tag backfill`, then set `latest` on the newest |
| Baseline only | Publish just the current latest of each package the same way | Enough if there are no real consumers yet |
| Start fresh | Nothing in advance | The first Jenkins release must publish all four packages so each has a `latest`. A consumer pinned to an older version breaks |

Suggested: baseline only, or a full tarball backfill to keep the history.

Questions for DevOps: does the CodeArtifact repository have an upstream to npmjs, what are its package origin controls, and who runs the backfill?

## CEM comparison script

`packages/boreal-web-components/scripts/check-cem-changes.ts` (the `before:init` hook of web-components) compares the local `custom-elements.json` with the published one and prints breaking and feature changes. It is informational: any error (404, HTTP error, network error, failed comparison) prints a "skipped" line and continues.

- The source is hardcoded: `https://unpkg.com/<package>@<dist-tag>/custom-elements.json`. unpkg only mirrors public npm, so it can never see CodeArtifact, and there is no setting to change it.
- After the switch it would keep comparing against the last version published to public npm, and unpkg may not be reachable from the agents (then it skips).
- To use CodeArtifact the script must get the tarball and extract `package/custom-elements.json`, because CodeArtifact does not serve single files. The simplest way is `npm pack @pxglobal/boreal-web-components@<tag>` through the CLI, which reuses the `.npmrc` registry, token, proxy and certificate settings that Jenkins already generates. About 20 lines plus an update of `check-cem-changes.spec.ts` (it mocks `fetch` today), keeping the skip-on-error behavior.
- Low priority. Decide after the release target is settled. On the first run with an empty CodeArtifact repository it gets "not found" and skips.

## Public npm is not a release target (proposed)

Rationale: Jenkins cannot publish cleanly to public npm. `RELEASING.md` describes staged publishing that needs a person's passkey or 2FA, and bypass-2FA tokens that end around January 2027. Trusted publishing from CI needs a supported CI provider.

Consequences to check or handle:
1. **Consumers.** CodeArtifact is private and needs AWS credentials (tokens expire, 12 hours by default). Confirm that nobody outside the company depends on public npm. The library is public for alpha, and the CD diagram plans a Library CDN for enterprise clients with npm registry restrictions. That channel is separate from CodeArtifact.
2. **Existing public versions stay.** Do not unpublish. `npm deprecate` with a pointer to CodeArtifact is optional and affects every install, so only once consumers have a working replacement.
3. **Documentation.** `RELEASING.md` (staged publishing, tokens, `0.0.0-stage` placeholder), `README.md` and `CONTRIBUTING.md` mention public npm, and the install instructions must show the CodeArtifact scope registry and the login step. `publishConfig.access: public` is ignored by CodeArtifact.
4. **CEM script** (previous section).
5. **Break-glass.** Without a public npm path, the emergency route is CodeArtifact only (questions 16 and 17).
6. **Future public distribution** would be a separate decision, for example an occasional manual publish or a CI provider with trusted publishing.

## Storybook deployment: after the release

Deploy Storybook after the release finishes, and only if it succeeded.

- Today `release:publish` is `pnpm run release:all && pnpm run deploy:docs`, so the repository already runs them in that order. `RELEASING.md` step 4 deploys Storybook after the release, and its checklist expects the Welcome page and "What's new" to show the new version.
- `deploy:docs` runs its own build (`turbo run build --filter=@pxglobal/boreal-docs...`) and then Chromatic. The build does not depend on the published packages (the docs app uses `workspace:*`), so it does not need to wait for CodeArtifact. It does need the release commit, because the version shown on those pages is written by release-it in the release commit. A Storybook built before the release shows the old version.
- Do not deploy if the release failed or left a package half-released. Skip the deploy when no package was released, to avoid an unneeded Chromatic build.
- Jenkins needs `CHROMATIC_PROJECT_TOKEN` as a credential (never committed). Today it is read from a local `.env`. `dotenv -- <command>` runs without a `.env` file and passes the environment through (checked on 2026-11-25), so a Jenkins credential works as is.
- The CD diagram (`pxg-cd-diagram-v3.md`) shows Storybook as a parallel output of the release job, not as part of the publish.

## Risks to raise

| Risk | Mitigation |
| --- | --- |
| Pipeline re-triggers on release-it's own commits and tags, or runs two releases at once | Disable concurrent builds, skip release commits by author, trigger only on a tag pattern that excludes `@pxglobal/*`, fail unless `origin/develop` is the tagged commit |
| Per-package tag names (`@scope/name@version`) break tag filters or version inference | Confirm in the Jenkinsfile; read the version from `package.json` |
| Same version published twice (CodeArtifact versions are immutable) | Test repository first; release-it skips packages with no new commits; alert on a failed push after publish |
| Missing tags or a shallow clone give a wrong version | Full clone with `git fetch origin --tags`; run the dry run first |
| Detached HEAD fails the branch check | Check out `develop` by name |
| `release/current` versions go stale if releases happen on `develop` | Decided: `develop` is the single branch and `release/current` is retired at the cutover (plan task T20) |
| Custom CA breaks installs and publishing with pnpm 12 | Configure the pnpm certificate setting from `RELEASING.md` |
| Node older than the package floors on the build image | Resolved: the image is Node 26 |
| pnpm 12 on Windows is unverified | Tell DevOps if any agent is Windows |
| A turbo cache hit leaves the React and Vue builds without generated sources | No shared or persisted turbo cache across builds, or `TURBO_FORCE=true`; repository fix in plan tasks T3 and T4 |
| The first validation run is red because `format:check` already fails in `react-testapp` | Plan task T2 before the job goes live, or filter the workspaces as in Job 1 step 4 |
| The first release publishes a wrapper pinned to a web-components version that is not in CodeArtifact | The first release must include a releasable web-components change (plan task T18) |
| release-it's npm preflight (`npm whoami`) fails against CodeArtifact | `npm.skipChecks: true` (plan task T6), confirmed in the rehearsal |

## Gates the pipeline should run (superseded by "Jobs and commands"; kept for the baseline numbers)

In this order, from the repository root:

1. `pnpm ci`
2. `pnpm build` (before lint: type-aware lint needs the generated Stencil types, otherwise it reports thousands of "type could not be resolved" errors)
3. `pnpm lint` (0 errors; warnings are at 9 for docs and 50 for web-components)
4. `pnpm peers check`
5. `pnpm --filter @pxglobal/boreal-web-components test:coverage` (80% thresholds; current numbers about 93 / 86 / 93 / 95 and 395 suites with 5,813 tests on the text-editor branch)
6. `pnpm validate:all` (consumer simulation for React and Vue; needs a clean committed tree)

Dependency policy to be aware of: the lockfile is committed and must stay in sync, `minimumReleaseAge` is one day, and production audit findings at high or critical severity have a two-week target. The pre-push and commit-msg hooks do not run in CI, and commits follow `type(scope): TICKET-ID description` with the scope required.

## How to test the job (in order, safest first)

1. **Read-only run.** Checkout, install, build, lint, tests. Nothing is published or pushed.
2. **Dry run.** Per package: `pnpm --filter <package> exec release-it --dry-run --ci --no-git.requireCleanWorkingDir --no-git.requireUpstream --no-npm.publish`. Check that the proposed versions match expectations (see `RELEASING.md`).
3. **Rehearsal** on a throwaway branch cut from `develop`, with a throwaway tag that matches the release pattern, against a CodeArtifact test repository (plan task T19). A prerelease increment (for example `--preRelease=test`) keeps the rehearsal versions out of the real series; it is for the rehearsal only. Expect the order web-components, React, Vue.
4. **Verify the result.** `npm view @pxglobal/boreal-react@<version> dependencies` against the CodeArtifact registry shows an exact `@pxglobal/boreal-web-components` version, not `workspace:*`. Check the tags and the `chore(release)` commits, and that the pipeline did not re-trigger.
5. **First real run** on `develop` with the real repository.

Open point to verify during step 3: whether flags passed through `pnpm release:all -- <flags>` reach each package's `release-it` and whether the three `.release-it.json` files accept the same overrides. It was not tested.

## Repository changes

Superseded by the list in "Changes on our side" and by the plan `ai-work/plans/EOA-18870-jenkins-develop-release-pipeline.md`. Verified since: there are four `.release-it.json` files (web-components, react, vue and style-guidelines). Not in the repository: the CodeArtifact `.npmrc` and token (generated by Jenkins; the repository does not hardcode the CodeArtifact URL), and tag handling on the DevOps side. DevOps confirmed that release-it runs on `develop` through `pnpm release:all`.

## Decisions to record

| Decision | Outcome | Owner |
| --- | --- | --- |
| Purpose of `develop` (artifact branch only, or integration branch) | Integration branch: every new PR targets `develop`, no more `release/current` (decided 2026-11-25) | Team and DevOps |
| Versioning source (release-it, or another tool) | release-it, through `pnpm release:all` (decided 2026-11-25) | Team and DevOps |
| Release trigger (manual, scheduled, or per merge) | A tag pushed on `develop` by the team. Pattern still to define (proposal: `release-YYYY-MM-DD`, excluding `@pxglobal/*`) | DevOps |
| Where real releases are published (CodeArtifact, public npm, or both) | CodeArtifact only; no earlier versions copied (decided 2026-11-25) | Team and DevOps |
| Loop and race protection | Open: distinct tag pattern, skip release commits by author, one release at a time, fail unless `origin/develop` is the tagged commit (plan task T1, rows 1 to 5) | DevOps |
| Tag format and what reads it | Open: release-it keeps `@pxglobal/<package>@<version>`; the trigger tag pattern is open (plan task T1, row 1) | DevOps |
| Test repository and test plan owner | Open: CodeArtifact test repository from DevOps (plan tasks T1 row 10 and T19) | DevOps |
| Node image and pin | Node 26 on Jenkins, and the repository pin moves to 26.13.1 with the `engines.node` range unchanged (decided 2026-11-25); plan tasks T13 and T13b (`@types/node`) | Team |
| Storybook deployment | The Jenkins stage is pending, outside the first scope; the repository side is plan task T17 | Team |
| Plan scope | All 27 tasks are in scope, including the optional and deferred ones (T14 to T17); T13e is deferred (decided 2026-11-25) | Team |
| Release tag pattern | `release-YYYY-MM-DD` agreed (excluding `@pxglobal/*`); typo protection decided (2026-11-25): a strict regex and a notification in Jenkins (DevOps), plus the `pnpm release:tag` helper and a pre-push check in the repository (plan tasks T14b and T14c) | Team and DevOps |
| Exceptional releases | Only forcing a version (the first stable `1.0.0`, a release candidate); a one-package release needs no special route. Define the procedure when `1.0.0` is decided (confirmed 2026-11-25) | Team |
| Who pushes release tags | Release leads (the `release-management` group already exists in Bitbucket), documented in `RELEASING.md`; Bitbucket cannot restrict tags (the branch permissions page lists branches, branch types and patterns only) | Team |
| Release commits skip the validation job | Built-in `when { not { changelog '^chore\\(release\\):.*' } }` or an author check, no plugin; `[skip ci]` marker stays as an extra | DevOps |
| PR title check | If the branch-source plugin is missing: `commitlint --from HEAD~1 --to HEAD` on `develop` builds, a PR template reminder, and the release job fails on non-conventional commits since the last tag | DevOps and team |
| PR job includes `pnpm validate:all` | Yes (decided 2026-11-25) | Team |
| Who can publish to CodeArtifact, and the guard variable | Open: ask DevOps; the guard (T14) uses `JENKINS_URL` once confirmed | DevOps |
| Bitbucket settings (seen 2026-11-25) | The default branch is already `develop`. The branching model's Development branch still reads `release/current` (inherited from the project settings): set it to the default branch with custom settings for this repository. Branch permissions (seen 2026-11-25): only an inherited rule on `master` (no history rewriting, no deletion; `release-management` exempt from deletion), nothing on `develop`, so release-it's direct push works today. Merge checks: Minimum approvals enabled; Minimum successful builds disabled (enable it once the validation job reports status); the External Merge Check Hook plugin is installed (disabled). Merge strategies (seen 2026-11-25, custom settings): Squash is the only strategy enabled and the default; the fast-forward-only variants are off, so a PR can merge while out of date with `develop`, which is why the validation job runs again after each merge. The commit summaries setting was not visible | Team |

## Other open items (not for DevOps)

- Closing EOA-20016 and EOA-20193 in Jira.
- pnpm 12 on Windows and the company-network certificate for publishing remain pre-adoption gates.
- The two `.worktrees/` entries for EOA-20919 that existed earlier no longer appear in `git worktree list`; they were not removed by this work.
