---
name: prosemirror-escape-default-prevented-not-handled
description: "ProseMirror calls preventDefault() on Escape (keyCode 27) in captureKeyDown, so Escape from the editable arrives with defaultPrevented true. Consumers must not treat defaultPrevented as 'already handled'."
---

# ProseMirror sets `defaultPrevented` on Escape

ProseMirror calls `preventDefault()` on Escape (keyCode 27) inside `captureKeyDown`. An Escape that bubbles up from the editable therefore arrives at a host with `defaultPrevented` true, even though the host has not handled it.

**Rule:** do not use `event.defaultPrevented` to mean "already handled". Track your own handled state.

**Evidence:** EOA-21589, `bds-text-editor`. The fact is also documented in the editor MDX.

Related: `keyboard-controller-fallback-consumes-escape.md`.
