---
name: bds-text-editor-wrapper-qa-harness-notes
description: How to run bds-text-editor QA through the packed React and Vue wrappers (scratch harness outside the repo, sanitizer route by content marker, popover label and link quirks, pack teardown leftovers)
metadata:
  type: project
---

Learned on EOA-22749 phase 2 T22 part 2 (2026-12-17). Driving the packed wrappers, not the workspace build.

- **Harness outside the repo.** A scratch Vite app (`index.html`, one `main.tsx`/`App.vue`) that reads `location.hash` to pick a scenario and exposes `window.__h = { patch, get, log, clearLog }`. Same `patch` API for React and Vue lets one case file run both wrappers. Link `node_modules` to the testapp's `node_modules`, which the pack pipeline populated with the packed tarball. Vite's `fs.allow` must include the repo path.
- **Sanitizer chunk name differs by build.** The html sanitizer is pre-bundled as `.vite-*/deps/p-<hash>.js`, not `purify.es-*.js`, so a `/purify/` route never matches. Route every `/deps/(p-|bds-|@pxglobal)` `.js`, read the body, and act only when it contains `DOMPurify`. Abort it for the failure case; hold it for the pending case.
- **Colour trigger labels carry the current value.** `Text color: #e74c3c` and `Background color: #f1c40f` appear when the selection has a colour. Select triggers with `button[aria-label^="Text color"]`. A `Color #3498db` swatch also exists in the hidden text popover, so scope swatch clicks to `[popover]:popover-open`.
- **Link popover.** It has one "Link URL" text field and an Insert button that starts disabled. Insert writes the URL as text with no href, and the raw web component does the same. Not a wrapper defect. Check the expected behaviour before logging it.
- **Insert field stays enabled in the sanitizer-failed state.** Other toolbar buttons are disabled. The menu opens and a pick leaves `value` unchanged. Needs a scenario with `fields` set; the default toolbar has no Insert field button.
- **Mark tooltip after Escape.** Check `:popover-open` or a visible box. `[role=tooltip]` counts include hidden nodes and read the same before and after.
- **Pack teardown leftovers.** SIGINT to `bin/publish.js` restored the Vue manifests but left `examples/react-testapp/package.json` and `packages/boreal-react/package.json` rewritten to `file:*.tgz`. The testapp `vite` children also survived. Check `git status` after stopping, restore the two manifests with `git checkout --` if still dirty, and kill the `vite` PIDs by verified PID.
- **Consumer type check.** Compile with `skipLibCheck: true` for the wrapper surface. With `false`, the packed WC `.d.ts` fails on the `@/components/forms/common` alias (see `.agents/memory/stencil-published-dts-unresolved-names-and-alias-reexports.md`). `BdsColorFormat` needs `hsva` in TS, and `hsva` takes `{ h, s, v, alpha }`.

**Why:** each of these cost a false FAIL or a false PASS in the run. **How to apply:** before a wrapper run, check the chunk and scenario assumptions above, then confirm `git status` shows only the user's own changes after teardown.

Related: [[bds-text-editor-phase2-html-cross-engine-harness]], [[template-element-content-empty-in-react-vue]], [[dev-pack-teardown-needs-bin-kill-sigint]].
