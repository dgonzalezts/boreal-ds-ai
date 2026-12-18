---
name: bds-button-aria-host-attributes-consumed
description: "bds-button forwards aria-pressed, aria-keyshortcuts and aria-disabled to its inner button and removes them from the host; a toggle must keep its own state, only 'true' and 'false' are observed after load, and aria-disabled is not set on the host"
---

# `bds-button` consumes the ARIA state attributes on its host

`bds-button` reads `aria-pressed`, `aria-keyshortcuts` and `aria-disabled` from the host, writes them to the inner `<button>` and removes `aria-pressed` and `aria-keyshortcuts` from the host (`aria-disabled` is never written back to the host).

**Consequences:**

- A toggle must keep its own state. Reading `el.getAttribute('aria-pressed')` after the first render returns `null`.
- `aria-disabled` is observed only as `"true"` or `"false"` after load. `removeAttribute('aria-disabled')` leaves the last value in force; use `setAttribute('aria-disabled', 'false')`.
- Assert on the inner button: host `aria-disabled` is `null` while the inner button reads `"true"`.
- `aria-disabled="true"` keeps the button focusable and inert (no click, no submit); native `disabled` and `loading` win.

**Evidence (EOA-22368):** manual QA of the toggle and soft-disabled playground cases; the MDX example uses `setAttribute('aria-disabled', 'false')`.

**Rule:** when a test or a playground readout needs the state of a `bds-button`, read the inner button.
