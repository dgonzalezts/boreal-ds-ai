# Align the build configuration with the browser support policy

**Ticket:** TBD (not created in Jira)
**Origin:** EOA-18870, task T13e
**Type:** technical debt
**When:** before 1.0, or when the first real consumer appears

## Context

The published policy is "the last 2 versions of Chrome, Edge, Firefox and Safari" (`welcome.mdx`, `bds-grid`). The build configuration does not reflect it, and nothing enforces it.

- The components need recent browser features: form-associated custom elements (`attachInternals`), the Popover API, `:has()` and `inert`.
- Stencil still emits a legacy ES5 build (`buildEs5: 'prod'`) for browsers that cannot run the library. It affects the `dist` output only, not the React and Vue wrappers.
- There is no `browserslist` field, compatibility lint rule or browser test matrix.
- Wrapper QA runs in Chromium only.

Findings date from 2026-11-25. Check them again before starting.

## Files

- `packages/boreal-web-components/stencil.config.ts` (`buildEs5`)
- `packages/boreal-web-components/tsconfig.json` (`target`, `lib`)
- `packages/boreal-web-components/package.json` (`browserslist`)

## Acceptance criteria

- Decide, and apply or reject with a reason: dropping `buildEs5`, raising `target` and `lib`, adding `browserslist`, adding a compatibility lint rule, adding a browser test matrix.
- Any change that consumers can notice, such as removing the legacy bundle, appears in the changelog. Below 1.0 it is a minor bump.
- Wrapper QA has run once on WebKit and Firefox.
