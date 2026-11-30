# Jenkins handoff package for DevOps (plan task T19)

**Date:** 2026-11-25
**Plan:** `ai-work/plans/EOA-18870-jenkins-develop-release-pipeline.md` (T19)
**Background:** `ai-work/meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md` (decisions, risks, details)

This is the document to hand over. It says what is ready in the repository, what the three jobs must run, what DevOps has to confirm, and how to rehearse before the cutover. Commands marked _proposal_ are suggestions for DevOps to adapt; everything else was run in this repository.

## 1. What the repository gives DevOps

| Item                                                                   | Where                                                                                | State                                                         |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| `pnpm verify`: build, lint, format check, tests, peers check, `validate:all`, in order, stops at the first failure | Foundation PR (root `package.json`)                                                  | Pushed, PR open or about to be                                |
| `pnpm release:tag`: creates and pushes `release-YYYY-MM-DD` (`-2`, `-3`)                                           | Foundation PR (`scripts-boreal`)                                                     | Pushed                                                        |
| Pre-push check that rejects a malformed `release*` tag                 | Foundation PR (`.husky/pre-push`)                                                    | Pushed                                                        |
| Guard: release scripts refuse to run unless `JENKINS_URL` is set (`--dry-run` still works) | Foundation PR (`scripts-boreal/bin/release.js`)                                      | Pushed                                                        |
| CEM breaking-change check reads the published manifest from the configured registry                                | Foundation PR (`check-cem-changes.ts`)                                               | Pushed; against CodeArtifact it is checked in the rehearsal   |
| Turbo caches the wrapper generated sources correctly                   | Foundation PR (`packages/boreal-web-components/turbo.json`)                          | Pushed. Once merged, a shared turbo cache is safe             |
| Node 26.13.1 pin (`.node-version`, `.nvmrc`); `engines.node` range unchanged                                       | Foundation PR                                                                        | Pushed                                                        |
| `requireBranch: develop`, `npm.skipChecks: true`, `[skip ci]` in the release commit message                       | Cutover PR (`packages/*/.release-it.json`)                                           | Committed locally, **merges after the rehearsal**             |
| `RELEASING.md`, `README.md`, `CONTRIBUTING.md` for the new flow        | Cutover PR                                                                           | Committed locally                                             |

Job 2 needs the cutover PR, because release-it refuses to run from `develop` until `requireBranch` changes. See section 5 for how to rehearse before that PR merges.

## 2. Job 1: validation

Runs on every push to a branch, every PR update and every merge to `develop`. Environment: Node 26, pnpm 12.18.0 through corepack, `HUSKY=0`, a fresh checkout per build.

| Step | Command                                                | Why                                                                           |
| ---- | ------------------------------------------------------ | ----------------------------------------------------------------------------- |
| 1    | `corepack enable && pnpm ci`                           | Clean install from the lockfile; fails when the lockfile is out of sync       |
| 2    | `pnpm verify`                                          | All the gates, in the right order. About 6 minutes on a laptop with a warm cache; the first run on an agent will be slower |

| Scenario                      | What to do                                                                                                                      |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Push to a branch, PR update   | Run steps 1 and 2                                                                                                               |
| Merge to `develop`            | Run steps 1 and 2; after the merge also check the squash message: `pnpm exec commitlint --from HEAD~1 --to HEAD` (_proposal_)   |
| Release commit on `develop`   | Skip the job. The commit message starts with `chore(release):` and ends with `[skip ci]`. Use `when { not { changelog '^chore\\(release\\):.*' } }`, or skip by the service account's author. No plugin needed |
| A newer commit arrives        | Abort the older build for the same branch                                                                                        |

`pnpm verify` is one script, so a change to a gate is a pull request and not a Jenkins edit. A merge check "Minimum successful builds" can be enabled on `develop` once the job reports its status to Bitbucket.

## 3. Job 2: release

Trigger: a tag that matches the release pattern, and nothing else.

- **Pattern:** `^release-[0-9]{4}-[0-9]{2}-[0-9]{2}(-([2-9]|[1-9][0-9]+))?$`. `release-2026-11-25`, `release-2026-11-25-2` and `release-2026-11-25-10` match; `release-2026-11-25-1` and `release-2026-1-5` do not. A tag that starts with `release` but does not match should send a notification.
- **Never react to** `@pxglobal/*` tags. release-it pushes those itself (`@pxglobal/<package>@<version>`); if the job reacted to them it would loop.
- **One release at a time:** concurrent builds disabled for this job.
- **Environment:** Node 26, pnpm 12.18.0, `HUSKY=0`, a fresh checkout, `JENKINS_URL` present (Jenkins normally sets it; confirm inside the agent).

| Step | Command or action                                                                                                                                                       | Notes                                                                                              |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| 1    | Check the tag name against the pattern                                                                                                                                  | Fail early otherwise                                                                               |
| 2    | `git fetch origin develop --tags`, then `git checkout -B develop origin/develop`                                                                                          | _Proposal._ release-it refuses a detached HEAD; it needs the branch by name and all tags           |
| 3    | Fail unless `[ "$(git rev-parse origin/develop)" = "$(git rev-parse '<tag>^{commit}')" ]`                                                                                 | _Proposal._ A merge during the run would make the final push fail after the publish                |
| 4    | `pnpm ci`                                                                                                                                                               |                                                                                                    |
| 5    | `pnpm verify`                                                                                                                                                           | The publish cannot be undone, so the gates run again on this exact commit                          |
| 6    | Write the `.npmrc`: scope `@pxglobal` to the CodeArtifact repository, plus a fresh temporary token                                                                       | DevOps writes this step. The token expires (12 hours by default)                                   |
| 7    | `pnpm release:all`                                                                                                                                                      | Publishes in order (web-components, then React and Vue). React and Vue must be published by pnpm: it rewrites `workspace:*` to exact versions. Plain `npm publish` leaves `workspace:*` and breaks consumers |
| 8    | Storybook stage: **pending**, not in the first job                                                                                                                       | When added, it runs after a successful release and only when `git rev-list --count "$(git rev-parse '<tag>^{commit}')"..HEAD` is above 0 |

What release-it does inside step 7, per package: build, bump the version, write the changelog, publish, then commit, tag and push (`--follow-tags --no-verify`) to `develop`. It publishes **before** it commits and pushes.

Failure to know about: if the publish succeeds and the push is rejected, the package is in CodeArtifact without its commit and tag. Versions are immutable, so a re-run fails on that version. This needs an **alert** and the recovery in `RELEASING.md` ("Published without a tag", currently a proposal).

The service account needs: push rights for commits and tags on `develop` (branch permissions are off today, so direct pushes work), and a git identity.

## 4. Job 3: weekly checks (non-blocking)

`pnpm audit --prod --audit-level high` (high and critical findings are fixed within two weeks) and `pnpm outdated -r`. No repository change needed.

## 5. What DevOps has to confirm

| #   | Confirmation                                                                                                        | How to check                                                                                  |
| --- | ------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| 1   | The strict tag filter above, plus the notification for a malformed `release*` tag                                    | Push `release-2026-1-5` on a throwaway repository: a notification, no run                     |
| 2   | `JENKINS_URL` exists inside the agents (the repository guard depends on it)                                          | Print it in a test build. If it is missing, define a variable in the Jenkinsfile and tell us the name; it is a one-line change |
| 3   | Which principals can publish to CodeArtifact; ideally only the Jenkins role                                          | Ask the repository owner; this is the real protection against a local publish                 |
| 4   | The release commit does not start Job 1                                                                              | Rehearsal: no new build after release-it's commit                                             |
| 5   | The PR title check (`CHANGE_TITLE`) or the post-merge `commitlint` on `develop`                                       | Rehearsal                                                                                     |
| 6   | The CodeArtifact repository, a test repository, and package origin controls for `@pxglobal/*`                         | From DevOps. Versions are immutable: always rehearse in the test repository                   |
| 7   | The proxy certificate for the agents. pnpm 12 ignores `NODE_EXTRA_CA_CERTS` and reads `cafile` in `.npmrc`            | A test build installs and publishes without disabling certificate checks                      |
| 8   | The repository URL and the consumer login command for the README install section                                    | DevOps provides them; we replace the placeholders                                             |
| 9   | Whether Bitbucket can restrict who creates release tags; if not, the release leads' rule in `RELEASING.md` stands    | Bitbucket settings                                                                            |
| 10  | How a release is made when Jenkins is down, and how a first stable `1.0.0` is requested (the tag has no parameters)   | Decision for the release leads and DevOps; marked "not yet defined" in `RELEASING.md`         |

## 6. Rehearsal plan, safest first

The rehearsal publishes to the CodeArtifact **test** repository only. release-it also pushes real commits and tags to `develop`, so rehearse in a **copy of the repository** (a Bitbucket fork or a throwaway repository) where `develop` holds the foundation and cutover changes. In the real repository, package tags pushed by a rehearsal would break the next real version. _Proposal; DevOps and the user decide._ If a variant of Job 2 is used on the real repository, release-it can be told another branch with `--git.requireBranch=<name>`, with the commit and push steps disabled.

| #   | Step                                                                                                   | Pass criterion                                                                                       |
| --- | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| 1   | Job 1 on a test PR                                                                                     | Green, each step reported; a failing lint or test turns it red                                       |
| 2   | Print `JENKINS_URL`, `node -v`, `pnpm -v` in a test build                                              | The variable exists; Node 26.13.1; pnpm 12.18.0                                                      |
| 3   | Fetch a CodeArtifact token and run `npm view @pxglobal/boreal-react` against the test repository      | The scope resolves to CodeArtifact; with a valid token the answer is "not found" (nothing published yet), not an auth or connection error |
| 4   | Tag filter: push a matching tag, a malformed `release*` tag, and an `@pxglobal/*` tag                  | Only the matching tag starts the job; the malformed one notifies; the package tag starts nothing     |
| 5   | Release job on the copy, with a releasable `feat(web-components)` commit (the first release must include one) | Guards pass; packages publish in order; one `chore(release)` commit and one tag per package; the job does not re-trigger |
| 6   | `npm view @pxglobal/boreal-react@<version> dependencies` against CodeArtifact                          | `@pxglobal/boreal-web-components` at an exact version, not `workspace:*`                              |
| 7   | Read the job log for the preflight and the CEM check                                                   | No `npm whoami` or `npm access` call; the CEM report prints or says it was skipped, and never fails the release |
| 8   | Merge a commit to `develop` while the job runs (on the copy)                                           | The guard in step 3 stops the run before any publish, or the alert fires                              |
| 9   | Install the README steps on a machine with access: `.npmrc` scope line, login, `npm install @pxglobal/boreal-react` | The packages resolve from CodeArtifact                                                               |
| 10  | Try the "Published without a tag" recovery from `RELEASING.md` on the copy                             | The commit and tag appear on `develop` without a second publish; update the document with what worked |

Record every result in `ai-work/plans/EOA-18870-jenkins-develop-release-pipeline.md` (T19), and the answers to section 5 in the decisions table (T1).

## 7. After the rehearsal

1. T18: repeat the dry-run matrix on the merged `develop` (nothing to release as it stands; a `feat(web-components)` releases web-components and both wrappers; a React-only `fix` releases React alone).
2. T20: freeze merges, merge `release/current` into `develop` one last time, merge the cutover PR, set the Bitbucket development branch and branch permissions, enable "Minimum successful builds", retarget open PRs and tell the team.
3. First real release, then T11, T12 and T21.
