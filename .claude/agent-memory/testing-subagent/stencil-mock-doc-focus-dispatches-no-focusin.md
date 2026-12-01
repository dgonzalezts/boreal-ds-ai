---
name: stencil-mock-doc-focus-dispatches-no-focusin
description: mock-doc's native element.focus() dispatches only a bubbling `focus`, never `focusin`; a focusin-bound handler (onFocusin) can only be driven by dispatching FocusEvent('focusin') directly
metadata:
  type: reference
---

`HTMLElement.focus()` in Stencil's mock-doc fires `focus` (bubbling, see [[stencil-focus-assertions-activeelement-mock-doc]]) and no `focusin`. The picker spec's `trackFocus` replaces `focus` with a recorder that dispatches nothing at all. So a handler bound with `onFocusin` (bds-emoji-picker `handleGridFocusIn`) is only reachable with `target.dispatchEvent(new FocusEvent('focusin', { bubbles: true }))`.

**How to apply:** to simulate a real click/focus on a cell, call `button.focus()` (so `document.activeElement`-based grid navigation resolves the position) and then dispatch the `focusin` yourself. Without the `.focus()` call, arrow-key navigation from that cell resolves no position and silently does nothing.
