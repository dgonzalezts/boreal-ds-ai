---
name: scroll-container-clips-focus-ring-padding-trick
description: A scrolling wrapper (overflow-y:auto forces overflow-x clipping) clips the 3px Boreal focus ring of edge cells; the padding + negative-margin recipe used for bds-emoji-picker and its 2px next-row sliver limit
metadata:
  type: reference
---

`bds-focus-ring` is `0 0 0 1px white, 0 0 0 3px focus` (3px outside the element), and any `overflow` other than visible clips it. For a grid inside a scroll wrapper (`bds-emoji-picker__scroll`, EOA-21589 T7): give the wrapper `box-sizing: content-box` + `padding` (4px = gap-2xs inline/top, 2px = gap-3xs bottom), cancel it with an equal negative `margin` so layout is unchanged, and cancel the table's outer `border-spacing` with `margin: -gap` + `width: calc(100% + 2 * gap)` (the calendar-grid trick). Then `max-height` as a content-box value equals exactly N rows (6 rows = 6 * 32 + 5 * 2).

**Why:** bottom padding larger than the row gap reveals a sliver of the next row at scroll top (a 4px bottom padding showed 2px of row 7); 2px (= the row gap) hides it at the cost of a 1px thinner ring on the bottom row.

**How to apply:** any new scrolling grid/list of focusable cells. `scrollbar-gutter: stable` is unsupported before Chrome 94 / Firefox 97 / Safari 18.2, so layout must still work without it (table is `width: 100%`, columns spread).
