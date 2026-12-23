---
ticket: EOA-18870
status: in progress
created: 2026-11-25
---

# Jenkins Release Pipeline on `develop`: Codebase Changes Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use executing-plans to implement this plan task-by-task.

**Goal:** Make the repository ready for the Jenkins pipeline: `develop` as the only integration branch, a tag on `develop` that triggers `pnpm release:all`, publishing only to CodeArtifact, and a validation baseline that is green from the first Jenkins run.

**Ticket brief:** [`ai-work/tickets/EOA-18870-jenkins-develop-release-pipeline.md`](../tickets/EOA-18870-jenkins-develop-release-pipeline.md)

**Umbrella plan:** [`EOA-18870-ci-cd-pipeline-release-automation.md`](./EOA-18870-ci-cd-pipeline-release-automation.md) (P1 to P11). This plan details the codebase side of it and supersedes P6 (branch and trigger).

**Meeting notes (source of every decision and finding below):** [`ai-work/meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md`](../meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md)

**Architecture:** Two PRs, both targeting `develop`, each from its own branch cut from `develop`. The foundation PR (`chore/EOA-18870_foundation_DG`) holds the changes that do not alter the release flow and merges early: the format baseline, the turbo outputs, the CEM script, the Node pin, `@types/node`, the local-publish guard, the tag helper and `pnpm verify`. The cutover PR (`chore/EOA-18870_cutover_DG`) holds the flow change (`requireBranch`, release-it settings, the `[skip ci]` marker, documentation, agent files) and merges last, after the T19 rehearsal. Bitbucket and Jenkins work is tracked as tasks owned by the user and DevOps, so nothing is left in prose.

**Tech Stack:** pnpm 12.18.0 workspaces, Turborepo 2.11, release-it with conventional commits, Stencil, Jest (Stencil runner), Vitest, ESLint, Prettier, Node 26 on Jenkins (the repository pin moves from 22.23.3 to 26.13.1 in T13), AWS CodeArtifact, Jenkins, Bitbucket Server.

---

## Context: decisions and findings

Decisions of the DevOps meeting (2026-11-25):

1. Every new PR targets `develop`. There is no more `release/current`.
2. DevOps builds a first job that tests the installation and runs the unit tests. They wait for us to define the commands and the scenarios.
3. The release job is triggered by a tag that the team pushes on `develop`, not by a manual Jenkins build.
4. The release job runs `pnpm release:all`, so versioning and the publish order stay under release-it.

Decisions confirmed afterwards: only CodeArtifact (no public npm), no earlier versions are copied, Node 26 is the Jenkins image, Storybook deployment is pending, and `pnpm ci` is preferred over `pnpm install --frozen-lockfile`.

Decisions already taken earlier (umbrella plan, meeting 2026-10-16) that still hold: no CodeArtifact URL hardcoded in the four `package.json` files (so no `publishConfig.registry`), versions stay as today, and Storybook deployment is out of the first scope.

Verified on 2026-11-25 in a clean worktree of `origin/develop` (`2eeb04c7`):

- `pnpm ci` passes in 3.5 s. Build, lint (0 errors), peers check, web-components tests (395 suites, 5,816 tests), the other workspaces' tests and `validate:all` pass on Node 26.13.1, with the turbo cache bypassed.
- `format:check` fails only on three `react-testapp` files (`.vite/deps/_metadata.json`, `tsconfig.json`, `vite.config.ts`).
- Dry runs: nothing to release on `develop` today. A `feat` on web-components releases web-components 0.17.1 and both wrappers 0.18.1. A `fix` touching only React releases React alone, pinned to a web-components version that would not exist in CodeArtifact.
- A turbo cache hit on the web-components build leaves the React and Vue builds without their generated sources, because those outputs are written outside the package and not declared in `turbo.json`. It breaks `validate:all`, the release hooks and any wrapper build that has to run; a plain `pnpm build` where the wrapper builds are cache hits too still passes (measured in T3).

## Working agreements

- **Scope:** all 27 tasks are in scope, including T14 to T17 (T13e is deferred by the user's decision) (decision of 2026-11-25, after the plan review). T17 prepares only the repository side; the Jenkins Storybook stage stays pending by DevOps's initial scope.
- **Execution efficiency (the user's request, 2026-11-25):** the machine has 18 GB of RAM and is already under memory pressure, so heavy commands run one at a time with capped parallelism. Turbo runs with `--concurrency=2` (the root scripts accept it, for example `pnpm build --concurrency=2`); Stencil and Jest run with `--max-workers=2` (checked: the flag is accepted); no two heavy commands run at once, including a subagent running while a gate script runs; no dev server or watcher is left running. Run only the gates a task needs: a documentation change runs none; a script change runs its own spec and the lint of that package; the full web-components suite runs once, in the pre-push hook, and is not repeated by hand beforehand; unchanged things are not rebuilt again, and cached turbo results are used except for tasks about the Node version or the cache itself. Subagents get the same limits and run alone.
- **Branching:** two branches, both cut from `develop` (`git fetch` first; tell the user if `develop` moved), and two PRs, both targeting `develop`. **Foundation** (`chore/EOA-18870_foundation_DG`, merges early): T2, T3 and T4, T7 and T8, T13, T13b, T13c, T14, T14b and T14c, T15. **Cutover** (`chore/EOA-18870_cutover_DG`, merges last after the T19 rehearsal): T5, T6, T16, T9, T10 and T17 (tracked files only). T11 and T12 edit files that git excludes (`ai-docs/`, `.agents/`, `.claude/`; see the note in T11) and have no commit or PR. T1 and T18 to T21 need no PR. One commit per task on its branch; the foundation PR description lists T13, T13b and T14b because every developer feels them (Node version, types and lockfile, pre-push hook). PR titles use non-releasing types (`chore`, `build`, `docs`, `test`) so that no PR triggers a release by itself; the squash title decides the version. Decided 2026-11-25 (one branch and one PR would wait for the slowest DevOps confirmation and make a revert all-or-nothing; eight PRs add merge ceremony).
- **One commit per task**, with the message confirmed by the user before it runs. No `Co-Authored-By` trailer. Never commit `src/index.html`. Messages follow `type(scope): EOA-18870 description` and the scope is required.
- **Confirm after each task**, one task at a time. Tasks that offer several valid approaches start with a confirmation step.
- **Standard gates**, from the repository root after `fnm use` (Node 22.23.3 until T13), build before lint:
  1. `pnpm ci`.
  2. `pnpm build` leaves `git status` clean.
  3. `pnpm lint` exits 0 (warnings baseline: docs 9, web-components 50, test apps 0).
  4. `pnpm --filter @pxglobal/boreal-web-components test:coverage` passes with the 80% thresholds.
  5. `pnpm peers check` is clean.
  6. `pnpm --filter @pxglobal/boreal-web-components --filter @pxglobal/boreal-docs format:check` passes (all workspaces after T2).
  7. After the commit: `pnpm validate:all` passes (it restores manifests with `git checkout HEAD --`, so commit first).
  8. `pnpm --filter scripts-boreal test:coverage` when `scripts-boreal` changed.
- **Canonical dry run** (changes nothing, needs no credentials), per package:
  `pnpm --filter @pxglobal/<package> exec release-it --dry-run --ci --no-git.requireBranch --no-git.requireCleanWorkingDir --no-git.requireUpstream --no-npm.publish`
- **Code rules:** no inline comments, no `any`, JSDoc only on exported public API, no ticket IDs in test names.

## Risks

| Risk | Mitigation |
| --- | --- |
| The tag trigger matches release-it's own tags (`@pxglobal/<package>@<version>`) and the job loops | T1 fixes a distinct tag pattern that excludes `@pxglobal/*`; T19 rehearses it |
| `develop` moves while a release runs, so release-it's final push is rejected after the publish | The job fails unless `origin/develop` is the tagged commit (T1, T19); the team pauses merges during a release (T9, T20) |
| The first Jenkins release publishes a wrapper whose pinned web-components version is not in CodeArtifact | T18 defines the first-release rule: the first release includes a releasable web-components change |
| A cache hit on the web-components build breaks the wrapper builds in CI | T3 and T4 |
| The first Jenkins validation run is red because of the existing `format:check` failure | T2 before the job goes live |
| release-it's npm preflight (`npm whoami`) fails against CodeArtifact | T6, confirmed in the T19 rehearsal |
| The cutover leaves open PRs and local branches pointing at `release/current` | T20 retargets and announces the rebase recipe |
| `ai-docs/`, `.agents/`, `.claude/` and `ai-work/` are git-excluded, so the documentation, agent and memory updates (T11, T12) reach no PR | They are applied locally in the main checkout; the user decides how the team's copies are updated |
| The Jenkins validation job fails on the agent: runs 5 and 6 on PR-224 had Jest workers killed with SIGKILL (7 of 424 suites, then 10 of 441); every test that ran passed | T19a: worker cap, diagnostics for the agent's memory limit, one run to read the result |
| No copy of the repository, no Jenkins job variant and probably no CodeArtifact test repository, so the first real release is also the first publish test (versions are immutable) | T19c: local rehearsals, a preflight in the release job, a tried recovery for a publish without a tag, an alert request, and an explicit decision by the user and the release leads |

---

## Files to create / modify

| File | Notes |
| --- | --- |
| `examples/react-testapp/.gitignore`, `examples/react-testapp/tsconfig.json`, `examples/react-testapp/vite.config.ts`, `examples/react-testapp/.vite/**` | Modify and untrack (T2) |
| `turbo.json` and/or `packages/boreal-web-components/turbo.json`, `packages/boreal-web-components/targets/*.ts` | Modify (T3, T4), approach decided in T3 |
| `packages/*/.release-it.json` (web-components, react, vue, style-guidelines) | Modify: `requireBranch` (T5) and `npm.skipChecks` (T6) |
| `packages/boreal-web-components/scripts/check-cem-changes.ts` | Modify (T7) |
| `packages/boreal-web-components/scripts/check-cem-changes.spec.ts` | Modify (T8) |
| `RELEASING.md` | Modify (T9) |
| `README.md`, `CONTRIBUTING.md` | Modify (T10) |
| `ai-docs/diagrams/pxg-cd-diagram-v3.md`, `ai-docs/diagrams/pxg-ci-diagram-v3.md`, `ai-docs/diagrams/release-it-publish-flow.md`, `ai-docs/guidelines/{release-process,publishing-and-deployment,development-standards,scripts-boreal}.md`, `ai-docs/decisions/0013-release-tooling-release-it-vs-changesets.md` | Modify (T11; git-excluded, local only) |
| `.agents/skills/code-reviewer/{SKILL.md,scripts/pr_analyzer.py,scripts/review_report_generator.py}`, `.agents/copilot-instructions.md`, `.agents/agents/release-subagent.md`, `.agents/memory/{MEMORY.md,git-rebase-onto-after-squash-merged-base-pr.md}`, `.claude/pr-description.md` | Modify (T12; git-excluded, local only) |
| `.node-version`, `.nvmrc`, `README.md` (line 29), the CI and CD diagrams, `RELEASING.md` | Modify: the pin moves to 26.13.1 (T13) |
| `@types/node` in six `package.json` files, `pnpm-lock.yaml`, `ai-docs/templates/dependency-maintenance-ticket.md` | Modify: align with Node 26 and update the hold register (T13b) |
| `Jenkinsfile-validate`, `Jenkinsfile-release` (added by DevOps in `b10e199d` and `08d38674`), `packages/boreal-web-components/stencil.config.ts` | Modify (T19a to T19c) |
| `ai-work/meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md`, `ai-work/plans/EOA-18870-ci-cd-pipeline-release-automation.md`, `ai-work/plans/INDEX.md` | Modify (T1, T21) |

---

## Progress

| Task | Status |
| --- | --- |
| T1 Confirm the open decisions with DevOps and the team | done 2026-11-25 |
| T2 Make `format:check` green: `react-testapp` baseline | done 2026-11-25 (`1b7273af`, pushed on the foundation branch) |
| T3 Decide how the wrapper generated sources survive a turbo cache hit | done 2026-11-25 (candidate A with `$TURBO_ROOT$` paths chosen) |
| T4 Apply the turbo output fix | done 2026-11-25 (`2bc60295`, pushed on the foundation branch) |
| T5 Require the `develop` branch in the four `.release-it.json` files | done (`04325529`, committed, not pushed) |
| T6 Add `npm.skipChecks` for CodeArtifact to the four `.release-it.json` files | done in the repository (`e88d0eef`, committed, not pushed); the CodeArtifact publish is verified in the T19 rehearsal |
| T7 Read the published custom-elements manifest from the release registry | done (`03181997`, pushed) |
| T8 Unit tests for the CEM script change | done (`0085f250`, pushed) |
| T9 Rewrite `RELEASING.md` for the tag-triggered CodeArtifact flow | done (`54817637`, committed, not pushed) |
| T10 Update README and CONTRIBUTING | done in the repository (`13a7cfcb`, committed, not pushed); the install steps are verified in T19 |
| T11 Update the `ai-docs` diagrams, guidelines and ADR note | pending (final task, after the first release test) |
| T12 Update agent, skill and memory files that name `release/current` | pending (final task, after the first release test) |
| T13 Move the Node pin to 26 | done 2026-11-25 (`47702628`, pushed on the foundation branch) |
| T13b Align `@types/node` with the new pin | done 2026-11-25 (`e85a0c8a`, pushed on the foundation branch; web-components held, see T13c) |
| T13c Fix the web-components `Array.prototype.at` typing and lift the `@types/node` hold | done 2026-11-25 (`90bfb033`, option B, pushed on the foundation branch) |
| T13d Unit test for the radio group initial checked value | done 2026-11-25 (`4f1e6be1`, pushed on the foundation branch) |
| T13e Reconcile the documented browser support with what the code requires | docs part done 2026-11-25 (`03ca2db7`); the technical items are deferred until the first real consumer or 1.0 (the user decides whether they become their own ticket) |
| T14 Guard against a local publish | done (`81b54269`, pushed) |
| T14b Release tag helper and tag format check (`pnpm release:tag`, pre-push check) | done (`85f7ff20`, pushed) |
| T14c Unit tests for the release tag helper | done (`8befbf4e`, pushed) |
| T15 Root `verify` script for the validation steps | done (`11786bc9`, pushed) |
| T16 `[skip ci]` marker in the release commit message | done in the repository (`21e30638`, committed, not pushed); the Jenkins skip is verified in the T19 rehearsal |
| T17 Repository side of the Storybook deployment (the Jenkins stage stays pending) | done in the repository (`4148c8a1`, committed, not pushed); the Jenkins stage is verified in T19 |
| T18 First-release readiness check on `develop` | pending |
| T19 Jenkins handoff and acceptance with DevOps | in progress (started 2026-12-18; split into T19a to T19e below) |
| T19a Validate job runs green on the agent | pending |
| T19b Validate job aligned with the handoff | pending (after T19a) |
| T19c Release job readiness without a test repository | pending (after the cutover PR and the DevOps answers) |
| T19d Weekly checks job | pending (DevOps) |
| T19e Reconcile the Corepack statements with the observed Node 26 install | pending (needs the user's decision) |
| T20 Cutover: Bitbucket, branches and announcement | pending |
| T21 Close-out | pending |

---

## Wave 0: decisions

### Task 1: Confirm the open decisions with DevOps and the team

**Status:** done 2026-11-25 (all 11 rows answered; the DevOps confirmations that remain are carried into T19: the Jenkins tag filter and notification, the release commit skip rule, the PR title or post-merge check, `JENKINS_URL` inside the agents, the CodeArtifact publishers, and the repository and test repository)
**Executor:** main thread (no executor)
**Files:** `ai-work/meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md` (modify: decisions table), this plan (record the answers in "Context")

**Decisions to record** (each answer in the meeting file's "Decisions to record" table and in a dated line under "Context"):

| # | Decision | Proposal |
| --- | --- | --- |
| 1 | Release trigger tag pattern | `release-YYYY-MM-DD` (`-2`, `-3` for more the same day), excluding `@pxglobal/*` |
| 2 | How an exceptional release is requested (first `1.0.0`, one package) | Tag name suffix parsed by Jenkins (for example `release-major-…`), or a second manual job |
| 3 | Who may push release tags, and whether Bitbucket can restrict it | Release managers only |
| 4 | Service account may push commits and tags directly to a protected `develop` | Yes |
| 5 | How release commits skip the validation job | Skip by author (service account) in Jenkins, plus the `[skip ci]` marker in the repository (T16) as a second layer |
| 6 | Does the PR build validate the PR title (`CHANGE_TITLE` with commitlint) | Yes if the Jenkins plugin exposes it (umbrella P4) |
| 7 | Is `pnpm validate:all` in the PR job | Yes: it took about 41 s on Node 26 and covers the wrapper-generation gate of umbrella P5 |
| 8 | The job calls repository scripts or lists the commands itself | Repository script (T15); the job runs `pnpm ci` and then `pnpm verify` |
| 9 | The variable the local-publish guard (T14) checks, and who may publish to CodeArtifact | `JENKINS_URL` (Jenkins sets it on every build), to be confirmed; whether CodeArtifact publish rights are limited to the Jenkins role |
| 10 | CodeArtifact repository, test repository, package origin controls for `@pxglobal/*` (umbrella P2) | From DevOps |
| 11 | Node pin (T13) | Decided 2026-11-25: move to 26.13.1 (the Jenkins image) and keep the wide `engines.node` range |

**Answers recorded (2026-11-25, from the user's review):**

| # | Status | Answer or next step |
| --- | --- | --- |
| 1 | Decided (confirmed 2026-11-25) | Pattern `release-YYYY-MM-DD` (`-2`, `-3` for more the same day). To avoid typos: a strict regex in Jenkins plus a notification when a tag starts with `release` but does not match (DevOps), and the `pnpm release:tag` helper plus a malformed-tag check in the pre-push hook (new tasks T14b and T14c) |
| 2 | Decided (confirmed 2026-11-25) | Only forcing a version (the first stable `1.0.0`, a release candidate) is exceptional; a one-package release needs no special route because release-it already releases only packages with commits. Define the first-stable procedure when `1.0.0` is decided and document it in `RELEASING.md` |
| 3 | Decided | Release leads push release tags. Documented in `RELEASING.md` (T9) because Bitbucket may not be able to restrict it; optional Jenkins check of the tag's author; the `release-management` group already exists in Bitbucket and defines the release leads |
| 4 | Resolved (2026-11-25, from the repository settings) | `develop` and `release/current` have no branch permission today, so release-it's direct push of commits and tags works. The only rule is inherited from the project settings, on `master` (not found in this repository): no history rewriting, no deletion (the `release-management` group is exempt from the deletion rule). If a "pull request required" rule is added to `develop` later, the Jenkins service account must be exempt. The page lists branch permissions by branch, branch type or pattern only, so restricting tags is probably not available. The default branch is already `develop`; the branching model's Development branch still reads `release/current` (inherited from the project settings) |
| 5 | Decided (confirmed 2026-11-25; DevOps implements) | No plugin needed: `when { not { changelog '^chore\\(release\\):.*' } }` in the Jenkinsfile, or an author check at the start; otherwise accept the extra runs and abort superseded builds. The `[skip ci]` marker (T16) stays as a harmless extra |
| 6 | Decided (confirmed 2026-11-25; DevOps implements) | Without the branch-source plugin: `pnpm exec commitlint --from HEAD~1 --to HEAD` on `develop` builds (detects a bad squash title after the merge), a PR template reminder, and the release job prints the dry-run versions and fails on non-conventional commits since the last tag |
| 7 | Decided | `pnpm validate:all` is in the PR job |
| 8 | Decided (2026-11-25): keep T15 | `pnpm verify` keeps the gates in the repository and identical locally, in Job 1 and in Job 2; T15 is kept |
| 9 | Decided (confirmed 2026-11-25); DevOps to confirm the variable and the publishers | Ask which principals can publish to the CodeArtifact repository and whether it can be only the Jenkins role; implement the guard (T14) on `JENKINS_URL` anyway, once DevOps confirms the variable exists inside the agents |
| 10 | Decided | The CodeArtifact repository, a test repository and package origin controls come from DevOps |
| 11 | Decided | Node 26.13.1; `engines.node` unchanged |

**Acceptance criteria:**

- Every row has an answer, or an explicit "not decided, owner X, date Y".
- Rows 5, 8 and 9 settle how T14, T15 and T16 are implemented (the skip rule, the commands the job calls, the variable the guard checks). All three are implemented.
- The answers that change a task below are applied to that task's text before it starts.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate by reading the recorded table.

- [x] Given the decisions table, when compared with the list above, then no row is blank. Pass: all 11 rows answered or owned. _(checked 2026-11-25: rows 1 to 11 each have an answer or an owner in the table above; the answers that change other tasks were applied to T9, T14b, T14c, T15, T19 and T20)_

**Commit:** none (documents under `ai-work` are not committed).

---

## Wave 1: independent fixes (each its own PR to `develop`)

### Task 2: Make `format:check` green: `react-testapp` baseline

**Status:** done 2026-11-25. Commit `1b7273af` `chore(examples): EOA-18870 fix the format check baseline` on `chore/EOA-18870_foundation_DG`, pushed with its own upstream; the foundation PR is opened by the user. The first message used the scope `react-testapp`, which commitlint rejects (allowed scopes: react, vue, web-components, styles, docs, examples, scripts, workspace, ci, deps, release, multiple), so the unpushed commit was amended to `examples` before the push. Gates on the committed state (Node 22.23.3): `pnpm ci`, plain `pnpm format:check`, `pnpm build` (clean tree), `pnpm lint` (0 errors, warnings 9 and 50), `pnpm peers check` pass; web-components tests pass (395 suites, 5,816 tests, coverage 93.89 / 86.34 / 93.29 / 95.27); `pnpm validate:all` passes only with the turbo cache bypassed (`TURBO_FORCE=true`): a plain run fails in `boreal-react` with `Cannot find module './components/components'` because the web-components build is a cache hit in the worktree-shared cache, which is the gap that T3 and T4 address, not an effect of this change
**Executor:** @release-subagent
**Files:**

- `examples/react-testapp/.gitignore` (modify)
- `examples/react-testapp/.vite/deps/_metadata.json`, `examples/react-testapp/.vite/deps/package.json` (untrack)
- `examples/react-testapp/tsconfig.json`, `examples/react-testapp/vite.config.ts` (modify, formatting only)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: `.vite/` is a Vite dev cache under the test app, tracked in git today (`git ls-files examples/react-testapp/.vite` lists `deps/_metadata.json` and `deps/package.json`) and not ignored. Confirm nothing imports or reads it, and that the other test app and the repository root `.gitignore` have no equivalent rule. _(checked 2026-11-25: `git ls-files examples/react-testapp/.vite` lists the two files; grep finds no reader; the repository root `.gitignore` has no Vite rule, and `vue-testapp` already ignores its own Vite cache and tracks none)_
- [x] Boundary case: the app's `.prettierignore` exists; check what it already ignores before deciding between formatting the two config files and ignoring them. _(checked: `.prettierignore` holds only `dist` and `node_modules`; the two config files were formatted and it stays unchanged)_
- [x] Default state: after untracking, a developer's existing local `.vite/` folder stays on disk; confirm it stays ignored and Vite recreates it without showing in `git status`. _(checked: the two files stay on disk after `git rm --cached`, and a file created under `.vite/deps/` is matched by the new ignore rule and absent from `git status`; Vite itself was not started)_
- [x] Reactivity: not applicable. _(not applicable)_

**Acceptance criteria:**

- `.vite/` is ignored by the test app's `.gitignore` and no file under it is tracked.
- `tsconfig.json` and `vite.config.ts` are reformatted with the workspace Prettier (formatting changes only).
- `pnpm format:check` exits 0 in every workspace (the plain root command, not only the filtered one).
- The standard gates are green, and `git status` is clean after `pnpm build`.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with the commands.

- [x] Given a clean checkout of the branch, when `pnpm ci && pnpm format:check` runs, then it exits 0. Pass: no `[warn]` lines. _(checked on the committed state: `pnpm ci` then plain `pnpm format:check` exits 0 with no `[warn]` lines)_
- [x] Given a local `.vite/deps` folder recreated by `pnpm --filter react-testapp dev` for a few seconds, when `git status` runs, then it shows nothing under `.vite`. Pass: clean tree. _(checked on the committed state: a real `pnpm --filter react-testapp dev` run of 15 s recreated `.vite`, and `git status` stayed clean)_

**Commit:**

```bash
git commit -m "chore(examples): EOA-18870 fix the format check baseline"
```

### Task 3: Decide how the wrapper generated sources survive a turbo cache hit

**Status:** done 2026-11-25. Investigation executed by `@release-subagent` and verified on the main thread (the worktree was clean afterwards); the user chose candidate A with `$TURBO_ROOT$` paths on 2026-11-25. Implemented in T4
**Executor:** @release-subagent (investigation), main thread (confirmation with the user)
**Files:** none until the decision (investigation only)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: the `build` task in `turbo.json` declares outputs `dist/**`, `loader/**`, `components-build/**`, `.stencil/**`, `custom-elements.json`, `storybook-static/**`. The web-components build writes generated files to `../boreal-react/lib/components` (`targets/react-output-target.ts`, `outDir`) and `../boreal-vue/lib/components.ts` (`targets/vue-output-target.ts`, `proxiesFile`). Confirm both paths and that the React and Vue `build` tasks depend on `^build`. _(checked: both output target paths confirmed in `targets/react-output-target.ts` and `targets/vue-output-target.ts`; the root `build` task has `dependsOn ["^build"]`, so the wrappers build after web-components; the generated set is exactly two files)_
- [x] Reproduction: in a fresh worktree that shares a warm turbo cache, `pnpm build` fails in `boreal-vue` with `Cannot find module './components'` (and in `boreal-react` the same way). It disappears with `TURBO_FORCE=true`. Reproduce it before choosing a fix. _(reproduced, with a refinement: see Findings)_
- [x] Boundary case: check whether turbo accepts output globs that leave the package (`../boreal-react/...`), using the current turbo docs (fetch them with Context7 before deciding, per the project rule). _(documentation checked with Context7 and tested: `$TURBO_ROOT$` paths and relative `../` paths are both accepted)_
- [x] Default state: a Jenkins checkout with a cold cache is not affected; a persisted or remote cache is. _(confirmed: a cold cache is not affected)_

**Findings (2026-11-25, measured in the foundation worktree; Turborepo 2.11.10 documentation checked with Context7):**

- **Complete generated set:** exactly two git-ignored files, `packages/boreal-react/lib/components/components.ts` (ignore rule `lib/components/*`) and `packages/boreal-vue/lib/components.ts`. The tracked files are `packages/boreal-react/lib/index.ts` and `packages/boreal-vue/lib/index.ts`, which import them. Stencil also writes `src/components.d.ts` and `www/` inside the web-components package, which no other package consumes.
- **Reproduction, refined.** A plain `pnpm build` with the sources deleted and everything cached does not fail: the wrapper builds are cache hits too, because git-ignored files are not hashed. It fails when a wrapper task has to execute while the web-components build is a hit (`boreal-vue`: `TS2307 Cannot find module './components'`; `boreal-react`: `Cannot find module './components/components'`). `validate:pack:react` and `validate:pack:vue` fail every time in that state, because `scripts-boreal/bin/publish.js` runs the wrapper's `pnpm build` directly, outside turbo's cache. The realistic failure paths are therefore `validate:all`, the release hooks and any CI run where a wrapper misses its cache. A cold cache is not affected.
- **Docs.** `outputs` are relative to the package; "Output paths must resolve inside the repository root"; `$TURBO_ROOT$` makes a glob relative to the repository root; a package-level `turbo.json` with `"extends": ["//"]` appends to the root array with `$TURBO_EXTENDS$`; `"cache": false` disables caching for a task.

| Candidate | Result |
| --- | --- |
| A. Declare the generated files as outputs of the web-components build, in `packages/boreal-web-components/turbo.json` (`extends ["//"]`, outputs `$TURBO_EXTENDS$`, `$TURBO_ROOT$/packages/boreal-react/lib/components/**`, `$TURBO_ROOT$/packages/boreal-vue/lib/components.ts`) | Works. First run a miss that stores (13.6 s), second `FULL TURBO` (0.17 s). With the sources deleted and the wrappers forced to miss, the sources come back from the cache and the build passes. A plain `pnpm validate:all` with the sources deleted exits 0. No warnings. Relative paths (`../boreal-react/...`) are also accepted and behave the same; `$TURBO_ROOT$` is the documented form. Costs: the cache entry carries files that belong to other packages, a hit restores over existing files and does not delete extras (harmless while each wrapper has one generated file), and the web-components task hash changes once, so old entries without the sources are never matched |
| F. `"cache": false` for the web-components build | Works, and also accepted at package level. The web-components build runs every time: about 14 s warm and 20 s cold on every `pnpm build`, and twice in `validate:all` (once per wrapper pipeline). No web-components cache benefit in Jenkins |
| B. Regenerate the sources in the wrapper's own build | Rejected: the sources come out of the Stencil build, so a wrapper cannot produce them without running the web-components build |
| E. Make Stencil emit the sources inside the web-components package and copy them into the wrappers | Not tested; a larger change (output targets, copy step, tsconfig) for the same result as A |

- **Other notes:** `dev:components` and `dev:docs` bypass turbo, so they do not use these outputs; the docs app copies the web-components `dist` into its own `storybook-static`, which is its own output; the wrappers' `build` is cached with the root outputs (`dist/**`). The experiments added entries to the shared turbo cache in the main checkout (`.turbo/cache`); they are harmless.
- **Recommendation:** candidate A with `$TURBO_ROOT$` paths. It fixes `validate:pack:*`, the release hooks and wrapper-miss builds, keeps the instant cache hits, and needs no CI scripting. Use F only for the simplest possible guarantee that Stencil always regenerates the sources, at the cost above.

**Acceptance criteria:**

- The reproduction steps and the result are recorded in this task.
- At least two candidate fixes are listed with their trade-offs, for example: declare the generated paths as outputs (if turbo allows it), move generation into a task the wrapper packages depend on and cache themselves, or make the wrapper `build` regenerate what it needs. The recommended one is stated.
- **Confirmation:** the user chooses the approach before T4 starts.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate by running the reproduction.

- [x] Given a worktree with a warm shared cache and the generated wrapper sources deleted, when `pnpm build` runs, then it fails as described. Pass: the failure is reproduced and recorded. _(reproduced, with a refinement: a plain `pnpm build` fails only when a wrapper task has to run while the web-components build is a cache hit, and `validate:pack:*` fails every time in that state; see Findings)_

**Commit:** none (investigation only).

### Task 4: Apply the turbo output fix

**Status:** done 2026-11-25. Commit `2bc60295` `build(web-components): EOA-18870 declare the generated wrapper sources as build outputs` on `chore/EOA-18870_foundation_DG`, pushed (the server's `develop` stayed at `1b7273af`). Applied on the main thread instead of `@release-subagent` because it is one file already tested in T3. Gates on the committed state (Node 22.23.3): lint 0 errors (warnings 9 and 50), format check and `pnpm peers check` pass, web-components tests pass (395 suites, 5,816 tests, coverage 93.89 / 86.34 / 93.29 / 95.27), `pnpm validate:all` passes without `TURBO_FORCE` with the web-components build a cache hit; `pnpm build` leaves the tree clean
**Executor:** @release-subagent
**Files:** as decided in T3 (`turbo.json` and/or package `turbo.json`, output target files)

**Acceptance criteria:**

- The approach confirmed in T3 is implemented with the smallest change.
- Warm-cache scenario: after one full `pnpm build` (cache populated), deleting `packages/boreal-react/lib/components` and `packages/boreal-vue/lib/components.ts` and running `pnpm build` again succeeds, with the web-components build served from the cache.
- Cold-cache scenario and `pnpm build` from a clean checkout still pass, and `git status` is clean afterwards.
- The standard gates are green, including `pnpm validate:all`.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with the commands, in a throwaway worktree that shares the cache.

- [x] Given the warm cache and the generated wrapper sources deleted, when `pnpm build` runs, then it exits 0. Pass: no `Cannot find module './components'`. _(checked: sources deleted with the web-components build a cache hit: plain `pnpm build` exits 0 and the sources are restored; with both wrapper builds forced to execute (`cache miss`, the case that failed before) it exits 0 too; a plain `pnpm validate:all` with the sources deleted exits 0, with the web-components build a cache hit in both pipelines)_
- [x] Given `TURBO_FORCE=true`, when `pnpm build` runs, then it still exits 0. Pass: unchanged behavior. _(checked: exits 0, sources present, `git status` shows only the new file)_

**Commit:**

```bash
git commit -m "build(web-components): EOA-18870 declare the generated wrapper sources as build outputs"
```

### Task 5: Require the `develop` branch in the four `.release-it.json` files

**Status:** done (committed locally 2026-11-25, `04325529`, not pushed yet; cutover PR, merges at the cutover; branch `chore/EOA-18870_cutover_DG` cut from `develop` `1b7273af`)
**Executor:** @release-subagent
**Files:**

- `packages/boreal-web-components/.release-it.json`, `packages/boreal-react/.release-it.json`, `packages/boreal-vue/.release-it.json`, `packages/boreal-style-guidelines/.release-it.json` (modify)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: each file has `"requireBranch": "release/current"` at line 7. `check-cem-changes.ts` (`readConfig`) reads only `npm.tag` from the web-components file. `RELEASING.md` dry-run commands pass `--no-git.requireBranch`.
- [x] Boundary case: a release started from any other branch must fail at the first check, before the build and the publish.
- [x] Default state: the value is a single branch name, with no pattern.
- [x] Reactivity: not applicable.

**Acceptance criteria:**

- The four files require `develop`.
- A dry run without `--no-git.requireBranch` passes the branch check on a local branch named `develop`, and fails on any other branch with release-it's branch error.
- No other key changes.
- The standard gates are green.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with dry runs, in a throwaway worktree.

- [x] Given a worktree on a local branch named `develop`, when the canonical dry run runs without `--no-git.requireBranch`, then no branch error appears. Pass: the run reaches "No new version to release" or a proposed version.
- [x] Given a worktree on a branch named `other`, when the same dry run runs, then it fails with the branch requirement. Pass: error mentions `develop`.

**Commit:**

```bash
git commit -m "build(release): EOA-18870 require the develop branch for releases"
```

### Task 6: Add `npm.skipChecks` for CodeArtifact to the four `.release-it.json` files

**Status:** done in the repository (committed locally 2026-11-25, `e88d0eef`, not pushed yet); one item stays open: the publish to the CodeArtifact test repository in the T19 rehearsal (cutover PR; final verification in the T19 rehearsal)
**Executor:** @release-subagent
**Files:** the four `.release-it.json` files (modify)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: release-it's npm plugin runs preflight checks before publishing (`npm ping`, `npm whoami`, collaborator check). CodeArtifact does not support `npm whoami`. Fetch the current release-it documentation with Context7 and record exactly which checks `npm.skipChecks` skips. _(release-it 21.1.1 docs and source: `npm.skipChecks` skips the registry ping, the `npm whoami` authentication check and the collaborator check (`npm access`), and the latest-registry-version warning. Without it, release-it tolerates only an E400 or E404 answer from these commands; a different error code from CodeArtifact would stop the run, and the collaborator check has no CodeArtifact equivalent. Seen in a verbose dry run: without the key `npm ping`, `npm whoami` and `npm access list collaborators` run; with it none runs.)_
- [x] Boundary case: with the checks skipped, a failed credential surfaces at the publish step instead of before the build. Record what stops a run in that case (publish happens before commit and tag, so nothing is committed). _(read from the plugin source: a missing or expired credential is no longer caught up front; it fails at the publish step. Not exercised against CodeArtifact here; the T19 rehearsal records it.)_
- [x] Default state: umbrella P3 already lists `npm.skipChecks: true`; confirm it is still wanted once T1 settles the registry. _(still wanted: CodeArtifact is the only target, and the same key is documented for token-based CI publishing.)_

**Acceptance criteria:**

- `npm.skipChecks: true` is set in the four files, or the research shows it is not needed and the task is closed with that finding.
- The canonical dry run still works.
- The T19 rehearsal against the CodeArtifact test repository confirms the publish step works without the preflight.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with a dry run now and the rehearsal later.

- [x] Given the change, when the canonical dry run runs for each package, then it behaves as before. Pass: same proposed versions. _(all four packages print the same current versions and "No new version to release" as before)_
- [ ] Given the T19 rehearsal, when a release to the test repository runs, then the publish succeeds. Pass: recorded in T19.

**Commit:**

```bash
git commit -m "build(release): EOA-18870 skip the npm preflight checks for CodeArtifact"
```

### Task 7: Read the published custom-elements manifest from the release registry

**Status:** done (pushed 2026-11-25, `03181997`; 2026-11-25: implemented and verified in the foundation worktree, applied on the main thread instead of `@release-subagent` because the design was fixed in this plan; its existing spec tests for the old `unpkg` behavior fail until T8 rewrites them, so T7 and T8 are committed in sequence and pushed together; open: the commit message confirmation)
**Executor:** @release-subagent
**Files:** `packages/boreal-web-components/scripts/check-cem-changes.ts` (modify)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: `main()` is the only caller of `fetchPublishedCem(packageName, distTag)`, and the script runs from the `before:init` hook of the web-components `.release-it.json` (`turbo run build ... && tsx scripts/check-cem-changes.ts`). `readConfig` supplies `packageName` and `distTag` (from `npm.tag`, default `latest`). _(checked: the only callers are `main()` and the `check:cem` script, both through `tsx`; `scripts/` is excluded from ESLint, so the file was type-checked with `tsc --strict` instead)_
- [x] Today the source is hardcoded: `https://unpkg.com/<package>@<dist-tag>/custom-elements.json`. unpkg mirrors only public npm, so after the switch it would compare against the last public version forever. _(replaced by `npm pack` plus `tar`; `custom-elements.json` is in the package `files`, so every published tarball has it)_
- [x] Utility discovery: searched `scripts-boreal/lib` for command execution (`Cmd.run` in `cmd.js` uses `stdio: 'inherit'` and returns nothing, so it cannot capture output; and the script lives in the web-components package, which does not import `scripts-boreal`). Decide: use Node's `child_process.execFile` injected through a dependency object like the existing `FsDeps`. _(decided: injected `RegistryDeps` next to `FsDeps`)_
- [x] Boundary cases: registry unreachable, package or tag not found (empty CodeArtifact repository on the first run), tarball without `custom-elements.json`, `npm` or `tar` missing, no credentials on a developer machine. Every one must print a "skipped" line and let the release continue (the report is informational). _(unreachable registry verified by hand; 404 or no matching version, a tarball without the manifest, missing tools and timeouts are covered by the unit tests in T8; with default npm retries an unreachable registry can hold the hook until the 60 s timeout)_
- [x] Default state: no `.npmrc` registry configured means `npm pack` uses the default registry, which is acceptable because the result is only a report. _(confirmed: the default registry is used and the result is informational)_
- [x] Reactivity: not applicable. _(not applicable)_

**Acceptance criteria:**

- The published manifest is obtained through the registry the packages are released to, using the npm CLI so the `.npmrc` registry, token, proxy and certificate settings that Jenkins generates apply with no separate credential handling. Approach: `npm pack <package>@<tag>` into a temporary folder, then extract `package/custom-elements.json` from the tarball.
- The unpkg URL is removed. The messages that name unpkg are reworded to name the registry.
- All failure modes in the research pass print a "skipped" message and return `null`; none throws or fails the release.
- The temporary folder is removed afterwards, including on failure.
- External commands are injected through a dependency object so the unit tests do not run `npm` (same pattern as `FsDeps`).
- No inline comments and no `any`.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with the script and the unit tests (T8).

- [x] Given a registry that has no version of the package (or no credentials), when `pnpm --filter @pxglobal/boreal-web-components exec tsx scripts/check-cem-changes.ts` runs after a build, then it prints a "skipped" line and exits 0. Pass: exit code 0. _(checked with an unreachable registry (`npm_config_registry=http://127.0.0.1:9/`, retries off): the generic skip message, exit 0, 2 s, no temp folder left; the "no prior published CEM" path is covered in T8)_
- [x] Given a registry that serves a published version (rehearsal in T19), when it runs, then the report compares it with the local manifest. Pass: a "CEM Comparison Report" appears. _(checked against the default registry: "CEM Comparison Report (vs published latest)", no component API changes, exit 0, 1.4 s; the CodeArtifact path is checked in the T19 rehearsal)_

**Commit:**

```bash
git commit -m "build(web-components): EOA-18870 read the published manifest from the release registry"
```

### Task 8: Unit tests for the CEM script change

**Status:** done (pushed 2026-11-25, `0085f250`; 2026-11-25: the spec was rewritten by `@testing-subagent` and verified on the main thread: 69 tests pass in `check-cem-changes.spec.ts`, no `global.fetch` or unpkg left, no comments or plan references; the `as any` count in the file fell from 16 to 12, with 4 `deps as any` lines kept on the `main` calls; open: the commit message confirmation, the commits for T7 then T8, and the push)
**Executor:** @testing-subagent
**Files:** `packages/boreal-web-components/scripts/check-cem-changes.spec.ts` (modify)

**Unit tests to cover:**

- The `fetchPublishedCem` tests that mock `fetch` and unpkg (the 404, non-404 status, network error and success cases, lines 85 to 120 of the current spec) are rewritten for the new source: package or tag not found, command failure, tarball without the manifest, extraction failure, success returning the parsed manifest.
- The temporary folder is removed on success and on failure.
- `main` still returns early without comparing when the published manifest is `null`, and still warns and continues when the comparison throws.
- The existing `readConfig`, `readLocalCem`, `printReport` tests keep passing.
- Coverage-phase only (at or above 80%); mutation testing is not planned for this script.
- No ticket IDs in test names, no inline comments, no `any`.

**Manual test:** N/A — non-visual task, validated with `pnpm --filter @pxglobal/boreal-web-components test:coverage` and the coverage report.

**Commit:**

```bash
git commit -m "test(web-components): EOA-18870 cover the registry based manifest lookup"
```

---

## Wave 2: documentation and agent files (cutover PR, merges at the cutover)

### Task 9: Rewrite `RELEASING.md` for the tag-triggered CodeArtifact flow

**Status:** done (committed locally 2026-11-25, `54817637`, not pushed yet; the recovery for a publish without a tag is a proposal, confirmed in the T19 rehearsal; forcing a version and a release with Jenkins down are marked not yet defined)
**Executor:** main thread (documentation)
**Files:** `RELEASING.md` (modify)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of the file before finalizing this task's scope.

- [x] Call sites: `release/current` appears 5 times. The sections to change are "When to release by hand" (the laptop path), "Before you start" (the npm login checks), the authentication and token sections (staged publishing, bypass-2FA tokens, the `0.0.0-stage` placeholder), the recovery section, and the post-publish checks (`npm view` against public npm). _(read the whole file; every section that named `release/current`, npm login, staged publishing and `npm view` against public npm was rewritten or removed)_
- [x] Boundary case: a reader following the old text would publish to public npm. Every command that names the public registry is replaced or removed. _(no command names public npm any more; checked with a search)_
- [x] Default state: the umbrella plan's P7 asks for a "Release from Jenkins" section (trigger, credential, approval, requirements, re-run). This task delivers it. _(the "Release from Jenkins" content is folded into the main sections instead of a separate stub)_

**Acceptance criteria:**

- Describes the flow as decided in T1: tag pattern, who pushes it, what the job does (guards, gates, `pnpm release:all`), how to follow it, and how to re-run after a failure.
- Documents `pnpm release:tag` (T14b) as the way to create the release tag, the exact tag regex, that release leads (the `release-management` group) push release tags, and the procedure for forcing a version (the first stable `1.0.0`), which is defined when `1.0.0` is decided.
- States the first-release rule (the first release includes a releasable web-components change) and that releases publish only to CodeArtifact.
- Keeps the local dry run (canonical command) as the rehearsal, and states that a real local publish is not part of the process (or states the break-glass route DevOps defines in T1).
- Documents the failure where the publish succeeds and the push is rejected (published without tag), with the recovery steps.
- States that `develop` must not receive merges during a release.
- No mention of `release/current` or of public npm staged publishing and tokens; the version and tag rules (`@pxglobal/<package>@<version>`, the `tagMatch` anchor) stay.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate by reading and by running the documented dry run.

- [x] Given the document, when searched for `release/current`, `0.0.0-stage` and `staged publishing`, then nothing matches. Pass: no hits. _(also no hits for `public npm` and `npmjs.com`)_
- [x] Given the documented dry-run command, when copied and run on `develop`, then it works as written. Pass: "No new version to release" or a proposed version. _(run as written in the cutover worktree: "No new version to release"; the tag regex in the text was tested against six sample tags)_

**Commit:**

```bash
git commit -m "docs(release): EOA-18870 describe the tag-triggered CodeArtifact release"
```

### Task 10: Update README and CONTRIBUTING

**Status:** done in the repository (committed locally 2026-11-25, `13a7cfcb`, not pushed yet); one item stays open: following the install steps on a machine with CodeArtifact access, checked in T19. The repository URL and the login command are placeholders until DevOps provides them
**Executor:** main thread (documentation)
**Files:** `README.md` (2 mentions), `CONTRIBUTING.md` (5 mentions)

**Acceptance criteria:**

- PRs target `develop`, and the text that names `release/current` is updated.
- The "Release & Versioning" section of `CONTRIBUTING.md` matches T9 (squash title drives the version, release by tag, CodeArtifact only).
- Installing the packages states the CodeArtifact scope registry and the login step for consumers, with the repository URL only if T1 allows publishing it in the README.
- No mention of installing from public npm unless it is clearly marked as the historical versions.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [x] Given both files, when searched for `release/current`, then nothing matches. Pass: no hits. _(no hits in README.md or CONTRIBUTING.md)_
- [ ] Given the install instructions, when followed on a machine with CodeArtifact access, then the packages resolve. Pass: recorded in T19 (cannot be checked before the repository exists).

**Commit:**

```bash
git commit -m "docs(multiple): EOA-18870 point contributors to the develop branch"
```

### Task 11: Update the `ai-docs` diagrams, guidelines and ADR note

**Status:** pending (deferred by the user on 2026-11-25: do it as a final task, after the first release test)
**Executor:** main thread (documentation)
**Files:**

- `ai-docs/diagrams/pxg-cd-diagram-v3.md` (3 mentions), `ai-docs/diagrams/release-it-publish-flow.md` (4), `ai-docs/diagrams/pxg-ci-diagram-v3.md` (it names Node 22.23.3 and pnpm 11 in every job; update to Node 26, pnpm 12 and `pnpm ci`)
- `ai-docs/guidelines/release-process.md` (4), `publishing-and-deployment.md` (4), `development-standards.md` (5), `scripts-boreal.md` (1)
- `ai-docs/decisions/0013-release-tooling-release-it-vs-changesets.md` (2; add a dated note, do not rewrite the record)

**Acceptance criteria:**

- The diagrams show the new flow: PR to `develop`, validation job, tag push, release job, CodeArtifact. They stay Mermaid.
- The guidelines name `develop` and the tag trigger, and describe the CodeArtifact target.
- ADR 0013 gets a dated addendum recording that releases moved to `develop` and CodeArtifact, without changing the decision text.
- The archive folder is untouched.
- Every claim added is checked against the repository (verify, then write).

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [ ] Given the files above, when searched for `release/current`, then only the ADR addendum's historical mention remains. Pass: no other hit outside `ai-docs/diagrams/archive`.
- [ ] Given each diagram, when rendered, then it renders without a Mermaid error. Pass: renders.

**Note found on 2026-11-25 (T13b):** `ai-docs/`, `.agents/`, `.claude/` and `ai-work/` are listed in `.git/info/exclude` and have 0 tracked files, so they exist only in the main checkout and are not in any worktree, commit or PR. These edits are local: apply them in the main checkout. How the team's copies get updated is a question for the user (they are not shared through this repository).

**Commit:** none (the files are git-excluded).

### Task 12: Update agent, skill and memory files that name `release/current`

**Status:** pending (deferred by the user on 2026-11-25: do it as a final task, after the first release test)
**Executor:** main thread (no executor)
**Files:**

- `.agents/skills/code-reviewer/scripts/pr_analyzer.py` (lines 52, 186), `review_report_generator.py` (138, 339), `SKILL.md` (194, 209): default diff base `release/current`
- `.agents/copilot-instructions.md` (44, 65), `.agents/agents/release-subagent.md` (52)
- `.agents/memory/git-rebase-onto-after-squash-merged-base-pr.md` (14, 24), `.agents/memory/MEMORY.md` (283)
- `.claude/pr-description.md` (line 9)
- `.claude/agent-memory/testing-subagent/stencil-auto-merged-spec-silent-regression.md` (lines 10, 11: a past event; confirm with the user whether to leave it as history)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [ ] Call sites: the code-reviewer scripts use `release/current` as the default `--base`, so after the cutover a review without `--base` would diff against a dead branch. Read how `base_ref` is used in both scripts before changing the default.
- [ ] Boundary case: `.claude` mirrors `.agents` through symlinks; edit the canonical `.agents` files only, and run `sync-symlinks` only if a file is added or removed (none expected).
- [ ] Default state: `.claude/pr-description.md` describes a draft PR for another branch; update it only if it is still current.

**Acceptance criteria:**

- The code-reviewer scripts and `SKILL.md` default to `develop`.
- The instruction files and the release subagent say releases run from `develop` through the tag-triggered job, not from `release/current` on a laptop.
- The memory notes use `origin/develop` in the `rebase --onto` recipe, and the index line matches.
- The historical testing note is left as it is unless the user decides otherwise.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [ ] Given the scripts, when `python3 .agents/skills/code-reviewer/scripts/pr_analyzer.py . --help` runs, then the default base reads `develop`. Pass: help text shows `develop`.
- [ ] Given the changed files, when searched for `release/current`, then only the historical note remains. Pass: no other hit.

**Note found on 2026-11-25 (T13b):** every file in this task is git-excluded (`.agents/`, `.claude/`), so the edits are local to the main checkout and reach no commit or PR; see the note in T11.

**Commit:** none (the files are git-excluded).

### Task 13: Move the Node pin to 26

**Status:** done 2026-11-25. Commit `47702628` `build(deps): EOA-18870 move the node version to 26` on `chore/EOA-18870_foundation_DG`, pushed (the server's `develop` stayed at `1b7273af`). `pnpm validate:all` was repeated on the committed state on Node 26.13.1 with the cache bypassed and passes. Note for the PR description: every developer's `fnm` switches to Node 26 (they run `fnm install` once), and turbo's cache key ignores the Node version, so a Node gate must bypass the cache
**Executor:** main thread (no executor)
**Files:**

- `.node-version` and `.nvmrc` (modify: both hold `22.23.3` today)
- `README.md` (modify: line 29 `# → v22.23.3`; check lines 50 and 61)
- `examples/react-testapp/README.md` (modify: it said "Node.js 22.x"; found in the grounding check)
- `ai-docs/diagrams/pxg-ci-diagram-v3.md`, `ai-docs/diagrams/pxg-cd-diagram-v3.md` (the Node version mentions; covered with T11 if that task is merged first)
- `RELEASING.md` (check 2 says `node -v` matches `.node-version`; keep it generic)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: the pin is read by `fnm` (`.node-version`) and by anything that reads `.nvmrc`, and is named in `README.md` and in the CI and CD diagrams. ADR 0013 line 73 records Node 22.23.3 as history and stays as it is. _(checked: `.node-version` and `.nvmrc` both held 22.23.3; the root README line 29 named it; `examples/react-testapp/README.md` also said "Node.js 22.x" and was added; `apps/boreal-docs/README.md` says "22+", which stays accurate; the diagrams stay with T11)_
- [x] Version: the newest Node 26 is 26.13.1 (published 2026-11-10, LTS "Lithium"; checked on nodejs.org on 2026-11-25), the version used for the gates on 2026-11-25. Pin it exactly, as the file does today. _(26.13.1 is the version the gates ran on)_
- [x] Boundary case: the root `engines.node` is `^22.22.2 || ^24.15.0 || >=26.0.0` and stays, so contributors on 22 or 24 are not blocked. The published packages declare no `engines`. `examples/vue-testapp` declares its own looser range (`^20.19.0 || >=22.12.0`); leave it unless the user decides otherwise. _(unchanged; `vue-testapp` left as it is)_
- [x] Default state: Corepack ships with Node 26.13.1 (checked: 0.34.7), so pnpm 12.18.0 resolves through it as today. A contributor who has not installed Node 26 runs `fnm install` first (the README already says so). _(checked: pnpm 12.18.0 resolves through Corepack on Node 26.13.1)_
- [x] Gap from the earlier check: the Node 26 gates ran on 2026-11-25 on `develop`, but the release dry run ran on Node 22.23.3. This task repeats the canonical dry run on 26. _(done: see the dry-run manual test)_

**Acceptance criteria:**

- `.node-version` and `.nvmrc` both read `26.13.1`, and `fnm use` selects it.
- The standard gates pass on Node 26.13.1, with the turbo cache bypassed or after T3 and T4 (the build, lint with 0 errors, the unit tests, `pnpm peers check`, `pnpm validate:all`).
- The canonical dry run passes for the four packages on Node 26.13.1 and proposes the same versions as on Node 22.23.3.
- The documents that name the old version are updated, and the root `engines.node` is unchanged.
- The dependency hold on `@types/node` is handled in T13b, not here.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [x] Given the new pin, when `fnm use && node -v` runs in the repository root, then it prints `v26.13.1`. Pass: version matches. _(checked in the worktree: `fnm use` selected v26.13.1 with pnpm 12.18.0)_
- [x] Given Node 26.13.1, when the standard gates run, then they pass. Pass: all green. _(checked with the turbo cache bypassed, 0 tasks cached: `pnpm ci`, build 7/7 with a tree clean apart from the four edits, lint 0 errors (warnings 9 and 50), format check 0 warnings, `pnpm peers check`, web-components tests 395 suites and 5,816 tests with coverage 93.89 / 86.34 / 93.29 / 95.27, `scripts-boreal` 45, `style-guidelines` 33, `vue-testapp` 14, `validate:all` both pipelines passed. A first run replayed cached results recorded under Node 22, because turbo's cache key ignores the Node version, so it was repeated with `TURBO_FORCE=true`)_
- [x] Given Node 26.13.1, when the canonical dry run runs for the four packages, then the output equals the Node 22.23.3 output. Pass: same proposed versions or "No new version to release". _(checked in a throwaway worktree: identical output on Node 22.23.3 and 26.13.1: "No new version to release" for all four packages, and with a local `feat(web-components)` commit web-components 0.17.1, react 0.18.1, vue 0.18.1 and style-guidelines skipped; the worktree and the commit were removed, nothing pushed)_

**Commit:**

```bash
git commit -m "build(deps): EOA-18870 move the node version to 26"
```

### Task 13b: Align `@types/node` with the new pin

**Status:** done 2026-11-25. Commit `e85a0c8a` `build(deps): EOA-18870 align the node types with node 26` on `chore/EOA-18870_foundation_DG`, pushed (the server's `develop` stayed at `1b7273af`). Five workspaces moved to `@types/node` `^26.6.7`; `packages/boreal-web-components` stays on `^22.13.5` until T13c. Executed by `@release-subagent` and re-verified on the main thread; gates on Node 26.13.1 with the cache bypassed, and `pnpm validate:all` repeated on the committed state
**Executor:** @release-subagent
**Files:**

- `packages/boreal-web-components/package.json` (`^22.13.5`), `packages/boreal-style-guidelines/package.json` (`^22.13.9`), `packages/boreal-vue/package.json` (`^25.0.0`), `apps/boreal-docs/package.json` (`^25.0.3`), `examples/react-testapp/package.json` (`^24.10.1`), `examples/vue-testapp/package.json` (`^24.11.0`)
- `pnpm-lock.yaml`
- `ai-docs/templates/dependency-maintenance-ticket.md` (the hold register row for `@types/node`)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Version: the register records `@types/node` 26.6.6 as the newest at the time (checked 2026-11-12). Fetch the registry's latest before choosing (never recall a version), and respect the one-day `minimumReleaseAge`. _(checked 2026-11-25 against the registry: `latest` is 26.6.10, but 26.6.8 to 26.6.10 are 0.6 days old, so the newest eligible is 26.6.7, 1.1 days old; `^26.6.7` chosen)_
- [x] Call sites: six workspaces declare `@types/node` on three different lines (22, 24, 25). Decide whether each moves to the 26 line or only the ones tied to the old pin (web-components, style-guidelines), and record why. _(decided: docs, style-guidelines, vue, react-testapp and vue-testapp moved; web-components held, see the boundary case)_
- [x] Boundary case: TypeScript is held at `~6.0.3`. Check that the 26 types compile with it in each workspace, and that `pnpm lint` still reports 0 errors. _(the 26 types compile with TypeScript `~6.0.3` in five workspaces; in web-components they fail with `Property 'at' does not exist` in three files because its `tsconfig` `lib` is `es2020`, see T13c)_
- [x] Default state: if the 26 types break a workspace, keep that workspace on its current line and record it as a new hold in the register. _(applied: web-components stays on `^22.13.5` and the register records the narrower hold; the register file is local, see the note in T11)_

**Acceptance criteria:**

- The workspaces chosen in the research pass use the `@types/node` line that matches Node 26, with the lockfile refreshed and formatted with the web-components Prettier.
- The standard gates pass, and `pnpm peers check` is clean.
- The register row for `@types/node` is updated (lifted, or replaced by a narrower hold with its reason).

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [x] Given the change, when `pnpm build && pnpm lint` runs on Node 26.13.1, then both pass. Pass: 0 lint errors, build 7/7. _(checked with the cache bypassed: build 7 of 7, lint 0 errors with warnings 9 and 50)_
- [x] Given the lockfile, when `pnpm ci` runs on a clean checkout, then it exits 0. Pass: no resolution step needed. _(checked: exit 0 and the lockfile is byte-identical before and after; the lockfile diff is 219 insertions and 303 deletions, and a YAML comparison showed only `@types/node` and `undici-types` versions and the peer-dependency suffixes that mention them changed)_

**Commit:**

```bash
git commit -m "build(deps): EOA-18870 align the node types with node 26"
```

### Task 13c: Fix the web-components `Array.prototype.at` typing and lift the `@types/node` hold

**Status:** done 2026-11-25. Commit `90bfb033` `build(web-components): EOA-18870 align the web-components typings with node 26` on `chore/EOA-18870_foundation_DG`, pushed (the server's `develop` stayed at `1b7273af`). Option B: the 4 `.at(` calls in 3 files replaced, web-components moved to `@types/node` `^26.6.7` (the lockfile now resolves a single 26.6.7), the hold register row removed. Checks, one at a time and capped at 2 workers: 49 suites and 894 tests (radio group, date picker, keyboard), lint 0 errors with warnings unchanged at 50, Prettier clean, peers check, a frozen `pnpm ci` leaving the lockfile byte-identical, `pnpm validate:all` on the committed state; the build comparison showed exactly the 3 edited files differing in `dist/collection` and identical `dist/types`, `loader`, `custom-elements.json`, `components.d.ts` and both wrapper generated files
**Executor:** @frontend-subagent
**Files:**

- `packages/boreal-web-components/tsconfig.json` (option A) or the three source files below (option B)
- `packages/boreal-web-components/src/utils/a11y/keyboard/navigation/grid-navigation.ts` (line 51), `packages/boreal-web-components/src/components/forms/bds-date-picker/bds-date-picker/bds-date-picker.tsx` (line 478), `packages/boreal-web-components/src/components/forms/bds-radio/bds-radio-group/bds-radio-group.tsx` (line 155)
- `packages/boreal-web-components/package.json` (`@types/node` to `^26.6.7`), `pnpm-lock.yaml`
- `ai-docs/templates/dependency-maintenance-ticket.md` (the register row; a local file, see the note in T11)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: `.at(` is called from the three source files above (a `grep` of the non-test sources finds exactly these). Check the spec files too, and what each call does (reading the last item of an array, most likely). _(checked: 4 call sites in 3 files, none in tests that the build compiles; the indices are non-negative except the radio group `.at(-1)`)_
- [x] Cause (from T13b): the package `tsconfig.json` has `"target": "es2020"` and `"lib": ["es2020", "dom", "dom.iterable"]`, so `Array.prototype.at` (ES2022) was typed only through `@types/node` 25 and earlier; `@types/node` 26 removes it and the build fails with `Property 'at' does not exist on type ...` in those three files. _(confirmed by the T13b build failure)_
- [x] Decision for the user: **A** raise `lib` to `es2022` (typing only; the code already calls `.at()` at runtime, so this makes the types match what ships; Stencil does not polyfill it, so confirm the supported browsers: `Array.prototype.at` needs Chrome 92, Firefox 90, Safari 15.4) or **B** replace the three `.at(` calls with plain index access (no runtime dependency on ES2022). _(decided 2026-11-25: option B)_
- [x] Default state: until this is decided, `packages/boreal-web-components` stays on `^22.13.5` and the register records the narrower hold. _(superseded: option B was chosen, so web-components moves to the 26 line)_
- [x] Reactivity: not applicable. _(not applicable)_

**Impact assessment (2026-11-25, static analysis; the build comparison below is still to be run):**

| Aspect | Option A: `lib: es2022` | Option B: replace the `.at(` calls |
| --- | --- | --- |
| Emitted JavaScript | Unchanged: `lib` is type-only, `target` stays `es2020` and `buildEs5: 'prod'` stays (confirm with a before and after build comparison) | Changes only at the call sites, in the bundles of the three components |
| Package version and release | No bump: a `build` or `refactor` commit is not a releasable type (a `fix` would trigger a release) | Same |
| Exported types | No ES2022-only type is expected in the public surface (confirm by comparing the generated `.d.ts`) | Unchanged |
| Runtime exposure today | `.at()` already ships in 4 call sites and throws where `Array.prototype.at` is missing. Corrected 2026-11-25: that window is only Chrome and Edge 79 to 91, because Firefox and Safari gained `attachInternals` (form-associated components) after `.at()`, and the library already needs the Popover API, `:has()` and `inert`, which are much newer (see T13e). The real-world exposure is therefore negligible. Option A keeps it and hides it from the type checker | Removed |
| Declared baseline | `target` and `lib` are `es2020`, so the code already exceeds the baseline by accident, and there is no documented browser support policy. Option A moves the baseline to ES2022 without a decision | Aligns the code with the declared baseline |
| Future use | Any ES2021 to ES2022 API compiles without a warning (a scan of the non-test source finds only `.at(` today: no `replaceAll`, `Object.hasOwn`, `Promise.any`, `WeakRef`, `structuredClone`, `findLast` or `Error` cause) | The type checker keeps guarding the baseline |
| Behavior risk | None | Neutral: `getCell` returns early for a negative `row` or `col`, so `items[row]?.[col]` is identical (and `getRowPositions` in the same file already indexes with `items[row]`); the date picker indices are 0 or 1; the radio group `.at(-1)` is the last item (`list[list.length - 1]`, `undefined` when empty either way) |
| Tests | None needed | Grid navigation (`navigation.spec.ts`) and the date picker hand-off are covered; no test for the radio group's initial "last checked" path was found, so a unit test task (T13d) is added if B is chosen |
| Scope of the change | `tsconfig.json` (inherited by `tsconfig.build.json`, which covers `src`; also used by the editor and lint, tests included) | Three files |

**Recommendation: B** (applied). It is behavior-neutral, matches the declared `es2020` baseline, and leaves the type checker as a guard. Corrected 2026-11-25: it does not fix a realistic runtime failure, because the library already requires far newer browsers than `.at()` does. Option A would also have been coherent for the same reason. The real gap is that the documented browser support does not match what the code needs (T13e).

**Acceptance criteria:**

- The chosen option is applied with the smallest change, and `packages/boreal-web-components/package.json` moves to `@types/node` `^26.6.7` with the lockfile refreshed and formatted with the web-components Prettier.
- A before and after build comparison is recorded for the chosen option: build `packages/boreal-web-components` before and after the change and compare `dist/`, `components-build/`, `loader/`, `custom-elements.json`, `src/components.d.ts` and the two generated wrapper files. Option A: no differences. Option B: differences only in the bundles that contain the three call sites.
- If option B is chosen, a unit test for the radio group's initial "last checked" path is added first as task T13d, because no test for it was found.
- On Node 26.13.1 with the turbo cache bypassed: `pnpm build`, lint (0 errors; warnings 9 and 50), the format check, `pnpm peers check`, the web-components tests and coverage (395 suites, 5,816 tests, coverage not lower), the other workspaces' tests and `pnpm validate:all` pass.
- The `@types/node` row of the hold register is removed (the hold is lifted).
- The squash and commit types stay non-releasing (`build`, `refactor`), so the change does not trigger a release by itself.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [x] Given the change, when `pnpm build` runs on Node 26.13.1 with `TURBO_FORCE=true`, then it exits 0 with no `Property 'at' does not exist`. Pass: 7 of 7 tasks successful. _(partly verified, by a different method: the web-components build itself, the task that failed in T13b, exits 0 on Node 26.13.1 with `@types/node` 26.6.7; the full 7-task `pnpm build` was not repeated because the other packages and the generated wrapper sources are unchanged; `pnpm validate:all` runs once on the committed state)_
- [x] Given the change, when `grep -rn "\.at(" packages/boreal-web-components/src` runs (option B only), then no source call remains. Pass: no hits outside the tests. _(checked: 0 hits in the non-test source)_

**Commit:**

```bash
git commit -m "build(web-components): EOA-18870 align the web-components typings with node 26"
```

### Task 13d: Unit test for the radio group initial checked value

**Status:** done 2026-11-25. Commit `4f1e6be1` `test(web-components): EOA-18870 cover the radio group initial checked value`, pushed. 14 tests passing before and after T13c; written by `@testing-subagent` and verified on the main thread (reviewed: no comments, `any`, ticket IDs or `.at`)
**Executor:** @testing-subagent
**Files:**

- `packages/boreal-web-components/src/components/forms/bds-radio/bds-radio-group/__test__/bds-radio-group.initial-value.spec.ts` (create; use the naming of the neighboring specs in that folder)

**Unit tests to cover** _(grouped by spec file)_:

- `initial-value` — when `value` is empty and several children carry `checked` (any mix of `bds-radio`, `bds-radio-button` and `bds-radio-card`), the group takes the `value` of the last checked child in document order
- `initial-value` — a single checked child gives its value
- `initial-value` — no checked child leaves the value empty
- `initial-value` — a checked child without a `value` attribute gives an empty value
- `initial-value` — a non-empty `value` set on the group is not overridden by checked children
- The tests describe the behavior of `componentWillLoad` and pass against the current implementation, which reads the last checked child with `.at(-1)`; they must keep passing unchanged after T13c
- Coverage-phase only; no ticket IDs in test names, no inline comments, no `any`; run only this spec file, with `--max-workers=2`, never the whole suite

**Manual test:** N/A — non-visual task, validated by running the new spec file only.

**Commit:**

```bash
git commit -m "test(web-components): EOA-18870 cover the radio group initial checked value"
```

### Task 13e: Reconcile the documented browser support with what the code requires

**Status:** partly done 2026-11-25. The documentation part was done at the user's request: commit `03ca2db7` `docs(docs): EOA-18870 state the browser support policy` on `chore/EOA-18870_foundation_DG`, pushed; the Welcome page now says "the last 2 versions of Chrome, Edge, Firefox and Safari", consistent with the `bds-grid` page. The technical items (dropping `buildEs5`, raising `target` and `lib`, `browserslist`, a lint rule, a browser matrix) stay deferred until the first real consumer or 1.0; the user decides whether they become their own ticket
**Executor:** main thread (documentation and decision); @frontend-subagent for any config change
**Files:**

- `apps/boreal-docs/src/stories/welcome.mdx` (the "Browser Support" section), `apps/boreal-docs/src/stories/layouts/bds-grid/bds-grid.mdx` (line 132)
- `packages/boreal-web-components/stencil.config.ts` (`buildEs5: 'prod'`), `packages/boreal-web-components/tsconfig.json` (`target` and `lib`), `packages/boreal-web-components/package.json` (a `browserslist` field, if adopted)

**Findings (2026-11-25):**

- There is no enforced browser floor. Two documented statements disagree: the Welcome page says Chrome and Edge 79 or later, Firefox 67 or later and Safari 14 or later ("all modern browsers that support Web Components"); the `bds-grid` page says the last 2 versions of Chrome, Edge, Firefox and Safari.
- The code needs much newer browsers than either statement implies: form-associated custom elements through `attachInternals` (20 source files; MDN Baseline "Widely available" since March 2023), the Popover API (8 files; `popover="manual"` and `showPopover()`; Baseline "Newly available" since January 2025 on the MDN page), `:has()` (9 stylesheets; Baseline December 2023) and `inert` (5 files; Baseline April 2023). `Array.prototype.at` (Baseline March 2022) is older than all of them, so it is not the binding constraint.
- The exact per-browser version numbers were not captured (the MDN compatibility tables did not come through the fetch); take them from `mdn/browser-compat-data` or caniuse when the decision is made.
- Stencil emits `buildEs5: 'prod'`, a legacy ES5 build for browsers that cannot run the library anyway; whether to drop it is part of the decision.

**Wrapper facts (checked 2026-11-25):** `boreal-react` and `boreal-vue` import the `dist-custom-elements` output (`@pxglobal/boreal-web-components/components/*.js`), not the lazy loader, so they need exactly what the web components need and nothing more; `buildEs5: 'prod'` applies only to the `dist` output and does not affect them. They compile to ES2020 (React) and ES2017 (Vue), and their peers (React 19, Vue 3.5) already imply modern browsers. A consuming app's bundler downlevels syntax but does not polyfill APIs. The wrapper QA runs in Chromium; Popover API and form-association behavior could differ in WebKit and Firefox.

**Recommendation (2026-11-25, no real consumers yet):** fix the documentation now, with one statement for both pages (the `bds-grid` wording, "the last 2 versions of Chrome, Edge, Firefox and Safari", matches what the code needs and replaces the Welcome page list that is untrue). Defer the technical items (dropping `buildEs5`, raising `target` and `lib`, `browserslist`, a lint rule, a browser test matrix) until the first real consumer or 1.0, and run the wrapper QA once on WebKit and Firefox before 1.0.

**Acceptance criteria (when picked up):**

- The team decides the policy (for example "the last 2 versions of the evergreen browsers", or explicit minimum versions taken from the compatibility data for the Popover API and form-associated elements).
- The Welcome page and the `bds-grid` page state the same policy, and the decision is recorded.
- Whether to drop `buildEs5`, raise `target` and `lib`, add a `browserslist` field, or add a compatibility lint rule or a browser test matrix is decided and applied or ticketed; any change that consumers can notice (the legacy bundle) is noted in the changelog, and as a pre-1.0 change it is a minor bump.

**Manual test:** to be written when the task is picked up.

**Commit:** none yet.

---

## Wave 3: supporting items (all implemented; the details are settled in T1)

### Task 14: Guard against a local publish

**Status:** done (pushed 2026-11-25, `81b54269`: guard in `scripts-boreal/bin/release.js`, called by the four packages' `release` scripts)
**Executor:** @release-subagent
**Files:** `package.json` (root) and/or the release scripts (the smallest place that covers every release script)

**Acceptance criteria:**

- `release:all`, `release:wc`, `release:react`, `release:vue`, `release:styles`, `release:wc-stack` and `release:publish` refuse to run unless the variable agreed in T1 is set (proposal: `JENKINS_URL`), and a `--dry-run` still works without it.
- The refusal message names the variable and points to `RELEASING.md`.
- The guard complements, and does not replace, limiting CodeArtifact publish permission to the Jenkins role.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [x] Given the variable unset, when `pnpm release:all` runs, then it stops with a clear message before building. Pass: nothing built or published. _(release:all stopped at the first package in 2 s with exit 1; nothing built or published)_
- [x] Given the variable set to any value, when the canonical dry run runs, then the guard does not interfere. Pass: proposed versions printed. _(run through the wrapper with --dry-run and the variable set: exit 0, "No new version to release"; the canonical dry run calls release-it directly, so it bypasses the guard by construction and was not run separately)_
- [x] Given a dry run, when it runs without the variable, then it still works. Pass: proposed versions printed. _(exit 0 without the variable)_

**Commit:**

```bash
git commit -m "build(release): EOA-18870 refuse a local release outside the pipeline"
```

### Task 14b: Release tag helper and tag format check

**Status:** done (pushed 2026-11-25, `85f7ff20`; follow-up `63a569e7` (committed, not pushed) moves the `release:tag` command into `scripts-boreal` and calls it from the root with `--filter`, the same pattern as `dev:pack:*`, and the confirmation prompt was tested through it in a pipe and in a pty; the tag push in the helper uses --no-verify so the hook does not run the unit suite for one tag; the tag date is the local calendar day) (added 2026-11-25 by the user's decision, to avoid typos in the release tag)
**Executor:** @release-subagent
**Files:**

- `scripts-boreal/lib/release-tag.js` (create): the tag pattern, the name generation and the checks, shared by both scripts
- `scripts-boreal/bin/release-tag.js` (create): the helper behind `pnpm release:tag`
- `scripts-boreal/bin/check-release-tag.js` (create): reads the refs a push sends and rejects a malformed release tag
- `scripts-boreal/lib/cmd.js` (modify): a method that runs a command and returns its output
- `package.json` (root, modify: the `release:tag` script) and `scripts-boreal/package.json` (only if a script or bin entry is needed)
- `.husky/pre-push` (modify): call the check before the unit suite

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: `Cmd.run` (`scripts-boreal/lib/cmd.js`) runs a command with inherited stdio and returns nothing, so it cannot capture `git` output; `Cmd.tgzName` shows the existing way to capture output (`execa`). The callers of `Cmd` (`bin/boreal-pack.js`, `lib/install.js`) must not change behavior. Decide: extend `Cmd` first with a method that returns the output, and reuse `Logger`, instead of a parallel helper.
- [x] Hook: `.husky/pre-push` is one line (`cd packages/boreal-web-components && pnpm exec stencil test --spec`) and does not read stdin. Git sends one line per pushed ref on stdin (`<local ref> <local sha> <remote ref> <remote sha>`), so the check must read stdin before the tests run. release-it pushes with `--no-verify`, so it never reaches the hook, and its `@pxglobal/<package>@<version>` tags do not match the release pattern anyway.
- [x] Boundary cases: a tag that starts with `release` but does not match is rejected; tags that do not start with `release` are ignored; an impossible calendar date (`release-2026-13-45`) is rejected; a suffix `-1` is rejected (the first release of a day has no suffix); a deletion (all-zero local sha) is ignored; `--no-verify` bypasses the client check, so the strict regex in Jenkins stays the real guard.
- [x] Default state: a second release on the same date gets `-2`, a third `-3`; a name is never reused.
- [x] Reactivity: not applicable.

**Acceptance criteria:**

- One exported pattern is the single source for both scripts: `release-YYYY-MM-DD` with an optional suffix `-2`, `-3`, and so on, plus a real calendar date check. The same regex is documented in `RELEASING.md` (T9) and handed to DevOps for the Jenkins filter.
- `pnpm release:tag` runs from the repository root and: requires the branch `develop`, a clean tree, and `HEAD` equal to `origin/develop` after `git fetch origin develop --tags`; refuses when `HEAD` already carries a release tag; builds the name from today's date with the next free suffix; shows the commit and the commits since the previous release tag; asks for confirmation (`--yes` skips it, `--dry-run` only prints); creates an annotated tag (message `Release <name>`) and pushes only that tag. It never runs a release locally.
- The pre-push check rejects a malformed `release*` tag with a message that shows the expected format and `pnpm release:tag`, lets every other ref through, and ordinary pushes still run the unit suite.
- Reuses and extends `Cmd` and `Logger`; ESM, JSDoc on exported API only, no inline comments, no `any`-style shortcuts.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate against a temporary bare repository used as `origin`, never the real remote.

- [x] Given a temporary clone on `develop` equal to its origin, when `pnpm release:tag --dry-run` runs, then it prints the tag name and creates nothing. Pass: no tag exists afterwards.
- [x] Given the same clone, when `pnpm release:tag --yes` runs, then `release-YYYY-MM-DD` exists on the temporary origin; when it runs again the same day on a new commit, then `release-YYYY-MM-DD-2` is created. Pass: both tags are annotated.
- [x] Given a dirty tree, another branch, a clone behind `origin/develop`, or a `HEAD` that already has a release tag, when the helper runs, then it refuses with a clear message. Pass: nothing created or pushed.
- [x] Given synthetic push lines on stdin, when `node scripts-boreal/bin/check-release-tag.js` runs, then `refs/tags/release-2026-1-5` and `refs/tags/release-2026-13-45` are rejected, `refs/tags/release-2026-11-25` and `refs/tags/@pxglobal/boreal-react@0.18.1` pass, and a tag deletion is ignored. Pass: exit codes 1, 1, 0, 0, 0.

**Commit:**

```bash
git commit -m "build(release): EOA-18870 add the release tag helper and tag format check"
```

### Task 14c: Unit tests for the release tag helper

**Status:** done (pushed 2026-11-25 by the user, `8befbf4e`; 179 tests pass in scripts-boreal, 99.09% statements, 100% branches; release-tag.js and cmd.js 100% per the subagent report, only package totals re-run)
**Executor:** @testing-subagent
**Files:**

- `scripts-boreal/lib/__tests__/release-tag.spec.js` (create)
- `scripts-boreal/lib/__tests__/cmd.spec.js` (modify: the new output method)

**Unit tests to cover** _(grouped by spec file)_:

- `release-tag` pattern: accepts the plain date, a `-2` and a `-10` suffix; rejects `-1`, a missing zero pad, an impossible date, uppercase, extra text and an `@pxglobal/*` name.
- `release-tag` name generation: today's date with no suffix, then `-2`, `-3` when names exist; never reuses a name.
- `release-tag` preconditions through an injected command runner: not on `develop`, dirty tree, behind or ahead of `origin/develop`, `HEAD` already tagged, tag already on the remote.
- `release-tag` push-line parsing: several refs in one push, deletions ignored, non-tag refs ignored, a malformed release tag reported with its name.
- `cmd`: the new method returns the output on success and logs and rethrows on failure, and the existing `run` and `tgzName` tests still pass.
- Coverage-phase only; `scripts-boreal` keeps meeting its 80% thresholds (98% statements at the last check).
- No ticket IDs in test names, no inline comments, no real `git` or network calls.

**Manual test:** N/A — non-visual task, validated with `pnpm --filter scripts-boreal test:coverage` and the coverage report.

**Commit:**

```bash
git commit -m "test(scripts): EOA-18870 cover the release tag helper"
```

### Task 15: Root `verify` script for the validation steps

**Status:** done (pushed 2026-11-25, `11786bc9`; `pnpm verify` exits 0 in about 6 min with 396 suites and 5,881 tests; a deliberate build failure stopped it with exit 1 and no later step ran)
**Executor:** @release-subagent
**Files:** `package.json` (root)

**Acceptance criteria:**

- A script named `verify` (not `ci`, which is a pnpm built-in) runs the Job 1 steps in order: build, lint, format check (filtered as in the standard gates, or all workspaces once T2 is merged), the web-components coverage run, the other workspaces' tests, `pnpm peers check`, and `pnpm validate:all` if T1 puts it in the PR job. Installing stays a separate `pnpm ci` step.
- Stops at the first failure and exits non-zero.
- DevOps calls the script, so the commands live in the repository and change with a PR.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [x] Given a clean checkout after `pnpm ci`, when `pnpm verify` runs, then it exits 0. Pass: every step runs.
- [x] Given a deliberately failing lint rule on a throwaway branch, when it runs, then it stops there and exits non-zero. Pass: later steps do not run. _(run with a syntax error probe, not a lint rule: an `any` is only a warning here; it failed at the build step, the first step of the same chain)_

**Commit:**

```bash
git commit -m "build(deps): EOA-18870 add the verify script for the validation job"
```

### Task 16: `[skip ci]` marker in the release commit message

**Status:** done in the repository (committed locally 2026-11-25, `21e30638`, not pushed yet); one item stays open: that Jenkins starts no validation build after release-it's commit, checked in the T19 rehearsal
**Executor:** @release-subagent
**Files:** the four `.release-it.json` files (`git.commitMessage`)

**Acceptance criteria:**

- The marker is added as a second layer next to skipping by author in Jenkins. It is harmless where Jenkins does not recognize it (recognizing it needs a plugin such as SCM Skip; T1 records whether it does).
- Checked on 2026-11-25: `chore(release): * release @pxglobal/boreal-web-components v0.17.0 [skip ci]` passes commitlint (about 75 characters), the changelog parser reads it as type `chore` and scope `release`, and the existing changelogs contain no release commits.
- The tag message and the changelog heading logic are unchanged.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [x] Given the new message, when passed through `pnpm exec commitlint`, then it exits 0. Pass: exit code 0. _(all four rendered messages exit 0, 64 to 77 characters; a forced-bump dry run prints the commit with the marker and the tag annotation without it)_
- [ ] Given the T19 rehearsal, when release-it commits, then Jenkins does not start a validation build. Pass: no new build.

**Commit:**

```bash
git commit -m "build(release): EOA-18870 mark release commits to skip the validation job"
```

### Task 17: Repository side of the Storybook deployment

**Status:** done in the repository (committed locally 2026-11-25, `4148c8a1`, not pushed yet; docs-only change in `RELEASING.md`, no script changed; the real Chromatic upload and the skip check are verified when DevOps wires the stage, in T19) (the Jenkins Storybook stage itself stays pending by DevOps's initial scope; wiring it is tracked in T19)
**Executor:** @release-subagent
**Files:** `package.json` (root, only if the script needs a change), `RELEASING.md` (covered with T9)

**Integration research pass (complete before writing acceptance criteria):**

Read the actual current source of each file below before finalizing this task's scope.

- [x] Call sites: `deploy:docs` is `turbo run build --filter=@pxglobal/boreal-docs... && dotenv -- pnpm --filter @pxglobal/boreal-docs run chromatic`, and `release:publish` is `release:all && deploy:docs`. The docs `chromatic` script is `chromatic --exit-zero-on-changes --storybook-build-dir=storybook-static`. _(read: `deploy:docs`, `release:publish` and the docs `chromatic` script are as described; no change needed)_
- [x] Boundary case: checked on 2026-11-25 that `dotenv -- <command>` runs without a `.env` file and passes the environment through, so `CHROMATIC_PROJECT_TOKEN` can come from a Jenkins credential. Confirm no other script reads `.env` directly. _(re-checked with a dummy token and no `.env`: `dotenv --` passes it through; only `deploy:docs` calls `dotenv`, and the Chromatic CLI reads the token from the environment)_
- [x] Default state: when nothing was released, the stage must be skippable. Decide how the job knows (for example whether the run created a `@pxglobal/*` tag at `HEAD`) and document the exact command. _(decided: the stage runs only when `git rev-list --count "$(git rev-parse '<release-tag>^{commit}')"..HEAD` is above 0, because each released package adds a release commit; tested in a throwaway repository, 0 without a release commit and 1 with one; confirmed in the T19 rehearsal)_
- [x] Reactivity: not applicable.

**Acceptance criteria:**

- `pnpm deploy:docs` works non-interactively with the token taken from the environment and no `.env` file (the build step is verified locally; the real Chromatic upload is verified when DevOps wires the stage).
- `RELEASING.md` describes the Storybook stage as pending, with its conditions: it runs after a successful release, it is skipped when nothing was released (with the documented command), the token is a Jenkins credential and is never committed, and the Welcome page and "What's new" show the released version afterwards.
- No change to `release:publish` unless the research shows it breaks in CI.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with the commands, without uploading anything.

- [x] Given no `.env` file and a dummy token in the environment, when `pnpm exec dotenv -- node -e "console.log(Boolean(process.env.CHROMATIC_PROJECT_TOKEN))"` runs, then it prints `true`. Pass: exit code 0. _(prints `true` with a dummy token and exit 0; `false` without it)_
- [x] Given a clean checkout, when `pnpm exec turbo run build --filter=@pxglobal/boreal-docs...` runs, then it exits 0. Pass: the Storybook build output exists. _(`turbo run build --filter=@pxglobal/boreal-docs... --concurrency=2`: 3 tasks, none cached, 41 s, exit 0; `storybook-static` holds `index.html` and `iframe.html`)_

**Commit (only if a file other than `RELEASING.md` changes):**

```bash
git commit -m "build(docs): EOA-18870 make the storybook deploy runnable from the pipeline"
```

---

## Wave 4: verification, handoff and cutover

### Task 18: First-release readiness check on `develop`

**Status:** pending (after T5, T6, T7)
**Executor:** @release-subagent (dry runs), main thread (reading the results)
**Files:** none (verification only)

**Acceptance criteria:**

- `RELEASING.md` check 7 holds on `develop`: the last tag of each package equals its `package.json` version (web-components 0.17.0, react 0.18.0, vue 0.18.0, style-guidelines 0.15.0 at the time of writing).
- The dry-run matrix is repeated on a throwaway worktree of the merged `develop` and matches the findings in "Context": nothing to release as it stands; a `feat(web-components)` releases web-components and both wrappers; a React-only `fix` releases React alone.
- The first-release rule is written down: the first Jenkins release must include a releasable web-components change, so the wrappers publish with it.
- The standard gates and the Node 26 gates pass on the merged `develop`. Local throwaway commits are never pushed.

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with the dry runs.

- [ ] Given a throwaway worktree with a local `feat(web-components)` commit, when the canonical dry run runs for the four packages, then web-components and both wrappers get a version and style-guidelines is skipped. Pass: matches the table.
- [ ] Given a worktree with a local `fix(react)` commit, when the dry runs run, then only React gets a version. Pass: matches the table.

**Commit:** none.

### Task 19: Jenkins handoff and acceptance with DevOps

**Status:** in progress (started 2026-12-18; owners: DevOps and the user; the main thread prepares and reads the results). The Jenkinsfiles now exist on the foundation branch, so the work is split into T19a to T19e below; the criteria in this block stay as the acceptance list
**Executor:** main thread (no executor); the sub-tasks name their own
**Files:** see T19a to T19c

**Acceptance criteria:**

- DevOps has the final job specification: the validation commands per scenario (push, PR, merge to `develop`), the release job guards and steps, the weekly checks, and the non-negotiables (all in the meeting notes), with the answers from T1.
- Validation job acceptance: green on a test PR; skipped for release commits; a failing lint or test turns it red.
- Release job rehearsal against the CodeArtifact test repository, from a throwaway branch and tag: the tag matches only the release pattern; the job checks out `develop` by name, fails when `origin/develop` is not the tagged commit, runs `pnpm release:all`, publishes in order (web-components, React, Vue), and commits and tags per package; the job does not re-trigger on its own tags or commits.
- `npm view <package>@<version> dependencies` against CodeArtifact shows an exact web-components version, not `workspace:*`.
- The `npm.skipChecks` result (T6) and the CEM report against the test repository (T7) are recorded.
- A failed push after a successful publish raises an alert (or the gap is recorded as an open risk).
- The DevOps confirmations carried over from T1 are recorded: the strict Jenkins tag filter (the T14b regex) with a notification for a tag that starts with `release` but does not match; skipping release commits by message or author without a plugin; the PR title check (or the post-merge `commitlint` on `develop` builds); that `JENKINS_URL` exists inside the agents (the T14 guard); and which principals can publish to CodeArtifact.
- A pull request cannot be merged while the validation job is red once "Minimum successful builds" is enabled in Bitbucket (see T20).

**Manual test _(required — not waiveable)_:**

Non-visual task. Validate with the Jenkins runs.

- [ ] Given a test PR, when the validation job runs, then it passes and reports each step. Pass: green.
- [ ] Given the rehearsal tag, when the release job runs against the test repository, then the packages publish in order and the checks above hold. Pass: recorded results.

**Commit:** none for this task; the commits belong to T19a to T19c.

**Findings from the first Jenkins runs (PR-224, commit `08d3867`; recorded 2026-12-18):**

| Run | Result | What the log shows |
| --- | --- | --- |
| 2, 3, 4 | Failed in about 2 s, exit 127 | `corepack: not found`, then `pnpm: not found`. `pnpm ci` never ran: in `corepack enable && pnpm ci` the failed first command skips the second, and the script went on to `pnpm verify` |
| 5 | Failed | 424 suites: 8 failed (7 with `signal=SIGKILL`, 1 timeout of 22.5 s that took 175 s). 6,967 of 6,968 tests passed |
| 6 | Failed | 441 suites: 10 failed, all `signal=SIGKILL`. 9,056 of 9,056 tests passed. 441 equals 424 plus the 17 spec files added by the one `develop` commit this branch lacks (`4254d23c`): consistent with Jenkins building the PR merged with `develop`, not confirmed |

- The Jenkinsfile did not change between runs 2 and 6, so something outside it changed between runs 4 and 5 (image, agent or job). Not yet known which.
- The runs ended by the script's own non-zero exit (127, then 1), not by an abort: in runs 5 and 6 Jest printed its full summary first, which a killed build would not do. Not seen: the `Finished:` line of run 6. Unexplained: the build list shows 7m27s for run 6 while its stage shows 14m36s.
- Stencil 4.45.2 (`validateWorkers`): 8 workers by default, 4 with `--ci`, `--max-workers` overrides both, and `maxConcurrentWorkers` in `stencil.config.ts` is used when neither is passed. Stencil always hands `--max-workers=N` to Jest, so a Jest `maxWorkers` in `testing.config.ts` has no effect.
- OOM is a hypothesis: nothing in the logs shows a memory figure or an `OOMKilled` event, and DevOps saw no issue in EKS but could not rule it out.
- `pnpm verify` stops at its first failing gate: `peers check` and `validate:all` have not run yet on the agent.

### Task 19a: Validate job runs green on the agent

**Status:** pending
**Executor:** main thread (Phase 0 evidence and reading the run); @release-subagent (Jenkinsfile and config edits)
**Files:** `Jenkinsfile-validate`, `Jenkinsfile-release` (revert and diagnostics), `packages/boreal-web-components/testing.config.ts` (revert), `packages/boreal-web-components/stencil.config.ts`

**Acceptance criteria:**

- Evidence collected before any run: the top of the run 5 and run 6 consoles (pod and image lines, the `corepack enable` output), the `Finished:` line and start and end times of run 6, and the push date of `nodejs:26` in ECR (one question to DevOps). Recorded in T19 with what it explains about why pnpm appeared.
- The unstaged `npm install -g pnpm@12.18.0` lines and the `testing.config.ts` change are reverted (runs 5 and 6 found pnpm without them; the Jest `maxWorkers` setting is overridden by Stencil's own argument).
- The worker cap is read from an environment variable as `maxConcurrentWorkers` in `stencil.config.ts`. With the variable unset, local runs are unchanged. Fallback if the check below fails: pass `--max-workers=2` in the `test:coverage` script.
- A diagnostics block before `pnpm verify` prints `node -v`, `pnpm -v`, `corepack --version`, `nproc`, and the cgroup `memory.max` and `memory.events` (the `oom_kill` counter), trying the v2 and v1 paths. It never fails the build.
- The `bds-search-bar.methods` spec is run alone with 2 workers, locally, one command at a time.
- The decision on merging `develop` into the branch is recorded (Jenkins already merges at build time, so a merge only aligns local runs; one newer commit, no conflicts expected). If done, it goes in the same push.
- One Jenkins run on PR-224 and its outcome recorded: green; SIGKILL with `oom_kill` above 0 (raise the memory, or ask DevOps whether the limit is applied); SIGKILL with `oom_kill` 0 (the killer is something else; investigate before changing anything); or only the search-bar timeout (fix that spec).

**Manual test _(required — not waiveable)_:**

- [ ] Given the worker cap set to 2, when a Jest config dump (`--showConfig`) runs on one spec, then it shows 2 workers; with the variable unset it shows the default. Pass: both outputs recorded.
- [ ] Given the pushed change, when the validation job runs on PR-224, then it passes, or the diagnostics identify the cause. Pass: the run's result and diagnostics recorded in T19.

**Commit:** to be confirmed with the user (title only; no commit without the user's confirmation of the exact message).

### Task 19b: Validate job aligned with the handoff

**Status:** pending (after T19a)
**Executor:** @release-subagent
**Files:** `Jenkinsfile-validate`

**Acceptance criteria:**

- Triggers: PRs that target `develop`, and `develop`. `tag "v*"` is removed (the tags here are `release-…` and `@pxglobal/…@…`; the tag belongs to the release job). Recorded as a deliberate deviation from the meeting notes ("every push to a branch"): a push to a branch with no PR is not built, to save runs of about 15 minutes. Confirm with DevOps.
- Two builds per merge (the PR build, then `develop` once) stay, by design (meeting notes, "Does Job 1 run once per merge?"). Trimming the post-merge run waits for real run times.
- Release commits are skipped on `develop` (by author or by `changelog '^chore\\(release\\):.*'`), and a newer commit aborts the older build of the same branch (validation job only). Whether their Jenkins recognizes `[skip ci]` is not verified.
- `HUSKY=0` is set; whether `pnpm ci` runs husky on the agent is checked first.
- The squash-message check stays on `develop` only.
- A dry-run stage on PR builds runs the release dry run from `RELEASING.md`. Preconditions not yet verified: PR builds fetch the tags, and the CEM step can reach the registry without credentials. If either fails, record it and drop the stage.

**Manual test _(required — not waiveable)_:**

- [ ] Given a test PR, when the validation job runs, then it is green and reports each step. Pass: green.
- [ ] Given a failing lint or test, when the job runs, then it turns red. Pass: red.
- [ ] Given a release commit on `develop`, when it lands, then no validation build starts. Pass: recorded after the first release.

**Commit:** to be confirmed with the user.

### Task 19c: Release job readiness without a test repository

**Status:** pending (after the cutover PR, T5, T6 and T16, and the DevOps answers). Owners: DevOps and the user
**Executor:** main thread; @release-subagent (Jenkinsfile-release edits)
**Files:** `Jenkinsfile-release`; `RELEASING.md` only if the recovery below changes it

**Context:** a copy of the repository and a Jenkins job variant are not available (permissions and dependencies), and a CodeArtifact test repository is not believed to exist. This is treated as the realistic scenario. A request to DevOps for a test repository and a way to publish to it stays open; if granted, the rehearsal in the handoff (section 6) replaces the fallback here.

**Acceptance criteria:**

- Local rehearsals, no infra cost: the dry-run matrix (T18); and the commit, tag and push mechanics against a local bare git remote (`git.pushRepo`, `--no-npm.publish`, `JENKINS_URL` set by hand). The second one is an idea not yet tried.
- A preflight in `Jenkinsfile-release` before release-it starts: the tag matches the release pattern; `origin/develop` equals the tagged commit; a git identity exists; `JENKINS_URL` is present; a registry read check (`npm view @pxglobal/boreal-react`) answers "not found", not an auth or connection error; `node -v` and `pnpm -v` are printed. The preflight logic is exercised locally for each failing condition.
- `pnpm release:all` is enabled only after the cutover PR is merged and the preflight is in. Concurrent builds are disabled for the job (DevOps). Whether release-it needs `--ci` on Jenkins is not verified; it is settled in the first run's preflight or by DevOps.
- `pnpm verify` stays in the release job (handoff, step 5), with the same memory and worker settings as T19a.
- The recovery for "published without a tag" is written and its git half tried against the local bare remote.
- An alert for a failed push after a successful publish is requested from DevOps, or the gap is recorded as an open risk.
- DevOps confirms: push rights of the service account on `develop`; publish rights on the repository; `JENKINS_URL` inside the agent; the tag filter and the notification for a malformed `release*` tag; whether Jenkins picks up tags at all.
- The residual-risk statement below is shown to the user and the release leads, and their decision (accept, or require a test repository first) is recorded with its date. Not decided by the main thread.

**Residual risk of a first release with no rehearsal (what can fail, and whether it is inevitable):**

| Failure point | Effect | Recovery |
| --- | --- | --- |
| Before the publish (checks, build, fetch, branch, credentials, preflight) | Nothing published, nothing pushed | Re-run the job from the same tag; cost is the run |
| The first publish is rejected (auth, permission, registry) | Nothing published | Fix the cause, re-run |
| A later package fails after web-components was published | A partial release: web-components out, a wrapper still on the old version | Re-run: packages with no new commits are skipped (RELEASING.md, "Finishing a partial release"); not yet tried on Jenkins |
| Publish succeeded, commit, tag or push failed | The package is in CodeArtifact without its commit and tag; a re-run fails on that version (immutable) | "Published without a tag" in RELEASING.md (a proposal, untried); needs the alert |
| A package is published with wrong content (for example `workspace:*` left in) | A permanent bad version | Publish a corrected version; the audience is limited to those with CodeArtifact access, to be confirmed |
| A wrong version number is computed | A permanent version | Prevented beforehand by the local dry-run matrix (T18) |

None of these is certain. The inevitable part is the exposure: the first real run is also the first test of every step that was not rehearsed. Damage happens only if a step fails, and the failures after the first publish are the costly ones.

**Manual test _(required — not waiveable)_:**

- [ ] Given a local bare remote, when the release mechanics run with the publish disabled, then the commit, tag and push appear on the bare remote and the recovery steps work. Pass: output recorded.
- [ ] Given each broken preflight condition (tag, moved `develop`, missing identity), when the preflight logic runs locally, then it stops before release-it. Pass: one recorded result per condition.
- [ ] Given the first real release, when the job runs, then the packages publish in order with one commit and one tag each. Pass: recorded in T21.

**Commit:** to be confirmed with the user.

### Task 19d: Weekly checks job (Job 3)

**Status:** pending (DevOps)
**Executor:** none (Jenkins configuration by DevOps)
**Files:** none

**Acceptance criteria:**

- A scheduled, non-blocking job runs `pnpm audit --prod --audit-level high` and `pnpm outdated -r` (meeting notes, Job 3). No repository change.

**Manual test _(required — not waiveable)_:**

- [ ] Given the schedule, when the job runs once, then it reports without failing the pipeline. Pass: recorded.

**Commit:** none.

### Task 19e: Reconcile the Corepack statements with the observed Node 26 install

**Status:** pending (needs the user's decision on what to correct)
**Executor:** main thread
**Files:** this plan (T13 note), `ai-work/meetings/2026-11-25-t19-jenkins-handoff-package.md`

**Acceptance criteria:**

- T13 says "Corepack ships with Node 26.13.1 (checked: 0.34.7)". A check on 2026-12-18 of the local fnm install of Node 26.13.1 found `node`, `npm` and `npx` and no `corepack`. How the earlier check found Corepack is not known.
- The handoff says Jenkins uses "pnpm 12.18.0 through corepack", and the agent image lacked both `corepack` and `pnpm` in runs 2 to 4. Decide with the user what the handoff and the README should say (how pnpm gets onto the agent and onto a contributor's machine), after the Phase 0 evidence of T19a.

**Manual test _(required — not waiveable)_:**

- [ ] Given the decision, when the statements are corrected, then no document claims Corepack ships with Node 26 unless that was verified. Pass: grep of the plan, handoff, README and RELEASING.md.

**Commit:** none (ai-work is git-excluded); a change to `README.md` or `RELEASING.md` is confirmed with the user separately.

### Task 20: Cutover: Bitbucket, branches and announcement

**Status:** pending (owners: the user and DevOps; after T19)
**Executor:** main thread (no executor)
**Files:** none

**Acceptance criteria:**

- Freeze: agree a window with no merges, then merge `release/current` into `develop` one last time (fast-forward if possible), so both point to the same commit.
- Merge the cutover PR (T5, T6, T9, T10, T16, T17; T11 and T12 are local-only and wait for the first release test) into `develop`.
- Bitbucket: the default branch is already `develop` (seen in the repository settings on 2026-11-25); the branching model's Development branch still reads `release/current` (inherited from the project settings), so set it to the default branch with custom settings for this repository only, not at project level; branch permissions on `develop` (today there is none; add the same protection as `master`: no history rewriting and no deletion, with `release-management` exempt from deletion, and optionally "changes require a pull request" with the Jenkins service account exempt); the merge check "Minimum successful builds" (currently disabled, inherited) enabled with a minimum of 1 once the validation job reports its status to Bitbucket; tag restrictions as decided in T1; `release/current` made read-only, then retired once nothing depends on it.
- Open PRs are retargeted to `develop`. Local branches that were cut from `release/current` rebase with the recipe in `.agents/memory/git-rebase-onto-after-squash-merged-base-pr.md` (updated in T12).
- The team is told: where to open PRs, the PR title rule, the tag trigger, and that `develop` is not merged into during a release.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [ ] Given a new PR, when opened, then it targets `develop` by default. Pass: target branch reads `develop`.
- [ ] Given `release/current`, when someone tries to push or merge, then it is rejected. Pass: read-only.

**Commit:** none.

### Task 21: Close-out

**Status:** pending (after T11 and T12, which wait for the first release test)
**Executor:** main thread (no executor)
**Files:** `ai-work/meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md`, `ai-work/plans/EOA-18870-ci-cd-pipeline-release-automation.md`, `ai-work/plans/INDEX.md`, this plan

**Acceptance criteria:**

- The meeting notes' decisions table is complete and their outcome section states the final state.
- The umbrella plan's P-table points to this plan: P3, P5, P6, P7, P9, P10 and P11 are marked done, superseded or open with their owner.
- The ticket brief's acceptance criteria are ticked, and the Jira status change is offered to the user (not changed without their instruction).
- Every task T1 to T20 is completed, including T13b and T14 to T17. A task is re-scoped into its own ticket only with the user's confirmation, and this plan is not marked `done` before that.
- `ai-work/plans/INDEX.md` is updated.

**Manual test _(required — not waiveable)_:**

Non-visual task.

- [ ] Given the ticket brief, when each acceptance criterion is checked against evidence, then every one is ticked or has a named open item. Pass: no unchecked criterion without an owner.

**Commit:** none.

---

## Definition of Done

- Every task is done; a task is re-scoped only with the user's confirmation.
- `develop` is the default branch, `release/current` is retired, and Jenkins runs the validation job and the tag-triggered release job as rehearsed in T19.
- The first release publishes web-components, React and Vue to CodeArtifact in order, with one commit and one tag per released package.
- No document, script or agent file names `release/current` as a working branch.
