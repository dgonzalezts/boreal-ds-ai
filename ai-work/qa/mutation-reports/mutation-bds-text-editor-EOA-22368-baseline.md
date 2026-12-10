# Mutation baseline: bds-text-editor (EOA-22368 T1)

Taken on 2026-12-07 from `develop` at `1b88ed36`, before any phase 1 refactor. T7 re-runs the same configs and compares; T21 closes the survivors.

Setup: local-only branch `local/mutation-testing-EOA-22368`, Stryker 10.1.1 with the Jest runner, `concurrency: 2`, `coverageAnalysis: 'perTest'`, `enableFindRelatedTests: true`, tests from the whole `forms/bds-text-editor/**/__test__` folder. Configs and raw reports are in `packages/boreal-web-components/` (`stryker.<unit>.config.mjs`, `reports/mutation-<unit>.json|html`) on that branch only.

## Progress

| Unit | Mutants | Killed | Timeout | Survived | No cov | Score | Duration | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `helpers/counter.ts` | 69 | 58 | 2 | 8 | 1 | 86.96% | 9 min 22 s | done |
| `helpers/plugins/limit.ts` | 30 | 30 | 0 | 0 | 0 | 100% | 3 min 4 s | done |
| `helpers/plugins/plain-paste.ts` | 114 | 104 | 0 | 9 | 1 | 91.23% | 4 min 4 s | done |
| `helpers/serializer.ts` | 77 | 67 | 7 | 2 | 1 | 96.1% | 11 min 14 s | done |
| `bds-text-editor.tsx` | 1,149 | not finished | | | | | | dropped 2026-12-09 (paused at 29 of 1,149 tested: 11 survived, 4 timed out); see How to resume |

Score is (killed + timeout) / total, as Stryker reports it. Survivors are not fixed in T1.

## Survivors to close in T21

- `counter.ts`: lines 23, 27, 29, 35 (boundary and guard conditions, `max >= 0`, `text.length < limit`) and line 46 (no coverage). Details in `reports/mutation-counter.json` on the local branch.
- Other units: read from their JSON reports when T21 starts.

## Notes

- This run used a branch rather than the skill's throwaway worktree, and its Jest config does not set `maxWorkers: 1`; only the Stryker `concurrency: 2` cap is in place. Memory has been fine so far.

## How to resume the editor baseline

State on 2026-12-07 at 19:58: four units done, the editor unit paused. The editor run was tracked as T1b, then dropped on 2026-12-09 with the refactor; the steps below stay in case the component is mutation-tested later. It can run in a throwaway worktree at `1b88ed36` instead of on the local branch; copy the stash's files and `reports/stryker-incremental.editor.json` into it.

Where things are:
- Stryker files are in `stash@{0}` ("stryker baseline EOA-22368: configs, reports, deps"): `jest.stryker.config.cjs`, `stryker.<unit>.config.mjs` (counter, limit, paste, serializer, editor), and the `package.json` and `pnpm-lock.yaml` changes that add Stryker 10.1.1 (`core` and `jest-runner`).
- The local-only branch `local/mutation-testing-EOA-22368` (from `develop` at `1b88ed36`) is where they run. Never commit them to the feature branch.
- Reports are in `packages/boreal-web-components/reports/` (gitignored, so they stay on disk across branches): `mutation-<unit>.json|html` for the four finished units, and `stryker-incremental.editor.json` with the 29 editor results saved by the interrupt.

To resume:
1. `git checkout local/mutation-testing-EOA-22368 && git stash pop` (the stash restores the configs and dependency changes). Run `pnpm install` from the root.
2. Quit VS Code and other large apps first. The machine has 18 GB and swapped about 2.8 GB with VS Code open.
3. From `packages/boreal-web-components`: `pnpm exec stryker run stryker.editor.config.mjs > /private/tmp/<name>.log 2>&1`. The config already has `incremental: true` and `incrementalFile: 'reports/stryker-incremental.editor.json'`, so the 29 saved results are reused, and `maxTestRunnerReuse: 40`.
4. Stop it only with `/bin/kill -INT <pid of the "stryker" process>` (find it with `pgrep -x stryker`). A graceful interrupt writes a partial incremental report, so the next run continues from there. The shell's builtin `kill -INT` failed once with "illegal pid", so use `/bin/kill`.
5. When it finishes, fill in the editor row above, copy the survivors into the section above, update plan T1, then `git stash` the Stryker files again (or `git stash push -u`) and return to `feat/EOA-22368-bds-text-editor-v3-phase-1`.

What we learned about the editor run:
- Do not rely on the first full-run estimate. Stryker said about 2h 30m to 2h 45m; the first run slowed from about 10 mutants a minute to under 2, with timeouts rising, around the 40% mark.
- Worker processes reached 7–13% of memory each (about 1.3–2.3 GB of 18 GB) within minutes of starting, so memory use is large from the start, not only a slow leak. `maxTestRunnerReuse` may not be enough on its own.
- If memory is still tight after step 2, set `concurrency: 1` in `stryker.editor.config.mjs`. That should roughly halve memory use and about double the run time (4 to 5 hours).
- The first full run (690 of 1,149 mutants) ended unexpectedly at about 19:50 with no report written and no incremental file configured, so those results were lost. The cause is unknown.
- Jest's `workerIdleMemoryLimit` does not apply here: Stryker's Jest runner runs tests inside its own worker process, not in Jest's worker pool.
- `pnpm add` with pnpm 12.18 rewrote about 15,000 lines of `pnpm-lock.yaml`. This only matters if the Stryker dependency changes are ever committed, which they must not be.
