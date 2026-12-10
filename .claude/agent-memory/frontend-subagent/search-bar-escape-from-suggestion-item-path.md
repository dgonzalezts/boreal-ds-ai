---
name: search-bar-escape-from-suggestion-item-path
description: How Escape from a focused bds-search-bar suggestion item travels (list-menu fallback blur, select binding, popover document handler) and why the items list consumes it itself
metadata:
  type: project
---

Escape pressed on a `bds-list-menu-item` inside `bds-search-bar` bubbles item -> `bds-list-menu` (its `KeyboardController` has no Escape binding, so `_releaseFocusOnEscape` calls `preventDefault()` and blurs the item; this is why the event reaches `document` with `defaultPrevented` true) -> `bds-select` (Escape binding: `closePopover()` + rAF focus input) -> host -> `document` (`bds-popover` `attachEscapeHandler`, plus any enclosing popover's). The items-mode list now has `onKeyDown={handleListKeydown}` that stops propagation, prevents default, closes the popover and focuses the input synchronously. Slotted (`slot="list"`) lists are not covered and still leak Escape to ancestors.

**Why:** a consumer `bds-popover` around the bar closed together with the suggestions list.
**How to apply:** any new Escape-consuming path in the bar must keep the input case (`listenKeydown`) untouched; focusing the input synchronously also clears `ItemsNavigationController.focusedValue` through its `focusin` handler, which stops `recoverFocus` re-focusing the blurred item.
