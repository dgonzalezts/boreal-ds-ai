---
name: pr-target-branch-is-develop
description: "PRs target develop (DevOps decision 2026-11-25), not release/current; CONTRIBUTING.md and origin/HEAD still say otherwise. Check the Bitbucket push message and merge-tree against origin/develop."
---

# Pull requests target `develop`

**Decision:** DevOps, 2026-11-25 (recorded in `ai-work/plans/EOA-18870-jenkins-develop-release-pipeline.md`). `develop` is `release/current` plus later commits, so PRs target `develop`.

**Stale references:** `CONTRIBUTING.md` still names `release/current`. `origin/HEAD` is `main`. Do not use either as the PR target.

**Checks before opening a PR:**

- The Bitbucket push message should say "pull request ... => develop".
- Run `git merge-tree --write-tree --name-only origin/develop HEAD` to check for conflicts.

Related: `git-rebase-onto-after-squash-merged-base-pr.md`.
