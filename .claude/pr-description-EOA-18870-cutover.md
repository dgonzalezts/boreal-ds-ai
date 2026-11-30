# PR Title

build(release): EOA-18870 switch the release flow to develop and CodeArtifact

---

# PR Body

## Description

Second of two PRs that make the repository ready for the Jenkins and CodeArtifact release pipeline. The first PR (foundation) added the tooling the pipeline calls. This one is the **cutover**: it switches the release flow itself to `develop`, a tag-triggered Jenkins job and CodeArtifact, and rewrites the documents that describe it.

No package output changes, and no published API changes (see Impact).

## Merge order and warning

- **Merge only after the foundation PR and after the rehearsal with DevOps.** The documents here describe `pnpm release:tag`, `pnpm verify` and the `JENKINS_URL` guard, which the foundation PR adds.
- **Merging this PR stops releases from `release/current`.** From then on `requireBranch` is `develop` in all four packages, so release-it refuses to run anywhere else. This is the point of the cutover; do not merge it while a release from `release/current` is planned.

## What changes

**Release configuration** (the four `packages/*/.release-it.json` files)

- `git.requireBranch` is `develop` instead of `release/current`.
- `npm.skipChecks` is `true`. CodeArtifact does not support the npm preflight commands (`npm ping`, `npm whoami`, `npm access`), and release-it tolerates only an `E400` or `E404` answer from them.
- `git.commitMessage` ends with ` [skip ci]`, so the release commit pushed back to `develop` does not start a validation build where the marker is recognized. Jenkins also skips it by author or by the `chore(release)` pattern. The tag annotation and the tag name are unchanged.

**Documentation**

- `RELEASING.md` is rewritten for the tag-triggered flow: how a release works, who releases, the checks before tagging, the dry run, `pnpm release:tag` and the tag format, package tags versus the release tag, recovery when something fails, and the Storybook deployment stage (pending with DevOps). The npm login, staged publishing, token and `0.0.0-stage` parts are removed.
- `CONTRIBUTING.md`: `develop` is the integration branch and pull requests target it. The Release & Versioning section and the release diagram describe the tag-triggered flow.
- `README.md`: the release workflow, the scripts table (a `pnpm release:tag` row) and the install section. The install section points the `@pxglobal` scope at CodeArtifact and tells consumers to log in first.

## Impact

- **Consumers:** none until the first CodeArtifact release. Versions published before the pipeline stay on public npm and are not copied to CodeArtifact, which starts with the first pipeline release.
- **Contributors:** open PRs need retargeting to `develop`, and local branches cut from `release/current` need rebasing. That happens in the cutover step with the team, not in this PR.
- **Releases:** local releases are refused (the guard from the foundation PR), and the release job is the only path.

## Testing

Run on the cutover branch, from `develop` at `1b7273af`:

- [x] The canonical dry run on a local branch named `develop` shows no branch error for the four packages: "No new version to release" for each, with the same current versions as before (web-components 0.17.0, React and Vue 0.18.0, style-guidelines 0.15.0).
- [x] On any other branch the same dry run stops with "Must be on branch develop" for all four.
- [x] A verbose dry run without `skipChecks` runs `npm ping`, `npm whoami` and `npm access list collaborators`; with the key none of them runs.
- [x] The four rendered release commit messages pass commitlint (64 to 77 characters). A forced-bump dry run prints the commit with the marker and the tag annotation without it.
- [x] A search for `release/current` finds no hits in `README.md`, `CONTRIBUTING.md` or `RELEASING.md`. The documented dry run, copied as written, works, and the documented tag regex accepts and rejects the sample tags correctly.
- [x] `dotenv --` passes `CHROMATIC_PROJECT_TOKEN` from the environment with no `.env` file, and the Storybook build exits 0 (`turbo run build --filter=@pxglobal/boreal-docs...`).

Not verified here. These need the rehearsal with DevOps against the CodeArtifact test repository:

- [ ] The publish to CodeArtifact works with the preflight checks skipped.
- [ ] Jenkins starts no validation build after release-it's commit.
- [ ] `JENKINS_URL` is present inside the build agents.
- [ ] The install steps in the README work on a machine with CodeArtifact access. The repository URL and the login command are placeholders until DevOps provides them.
- [ ] The recovery for "published without a tag" in `RELEASING.md`, which is marked as a proposal.

## Additional remarks

- **Merge message:** the squash title decides the version. Keep this title (`build`, so nothing is released) and do not add a `BREAKING CHANGE:` footer.
- `RELEASING.md` marks two procedures as not yet defined: forcing a version such as the first stable `1.0.0`, and a release while Jenkins is down. The release leads and DevOps define them.
- The first release to CodeArtifact must include a releasable web-components change, because CodeArtifact starts empty and a wrapper released alone would pin a version it does not have.

## References

Refs EOA-18870

## Checklist

- [x] Follows conventional commit format with a scope from the commitlint list
- [x] Ticket reference included
- [x] No breaking change and no change to package output or the public API
- [x] No mention of `release/current` is left in the three documents
- [ ] Foundation PR merged first
- [ ] Rehearsal with DevOps passed

🤖 Generated with [Claude Code](https://claude.com/claude-code)
