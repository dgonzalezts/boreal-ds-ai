# EOA-18870 — jenkins-develop-release-pipeline

**Ticket:** EOA-18870 (umbrella plan: [`ai-work/plans/EOA-18870-ci-cd-pipeline-release-automation.md`](../plans/EOA-18870-ci-cd-pipeline-release-automation.md)). Meeting notes: [`ai-work/meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md`](../meetings/2026-11-25-devops-develop-branch-and-codeartifact-pipeline.md).

**Goal:** Make the repository ready for the Jenkins pipeline that DevOps is building: `develop` becomes the only integration branch, a tag pushed on `develop` triggers a release that runs `pnpm release:all` and publishes only to CodeArtifact, and the validation job (install, build, lint, format, tests) is green from day one.

## Scope

**In:**

- Branch change from `release/current` to `develop` in the four `.release-it.json` files, and in every document, diagram, agent file and script that names `release/current`.
- Release-it preflight settings that work against CodeArtifact (`npm.skipChecks`).
- A green validation baseline: the three `react-testapp` files that fail `format:check`, and the untracked-but-generated `.vite/` folder.
- The turbo cache gap that leaves the React and Vue wrappers without their generated sources after a cache hit on the web-components build.
- The custom-elements comparison script (`check-cem-changes.ts`) reading the published manifest from the registry the packages are released to, with its unit tests.
- `RELEASING.md` rewritten for the tag-triggered CodeArtifact flow, plus README, CONTRIBUTING and the `ai-docs` pages.
- The Node version pin decision (Jenkins image is Node 26, the pin is 22.23.3).
- First-release readiness verification on `develop`, the Jenkins handoff and acceptance with DevOps, and the cutover checklist (Bitbucket default branch, permissions, retargeting).

**Out:**

- Storybook deployment from Jenkins (`pnpm deploy:docs`). Tracked as a deferred task.
- Publishing to public npm. CodeArtifact is the only target. Earlier versions are not copied to CodeArtifact.
- Changing the versioning model (release-it with conventional commits stays; no prerelease scheme, no change to `preMajor`, `strictSemVer` or changelog rules).
- Building the Jenkins jobs themselves (owned by DevOps), the Confluence diagrams (umbrella P8), the dependency upgrades (EOA-20193, done).

## Acceptance Criteria

- [ ] `develop` is the default branch and the target of every new PR, and `release/current` is retired.
- [ ] Each `.release-it.json` requires `develop`, and a dry run from `develop` passes the branch check while a dry run from another branch fails it.
- [ ] `pnpm format:check`, `pnpm lint`, `pnpm build`, `pnpm peers check` and the unit tests are green on a clean checkout of `develop`.
- [ ] A turbo cache hit on the web-components build no longer breaks the React and Vue builds.
- [ ] The CEM comparison works against the release registry, and is skipped without failing the release when the registry has nothing to compare.
- [ ] A tag pushed on `develop` runs a release through Jenkins that publishes web-components, React and Vue to CodeArtifact in order, and commits and tags once per released package, without re-triggering itself.
- [ ] `RELEASING.md`, README, CONTRIBUTING and the `ai-docs` pages describe the new flow and no longer name `release/current`.

## Dependencies

- DevOps: the Jenkins validation job, the release job on a tag, the CodeArtifact repository (and a test repository), credentials, Node 26 image.
- Decisions listed in task T1 of the plan (tag pattern, exceptional releases such as 1.0.0, who may push release tags, service account rights on `develop`, how release commits skip builds, whether the PR title is validated).
- Bitbucket administration for the default branch, branch permissions and tag restrictions.

## Open Questions

- Tag pattern for the release trigger (proposal: `release-YYYY-MM-DD`, excluding `@pxglobal/*`).
- How an exceptional release (the first `1.0.0`, one package only) is requested when the trigger is a tag.
- Whether Bitbucket can restrict who creates release tags.
- Whether the Jenkins plugin exposes the PR title (`CHANGE_TITLE`) for a commitlint check.
- Resolved 2026-11-25: the Node pin moves to 26.13.1 and the wide `engines.node` range stays (plan tasks T13 and T13b).
- How a failed push after a successful publish alerts someone.
