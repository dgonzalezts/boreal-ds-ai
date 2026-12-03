---
name: worktree-node-modules-symlink-dangling-after-removal
description: "Removing a throwaway worktree whose node_modules symlinks to the main repo's leaves dangling links in node_modules/.pnpm/node_modules; stencil test then fails with Cannot find module. Repair with rm -rf node_modules/.pnpm/node_modules and pnpm install --force."
---

# Removing a symlinked worktree leaves dangling links in `.pnpm/node_modules`

**Setup that caused it.** A throwaway QA worktree had `node_modules` symlinked to the main repo's. It was built, then removed.

**Symptoms (EOA-21589):**

- 1,140 dangling symlinks in `node_modules/.pnpm/node_modules` (pnpm's hoisted directory).
- `stencil test` fails with `Cannot find module 'jest-environment-node'`.
- The pre-push hook fails.
- `pnpm install --frozen-lockfile` does nothing and prints "Lockfile is up to date".

**Repair:**

```sh
rm -rf node_modules/.pnpm/node_modules && pnpm install --frozen-lockfile --force
```

**Avoid:** do not symlink `node_modules` into a worktree you intend to delete. Use a fresh `pnpm install` in the worktree. See also `stencil-worktree-missing-style-guidelines-dist.md`.
