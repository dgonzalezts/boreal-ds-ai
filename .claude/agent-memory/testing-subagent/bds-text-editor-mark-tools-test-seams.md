---
name: bds-text-editor-mark-tools-test-seams
description: Where bds-text-editor mark-tool state can and cannot be asserted in newSpecPage (aria-pressed seam, tooltip handlers, cursor-boundary marks, mid-word value round trip)
metadata:
  type: reference
---

Mechanics found writing the phase-1 editor specs (`bds-text-editor.marks.spec.ts`, `.format.spec.ts`, `.emoji-limit.spec.ts`).

- **`aria-pressed` seam:** with the real `BdsButton` registered, the inner `<button>` never updates after load, because live forwarding needs a `MutationObserver` that mock-doc lacks (the inner button stays `'false'` after a toggle). Assert the editor's contract on the host `bds-button` attribute with a plain mount (`mountEditor` default components, no `REAL_TOOLBAR_COMPONENTS`); forwarding itself is covered by `bds-button-aria-pressed.spec.ts`.
- **Unregistered hosts fail `instanceof HTMLElement`:** `mark-tool.tsx`'s `showTooltip`/`hideTooltip` bail out for an unregistered `bds-button` (mock-doc element is not the global `HTMLElement`). Tooltip handler tests need the real `BdsButton` mount. The slotted `bds-tooltip` is relocated inside the inner `<button>`, so removing the button removes the tooltip: re-append the tooltip to the host first to reach the `?? host` anchor fallback.
- **Cursor at the start of a marked run is not pressed:** `$from.marks()` at the boundary reads the node before. Put the cursor one position inside (`indexOf(word) + 2`) for "inside the mark" assertions.
- **Mid-word unformatted insertion does not round-trip:** `insertText`/`insertField` inside a bold word writes `*br*XY*ave*`, which re-parses as one bold span with literal asterisks (closing marker followed by a word character is not a boundary). Never re-set `fields` or `value` after such an insertion in a spec.
- **Bold over a code range is a silent no-op** (`addToSet` keeps code); the announcement then reads "Bold off". Behaviour unspecified, not pinned.
- Stencil dispatches `onMouseEnter` as `mouseenter` here; dispatch plain `new Event('mouseenter' | 'focusin' | ...)` on the host.
