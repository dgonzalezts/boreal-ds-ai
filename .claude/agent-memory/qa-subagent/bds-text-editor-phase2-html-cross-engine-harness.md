---
name: bds-text-editor-phase2-html-cross-engine-harness
description: Harness traps found running the bds-text-editor html-format QA in Chromium, Firefox and WebKit (per-case contexts, commit navigation for pending chunks, Firefox paste, purify chunk name, Insert field label, emoji limit fixture)
metadata:
  type: project
---

Traps from the EOA-22749 phase 2 run (2026-12-17). Each one produced a false FAIL or a false PASS first.

- **One browser context per case.** `ctx.route()` handlers stay on a shared context. A leaked abort broke every later case (lazy chunks failed to import). Create `browser.newContext()` per case and close it after.
- **Pending-chunk states need `waitUntil: 'commit'`.** `goto(..., {waitUntil: 'load'})` waits for a held dynamic chunk, so sampling after it reads the post-load state. Firefox and WebKit looked "editable while pending" for this reason; Chromium did not.
- **The html format's sanitizer is `purify.es-*.js`.** Holding `sanitizerFactory-*.js` breaks the whole `bds-text-editor.entry.js` (the entry imports it), which is not the html-only failure.
- **Firefox ignores `clipboardData` in `new ClipboardEvent('paste', {clipboardData})`** (reads null, so the paste does nothing). Use `navigator.clipboard.write([new ClipboardItem({...})])` and a real `ControlOrMeta+v`. This works in Firefox with no permission grant. Chromium and WebKit take the synthetic event.
- **Colour popovers take focus on open.** Focus lands on the hue/hex INPUT inside `:popover-open`, so a check on "focus moved in" must scope to `:popover-open`, not the first `[popover]` in the editor (the text and background popovers are both in the DOM).
- **Fields trigger label is "Insert field"** in the default toolbar (`aria-label^="Insert field"`), not "Fields".
- **Emoji limit fixture:** `#t31-limit` holds 8 of 10 characters. Type 2 more before asserting "at the limit".
- **Emoji `aria-disabled` is on the inner `button`**; the `bds-button` host carries `aria-expanded` and `aria-haspopup`. Check `button.getAttribute('aria-disabled')`.
- **Chip sizes:** `getComputedStyle().height` is `auto` for inline chips; use `getBoundingClientRect().height`.
- **`page.emulateMedia({forcedColors})`** works in all three engines. The colour bar is the `::after` of `.bds-text-editor__colour--textcolor`.
- **Failed dynamic import is cached per page** (see [[dynamic-import-failure-retained-by-browser]]): an in-page retry cannot recover after an aborted chunk. Verify recovery with a reload.
- **Typing over select-all in an all-bold html document** replaces the bold with plain text in all three engines (FM-TE-73 behaviour, not a harness fault).

**Why:** each of these cost a re-run; the Firefox paste and the leaked-route case were the most expensive.
**How to apply:** start any cross-engine QA run from a per-case context, and check these before logging a FAIL on paste, pending state, popover focus or emoji limit.

Related: [[bds-text-editor-playwright-driving]], [[bds-text-editor-value-menu-qa-harness-notes]].
