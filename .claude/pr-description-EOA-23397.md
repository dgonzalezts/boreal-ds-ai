# PR Title

fix(web-components): EOA-23397 refactor unit tests and log the bds-button info in dev builds only

---

# PR Body

## Description of the Bug

The unit test suite printed a large amount of console output, hid real fixture mistakes behind blanket suppression, and had 14 TypeScript errors in spec files. Three of the issues behind this are visible to library consumers:

- `bds-button` logged a `console.info` for every icon-only button that has a `label`, which is the usage the docs recommend. A single text editor toolbar prints about 15 of them.
- The `bds-tag-field` host `focus` handler called `focus()` on the inner input without checking where the event came from.
- `bds-button`, `bds-tag` and `bds-avatar` wrote diagnostics straight to `console`, while the other components go through the shared `Logger`.

## Steps to Reproduce

1. Run `pnpm test` in `packages/boreal-web-components` on `develop` and read the console output, then run `npx tsc --noEmit`.
2. In a page, render a `bds-button` with a `label`, an `icon` slot and no default text, and open the browser console.

## Root Cause

- **Console output:** many spec fixtures were invalid for the component under test (a `bds-tab` without `name`, a multiselect `bds-tag` outside a group, a `bds-button` without an accessible name, a toast container that was never registered). Specs hid the warnings with `suppressConsole*()` instead of fixing the fixture.
- **Immutable props:** specs wrote readonly props on `rootInstance`, or called `new Component()`, which Stencil reports as "modified from within the component".
- **Type errors:** specs cast partial event objects, and passed arrow data without the now-required `centerOffset`.
- **`bds-button` info:** it was logged unconditionally, although `bds-button.mdx` says diagnostics happen "in development".
- **`bds-tag-field`:** in mock-doc, `focus` events bubble, so the host handler called itself until the stack overflowed (4 `RangeError` entries in two specs). I have not checked a real browser, where `focus` does not bubble.

## Description of the Fix

**Component changes (4 files, plus `Logger`):**

- `bds-button`: the icon-only info is logged only when `Build.isDev` is true. The no-accessible-name warning is unchanged and still ships.
- `bds-tag-field`: the host handler ignores events whose target is not the host and does nothing when disabled.
- `Logger`: new `info(component, message)` method on `Logger` and `ILogger`.
- `bds-button`, `bds-tag` and `bds-avatar` now log through `Logger`. Messages change from `[BorealDS Button] …` to `[bds-button]: …`. Levels and conditions are unchanged.

**Spec changes (42 files):**

- Invalid fixtures corrected: `name` on tabs, `tab` on tab content, `label` on buttons, `role="group"` around multiselect tags, registered toast components.
- Specs that test invalid input on purpose now spy on `console.warn` and assert the message, in `bds-tab`, `bds-tab-content`, `bds-tag` and `bds-radio-group`.
- Writes to readonly props go through the host element. Specs that built components with `new X()` take the instance from a spec page.
- `createDragEvent` in `utils/testing/mocks/dragDrop.ts` accepts extra properties, and the tab specs use it instead of casting.
- The 14 type errors are fixed.
- `suppressConsoleWarn()` was removed from 24 specs where the fixture is now valid, and 1 `suppressConsoleError()` was removed. 3 `suppressConsoleError()` calls were added to specs that hit Stencil mock-doc limits (`ElementInternals`).
- The `suppressConsoleWarn` JSDoc now states that the helper installs a mock that specs may assert on.
- One collapse test created its spy after rendering, so it only passed because the helper had already recorded the warnings. The spy is now created first.

## Impact of the Fix

- **Consumers:** the icon-only info disappears from production builds. The `Logger` change alters the text prefix of 5 messages, so anything filtering the console on the old prefix needs updating.
- **No API changes:** no props, events, slots or styles change.
- **Release:** two commits are `fix`, so squash-merging this PR releases the package.
- **Dev tooling:** `pnpm dev:components` builds with `--dev`, so the info still appears there. Storybook builds the components in production mode, so it no longer shows the info. The warning still shows.

## Testing Conducted

**Automated:**

- [x] Full suite on this branch: 441 suites, 9,109 tests pass.
- [x] `tsc --noEmit`: 0 errors, down from 14.
- [x] `eslint` and `prettier` clean on the changed files.
- [x] `stencil build` succeeds, and the info message is absent from the `esm`, `cjs` and `www` outputs.
- [x] New tests: 2 for `bds-tag` (missing-parent warning), 3 for `bds-tag-field` (host focus), 1 for `bds-button` (no info outside a dev build) and 4 for `Logger`. The two `bds-tag-field` tests that cover the recursion fail on the old code.
- [x] Trial merge of this branch into the text editor phase 2 branch: 479 suites and 11,375 tests pass, with 0 console entries. The build and `tsc` are clean after regenerating types.

**Manual:**

- [ ] The `bds-tag-field` host focus change in a real browser: not checked.
- [ ] Storybook build with the edited `bds-button.mdx`: not run.

## Additional Remarks

- The full suite on this branch alone prints 110 console entries. All are the `bds-button` info from `bds-text-editor.marks.spec.ts`. That file's suppression lives in the text editor phase 2 branch (EOA-22749), so the output disappears once both branches are merged.
- This branch and the phase 2 branch change no common files, and a trial merge had no conflicts. Merge this PR to `develop` first, then merge `develop` into phase 2.
- `src/components.d.ts` is generated and git-ignored. After switching between branches, run `stencil build` before `tsc`, or you will see type errors that are not real.
- Specs that test invalid input on purpose still use `suppressConsoleWarn()`, for example `bds-pagination.behavior`, `bds-grid-item.validation` and `bds-select.basics`. Ten suites assert on `console.warn` through the helper's mock. The helper's doc now says so. Giving them explicit spies is a possible follow-up.
- `ElementInternals` errors in the `bds-select` specs come from Stencil's mock-doc, which does not implement `setValidity` and `setFormValue`. Those specs keep `suppressConsoleError()`.

## References

Closes EOA-23397

## Checklist

### General

- [x] Follows conventional commit format: `fix(scope): TICKET-ID description`
- [x] Ticket reference included (`Closes EOA-23397`)
- [x] Code adheres to TypeScript strict mode — no new `any`
- [x] Self-reviewed code for quality and correctness
- [x] All tests pass locally

### Bug Fix Verification

- [x] Root cause identified and documented
- [x] Fix addresses the root cause, not just symptoms
- [x] No new bugs introduced by the fix, as far as the suite and the trial merge show

### Testing

- [x] Regression tests added where behavior changed
- [x] Existing unit tests updated where messages changed
- [ ] Tested across supported browsers
- [ ] Accessibility verified (keyboard, screen readers)

### Boreal DS Standards

- [x] Design tokens preserved — no style changes
- [x] Component API unchanged
- [x] No console warnings or errors introduced

### Documentation

- [x] `bds-button.mdx` updated
- [x] `suppressConsoleWarn` JSDoc updated
- [ ] Storybook story updated: not needed

### Impact Assessment

- [x] No breaking changes introduced, apart from the text prefix of 5 log messages
- [x] Bundle size unchanged or smaller (the info message is removed from production bundles)
