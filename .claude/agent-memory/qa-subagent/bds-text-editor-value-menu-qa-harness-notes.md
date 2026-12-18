---
name: bds-text-editor-value-menu-qa-harness-notes
description: Harness pitfalls when QA-driving bds-text-editor Font/Size/Format value menus with playwright-cli (off-screen list items, async trigger update, WebKit click-then-Tab into own toolbar)
metadata:
  type: project
---

Driving the value menus (Font, Size, Format) of `bds-text-editor` through `playwright-cli` produced three false results during T11/T33 QA (2026-12-16). Check these before reporting a bug.

- **Off-screen list items.** The value menu list scrolls inside its popover (about 250px tall). Computing an item's centre with `getBoundingClientRect()` and clicking it when the item is below the visible list (for example 22px in the Size list, y=651 at a 720px viewport) hits whatever is underneath. The menu closes, the editor selection collapses, and a different value (14px) gets picked. Call `item.scrollIntoView({block:'center'})` first, then re-measure, then click. Only then judge whether a value applies.
- **Trigger text is async.** Reading `aria-label` or the trigger text in the same tick as `addRange()` gives the previous state. Wait about 400ms before reading. A 300ms wait was enough in Chromium and WebKit, but 0ms was not.
- **WebKit Tab after a mouse click into the editor.** The click sets the sequential focus start point to the `bds-text-editor` host (`tabIndex={-1}`), so Tab enters that editor's own toolbar (Format on #t9-1, Bold on #t11-1) instead of the next control. Chromium moves to the next control. #t9-1 (default toolbar) shows the same WebKit behaviour, so it is not specific to the wrapping work. macOS WebKit with full keyboard access off also skips buttons (see [[webkit-focus-visible-priming-and-tab-order]]), so Tab results in WebKit are weaker evidence than keyboard arrows.
- **Scripted width changes.** `el.style.width` changes give the same layout as the Resize buttons (verified at 900/640/448/300/160 in Chromium and WebKit). A 2px sweep with 90ms waits locates the break points, and a 1px sweep confirms them.

**Why:** these look like app bugs (wrong value applied, selection lost, Tab order wrong) and cost a full re-run each time.
**How to apply:** when a menu pick "does nothing" or a Tab sequence looks wrong, first confirm the item is inside the visible list and the selection is still present, then re-read after 400ms. Cross-check the same step on a default-toolbar editor before logging it.

Related: [[qa-subagent-synthetic-click-vs-real-click]], [[playwright-cli-expression-wrapper-and-pick-false-alarms]].
