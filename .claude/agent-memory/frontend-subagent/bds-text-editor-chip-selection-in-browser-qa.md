---
name: bds-text-editor-chip-selection-in-browser-qa
description: How to select only a field chip in a real browser for bds-text-editor QA (mouse click gives a caret, Shift+Arrow gives a TextSelection spanning the chip); style marks wrap the chip
metadata:
  type: reference
---

In headless Chromium a mouse click on a `.bds-text-editor__field` (force click, the inner label span intercepts pointer events) leaves a caret and no `.ProseMirror-selectednode`. Selecting only a chip works with the keyboard: put the caret just before it and press Shift+ArrowRight once, which yields a `TextSelection` spanning the chip (a `NodeSelection` only arises from commands such as the Fields menu). Count ArrowRight presses with a chip as one position, not its label length. A paragraph that starts with a chip needs a text character before it, or the first ArrowRight skips the chip without selecting it.

Style marks render as nested `<span style>` wrappers around the chip's own span, so `styleValueAt` finds them on the chip node; `readRendered` reads the paragraph element, never the chip (chip text is 0.857em with its own onyx colours), so an unmarked chip shows the block defaults.

**How to apply:** use this recipe for any chip-selection QA; unit-test the `NodeSelection` path separately in a spec.
