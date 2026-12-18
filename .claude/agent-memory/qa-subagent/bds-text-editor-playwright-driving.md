---
name: bds-text-editor-playwright-driving
description: How to drive bds-text-editor (light DOM, ProseMirror, popovers always in DOM) in playwright-cli; selection and popover-scoping recipes; WebKit Tab skipping is the Safari Tab-highlight setting (no tabindex), not a panel defect
metadata:
  type: reference
---

`bds-text-editor` is light DOM (no shadowRoot). Target the body with `#id .ProseMirror`, not `#id p`: the first `p` in the editor is the label's typography element.

Popovers (colour, emoji, link) are always rendered in the DOM, and both colour tools hold their own copy of the swatches and "Remove color". Scope every swatch or Remove locator with `:popover-open`, e.g. `#id :popover-open button[aria-label="Color #2980b9"]`, or Playwright reports a strict-mode violation. Check open state with `popover.matches(':popover-open')`.

Selecting a word: `page.mouse.dblclick` on a Range rect selected the whole paragraph or nothing. What works: `mouse.click` on the word to focus the editor, then `document.getSelection().setBaseAndExtent(textNode, start, textNode, end)`. ProseMirror syncs from the DOM selection. Scroll the editor into view first, because a 720px viewport puts rects below the fold.

Panel placement: the colour popover is `bottom-start` with no flip. In a 720px viewport the Remove button sits at y ~747 and is unclickable by mouse. Enlarge the viewport (1000px) before clicking Remove.

Value shape: a pick over a span that already has a mark nests spans (`<span style="background-color:#f39c12"><span style="color:#2c3e50">`). The DOM inside ProseMirror serialises styles as `rgb(...)`, but `editor.value` is hex.

Legacy 3-digit colours in the source are not normalised on load (`editor.value` returns the raw string until the first edit). After one edit the whole value is six-digit.

WebKit Tab skipping is NOT a panel defect (verified 2026-12-16, T13 colour re-check). WebKit on the test Mac skips every natively focusable element that has no explicit `tabindex` attribute on Tab: a plain `<button>`, a `<a href>` and a checkbox were all skipped, while `<button tabindex="0">`, `<span tabindex="0">`, text inputs and roving-tabindex items were reached. This is the Safari "Press Tab to highlight each item" behaviour. Evidence: forcing `tabindex="0"` on Remove color makes Tab from swatch 1 land on it; `Alt+Tab` (Option+Tab) from swatch 1 reaches Remove color, then the playground's "Read only" button. Chromium and Firefox reach Remove color on plain Tab. Do not report Remove color as skipped in WebKit without running the Option+Tab control.

Playwright headless Firefox keeps `document.activeElement` on the last focusable element when Tab runs past the end of the document (no browser chrome to receive focus). Use an injected focusable element after the last editor before deciding that focus is trapped.

Colour button accessible names change with their value: `Text color: #1a2b3c`, `Text color: Mixed`, so exact-match `[aria-label="Text color"]` selectors break after the first pick. Use `[aria-label^="Text color"]`.

A toolbar state read right after `setBaseAndExtent` is one selection behind. Wait about 450 ms before reading `.bds-text-editor__colour--mixed` or the ::after bar.

**Why:** the T13 runs (2026-12-16) burned several rounds on each of these.
**How to apply:** reuse these selectors and selection recipes on any bds-text-editor QA task; before calling a WebKit Tab skip a defect, run the tabindex and Option+Tab controls above.
