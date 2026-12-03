---
name: browser-focus-check-needs-settle-time-after-lazy-load
description: "A focus check at a fixed 100-200 ms delay after a mouse open reports 'focus on the trigger' while lazy chunks and emoji data still load. Sample document.activeElement at 1-2 s before calling a focus bug."
---

# Sample focus after lazy loading settles, not at a fixed delay

A check made 100 to 200 ms after a mouse open can report "focus stayed on the trigger" when the component is still loading lazy chunks. The emoji picker loads a waterfall of chunks plus the emoji data first. Focus lands about 50 to 300 ms later locally and seconds on a slow link.

**Method:**

- Wrap `focus()` to record each call.
- Sample `document.activeElement` at 1 to 2 s.
- Only then call it a focus bug.

**Evidence (EOA-21589):** 288 cold runs showed no focus loss once sampled at that time.

Related: `stencil-dev-server-stale-lazy-chunk.md` and `chrome-headless-dump-dom-browser-verification.md`.
