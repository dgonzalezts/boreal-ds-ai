---
name: prosemirror-replaceselectionwith-inherits-marks
description: replaceSelectionWith(node) inherits the cursor's marks by default, so insertField leaked bold into a field chip once marks existed (EOA-22368 T12)
metadata:
  type: project
---

`tr.replaceSelectionWith(node)` has `inheritMarks = true` by default: the node takes `storedMarks` or the marks at the selection start. `replaceSelection(new Slice(...))` (used by `buildTextInsertion`) does not. So with marks in the schema `insertField` leaked bold (`*he{{1}}llo*`, `hello*{{1}}*`), contradicting ADR 0026 section 7. Fix: `replaceSelectionWith(node, false)` in `helpers/insertion.ts`. A scratch spec inside bold, over a bold selection, and with a stored mark exposes it.

Also: with a real `bds-button` registered under `newSpecPage` (no `MutationObserver`), a later `aria-pressed` change stays on the host; only the first read strips it. And `toolbar` "unset" cannot be plain `=== undefined`: two basics specs set it to `undefined`/`null` after mount and expect no toolbar, so a `toolbarAssigned` flag set in the `@Watch` marks "consumer has set it".
