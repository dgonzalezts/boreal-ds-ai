---
name: turbo-dev-entrypoints-and-shared-watcher-hazards
description: "pnpm dev goes through Turbo, which rejects --port; run stencil directly. Two stencil --serve watchers or a QA run that deletes www/.stencil share output. pnpm exec runs at the repo root; use pnpm --filter. dev:pack:react fails at boreal-docs#build without Storybook deps."
---

# Local dev entrypoints and shared-watcher hazards (EOA-21589)

- **`--port` through Turbo.** `pnpm dev` goes through Turbo, which rejects `--port`. Use `pnpm --filter @pxglobal/boreal-web-components exec stencil build --dev --watch --serve --port <n>`.
- **One watcher per package.** Two `stencil --serve` watchers, or a QA run that deletes `www` and `.stencil`, share and rewrite the same output. Run one server at a time. For QA use non-watch builds and a static server.
- **Root cwd.** `.agents/scripts/with-node.sh` changes to the repo root, so `pnpm exec <bin>` runs there. Use `pnpm --filter <name> exec <bin>`. See `stencil-scoped-test-invocation.md`.
- **Pack chain.** `pnpm run dev:pack:react` fails in the Turbo chain at `boreal-docs#build` when Storybook dependencies are missing. Run `pnpm --filter scripts-boreal run dev:pack:react|vue` directly.
- **Tracked files.** `publish.js` touches tracked files. Restore them with `git checkout`.

Related: `turbo-persistent-interactive-pty-hang.md`, `turbo-cache-watcher-poisoned-dist.md`.
