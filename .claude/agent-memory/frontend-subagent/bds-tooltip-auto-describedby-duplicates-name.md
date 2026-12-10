---
name: bds-tooltip-auto-describedby-duplicates-name
description: A bds-tooltip slotted into a bds-button sets aria-describedby on the inner button, so VoiceOver speaks the label twice; use manual mode plus host-level hover/focus handlers
metadata:
  type: project
---

`bds-tooltip` auto-discovers its trigger as `parent.closest('button, input, select') ?? parent.querySelector('.bds-button, button, ...')`. Slotted in a `bds-button`, the slot polyfill relocates it inside the inner `<button>`, so `aria-describedby` lands on the inner button. Name (from `aria-label`) stays correct, but the description repeats the tooltip text: VO reads "Italic Italic (cmd I)". Confirmed with CDP `Accessibility.getPartialAXTree` (name from `aria-label` only, description = tooltip text).

**Why:** a wrapper span does not help (`querySelector` still finds the inner `.bds-button`).
**How to apply:** for icon buttons whose tooltip repeats the label, render `<bds-tooltip manual>` and drive it from `onMouseEnter`/`onMouseLeave`/`onFocusin`/`onFocusout` on the `bds-button` host (`anchorTo(inner button)` then `showTooltip()`). Escape needs no handler inside `bds-text-editor` (its capture handler returns focus, which hides the tooltip). `bds-button` forwards only `aria-pressed` and `aria-keyshortcuts` to the inner button.

In `newSpecPage`, `prosemirror-keymap` fixes `Mod` at import time from `navigator.platform` (MacIntel here, so `metaKey`), regardless of later `jest.spyOn(navigator, 'platform')`. Build key events with the same import-time test as `bds-text-editor.plugins.spec.ts` (`KEYMAP_MOD_KEY`).
