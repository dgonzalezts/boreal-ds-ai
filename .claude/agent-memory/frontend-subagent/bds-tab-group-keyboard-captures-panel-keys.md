---
name: bds-tab-group-keyboard-captures-panel-keys
description: bds-tab-group attaches its KeyboardController to the whole group host, so ArrowLeft/Right/Home/End (and Shift+Arrow with preventDefault) from interactive content inside a panel move or select tabs; panel content must stop those keys at the bds-tab-content
metadata:
  type: project
---

`bds-tab-group` calls `_keyboard.attach(this.el)` on the group host, which also contains the `slot="panel"` content. Its linear navigation (horizontal) binds ArrowLeft, ArrowRight, Home, End, and always registers Shift+Arrow reorder bindings with `preventDefault: true`. A keydown from a search input or a grid button inside a `bds-tab-content` bubbles to the group, resolves no current index (-1), and jumps to the first tab (selecting it in `automatic` mode), and Shift+Arrow in a text field loses its native selection behaviour.

**Why:** found while building `bds-emoji-picker` (search bar and emoji grid inside the active panel). Only visible in a real browser, not in `newSpecPage`.

**How to apply:** put `onKeyDown` on each `bds-tab-content` that calls `event.stopPropagation()` for `KEYBOARD.ArrowLeft/ArrowRight/Home/End` only. Stopping all keys would also block the popover's document-level Escape handler. The panel's own inner controller (attached deeper) still runs first because it is a descendant.

Also: `bds-tab-content` decides its initial visibility in `componentWillLoad` from `bds-tab[name=...][selected]` (the reflected attribute), so the tab must render before the content (DOM order: tabs first). `bds-tab` renders an empty `bds-typography` when `titleTab` is empty.
