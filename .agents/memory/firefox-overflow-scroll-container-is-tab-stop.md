---
name: firefox-overflow-scroll-container-is-tab-stop
description: "Firefox makes any overflow:auto scroll container with no focusable child a keyboard Tab stop. Set tabindex=-1 on it to opt out; mock-doc has no layout, so specs must model the scroll container."
---

# Firefox makes an `overflow: auto` container a Tab stop

Firefox makes any scroll container (`overflow: auto` or `scroll`) with no focusable descendant a keyboard Tab stop. Chromium and WebKit do not.

**Evidence (EOA-21589, commit b66f91c2):** the emoji picker's `.bds-emoji-picker__scroll` added an extra Tab stop in Firefox.

**Fix:** `tabindex="-1"` on the scroll container. This removes it from the Tab order and keeps it scrollable with the mouse and touch.

**Testing:** mock-doc has no layout, so a spec cannot show the scroll container. Model it with the attribute and verify the Tab order in Firefox by hand.

**Related:** `playwright-webkit-is-not-safari.md` covers other engine-specific gaps.
