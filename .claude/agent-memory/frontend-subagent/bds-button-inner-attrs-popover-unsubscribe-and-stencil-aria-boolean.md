---
name: bds-button-inner-attrs-popover-unsubscribe-and-stencil-aria-boolean
description: aria-describedby written onto bds-button's inner button by a slotted bds-tooltip is wiped by bds-popover.setAnchorElement; Stencil renders aria-*={true} as "" and never removes aria-*={false}; mock-doc has no MutationObserver
metadata:
  type: project
---

Found implementing EOA-22368 T24 (`aria-disabled` forwarding on `bds-button`).

- A non-manual `bds-tooltip` slotted into a `bds-button` sets `aria-describedby` (and `part`) on the INNER `<button>` (`closest('button')`). In `bds-text-editor`, the managed emoji `bds-popover` first auto-discovers that same inner button as its trigger, then `setAnchorElement(host)` calls `unsubscribe(innerButton)`, which removes `part`, `aria-describedby`, `aria-haspopup`, `aria-expanded` from it. The tooltip description is lost (race on load order). Do not use a slotted tooltip as the accessible description of a button that a managed popover anchors to. Also: the popover writes `aria-describedby`/`aria-haspopup`/`aria-expanded` onto the bds-button HOST (generic element, ineffective for AT) — pre-existing.
- Stencil `setAccessor`: `aria-x={true}` renders `aria-x=""`; `aria-x={false}` does NOT remove an existing non-empty value (`'true'`), only `undefined` does. Pass the string `'true'` and `undefined`, never booleans, when the attribute must read `true` or vanish.
- mock-doc has no `MutationObserver`, so a real `bds-button` never mirrors a host attribute set after load in a spec; install `FakeMutationObserver` (`bds-button/__test__/bds-button.test-utils.ts`) for editor specs that need the sync.
- The user-level memory `bds-button-stops-native-click-propagation` is stale: current `handleClick` did not stop propagation (T24 adds `stopPropagation` only for the aria-disabled path).
