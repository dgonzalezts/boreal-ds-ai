# PR Title

build(workspace): EOA-18870 prepare the repository for the Jenkins release pipeline

---

# PR Body

## Description

First of two PRs that make the repository ready for the Jenkins and CodeArtifact release pipeline. This one is the **foundation**: changes that are safe to merge on their own and that the pipeline depends on. The **cutover** PR (branch rule, release commit marker, `RELEASING.md`, README and CONTRIBUTING, Storybook deployment) follows after the Jenkins rehearsal.

Nothing in this PR changes a published API, and no consumer-visible output changes (see Impact).

## What changes, by area

**Node 26 and typings (every developer feels these)**

- `.node-version`, `.nvmrc` and the README move to Node 26.13.1. `engines.node` keeps its range (`^22.22.2 || ^24.15.0 || >=26.0.0`).
- `@types/node` moves to `^26` in every workspace, with the lockfile updated.
- Three small source edits in web-components make the code type-check against the Node 26 typings: `grid-navigation.ts`, `bds-radio-group.tsx` and `bds-date-picker.tsx` read array elements by index instead of `.at()`. A new spec (14 tests) pins the radio group's initial checked value before and after the change.

**Build**

- `packages/boreal-web-components/turbo.json` declares the generated React and Vue sources as build outputs, so a turbo cache hit no longer leaves the wrappers without their generated files.

**Release tooling**

- `check-cem-changes.ts` reads the previously published custom-elements manifest from the configured registry (`npm pack` plus `tar`) instead of fetching it from unpkg, so the comparison works against CodeArtifact. Registry and not-yet-published cases skip the comparison with a message and exit 0. The spec is rewritten (69 tests).
- The `release` script of the four packages now goes through `scripts-boreal/bin/release.js`, which refuses to run unless `JENKINS_URL` is set. `--dry-run` still works without it.
- `pnpm release:tag` creates and pushes the release tag (`release-YYYY-MM-DD`, then `-2`, `-3`) from `develop`, after checking the branch, a clean tree, `HEAD` equal to `origin/develop`, and that `HEAD` is not already tagged.
- `pnpm verify` runs the validation steps in order (build, lint, format check, coverage run, other workspaces' tests, peers check, wrapper pack validation) and stops at the first failure. Jenkins calls it after `pnpm ci`.

**Documentation**

- The Welcome page now states one browser support policy: the last 2 versions of Chrome, Edge, Firefox and Safari. It replaces two conflicting statements.

## Impact

- **Every developer:** run `fnm use` (Node 26.13.1), then `pnpm install`. The pre-push hook now first checks any pushed `release*` tag against the release tag format, then runs the unit suite as before.
- **Output:** compared with the previous build, `dist/collection` differs in exactly the 3 files edited above; `dist/types`, the loader, `custom-elements.json`, `components.d.ts` and both wrappers' generated files are identical.
- **Releases:** no package is released by this PR (see the merge note below). Until the cutover PR, `requireBranch` still names `release/current`.
- **Manual releases:** on any branch carrying this PR, `release*` scripts refuse to run outside Jenkins. Dry runs are unaffected.

## Testing

Automated:

- [x] `pnpm verify` exits 0 on Node 26.13.1 at the final head `8befbf4e`: 396 suites and 5,881 tests, lint with 0 errors, format check, peers check, `scripts-boreal` tests and `validate:all`.
- [x] `pnpm --filter scripts-boreal test:coverage`: 179 tests pass, 99.09% statements and 100% branches (release tag helper and `Cmd.output` covered).
- [x] Fail-fast: with a deliberate build error, `pnpm verify` exits 1 and runs nothing after it.

Manual (against a temporary bare repository, never the real remote):

- [x] `pnpm release:tag --dry-run` creates nothing; `--yes` creates an annotated `release-YYYY-MM-DD`, then `-2` on a new commit.
- [x] The helper refuses a dirty tree, another branch, a clone behind `origin/develop`, and a `HEAD` that already has a release tag.
- [x] The tag check exits 1 for `release-2026-1-5`, `release-2026-13-45` and `release-2026-11-25-1`, and 0 for valid tags, package tags, deletions and branch pushes.
- [x] `pnpm release:all` without `JENKINS_URL` stops in about 2 s with exit 1; dry runs pass with and without it.
- [x] The registry-based manifest comparison skips with exit 0 when the registry is unreachable, and prints the report against the public registry.

Not covered here: publishing to CodeArtifact. That is rehearsed with DevOps before the cutover.

## Additional remarks

- **Merge message:** the squash title decides the version. Keep this title (`build`, so nothing is released) and do not add a `BREAKING CHANGE:` footer.
- Three web-components source files are edited, and the title type is `build` because the output is behavior-neutral (characterization test plus the output comparison above).
- The pre-push hook still runs the full unit suite with no worker limit. That is unchanged here.
- Deferred: aligning the code's real browser floor (form-associated custom elements, Popover API, `:has()`, `inert`) with the TypeScript `lib` and build targets is tracked separately.

## References

Refs EOA-18870

## Checklist

- [x] Follows conventional commit format with a scope from the commitlint list
- [x] Ticket reference included
- [x] No `any`, no inline comments, no ticket IDs in test names
- [x] No breaking change and no change to the public API
- [x] Output compared with the previous build
- [x] `pnpm verify` green on the final head

🤖 Generated with [Claude Code](https://claude.com/claude-code)
