---
name: stencil-jest-mock-not-hoisted
description: In Stencil spec files jest.mock is not hoisted above imports and spec files under a types/ folder are never collected; how to mock forceUpdate and run a scoped spec
metadata:
  type: project
---

Stencil's jest transpile does not hoist `jest.mock(...)` above the compiled `require` calls, and `import { x } from '@stencil/core'` used as a bare value in a spec (not a call) can compile to an undefined `core_1`. `jest.spyOn` on `@stencil/core` exports fails with "Cannot redefine property" (getter exports).

**Why:** found while mocking `forceUpdate` for `helpers/popover-tool.ts`.

**How to apply:** declare `jest.mock('@stencil/core', () => ({ ...jest.requireActual('@stencil/core'), forceUpdate: jest.fn() }))`, import the module under test with `await import('../module')` inside `beforeAll` (type-only static import for the types), and read the mock with `jest.requireMock<{ forceUpdate: jest.Mock }>('@stencil/core')`.

Also: `testPathIgnorePatterns` contains `src/.*/types/.*`, so a spec placed in any `types/__test__/` folder is silently skipped; put it in the component's `__test__/` instead.

Scoped run from the repo root: `.agents/scripts/with-node.sh pnpm --filter boreal-web-components exec stencil test --spec --max-workers=2 -- <path>` (`with-node.sh` resets cwd to the repo root, so `npx stencil` from the package fails). The same `pnpm --filter ... exec prettier|eslint` form works for formatting and linting.

Injecting a custom add-on tool into `bds-text-editor` component specs: `ADD_ON_TOOLS` in `tools/registry.ts` is a plain array at runtime, so push the fake add-on in `beforeEach` and splice it out in `afterEach`; unregistered ids such as `source` and `textcolor` are safe to borrow.
