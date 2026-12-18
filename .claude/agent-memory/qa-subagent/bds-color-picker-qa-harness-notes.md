---
name: bds-color-picker-qa-harness-notes
description: bds-color-picker QA facts: value normalises to 8-digit hex on load, playground readout captures bubbled child events, swatch group uses roving tabindex, outside click does not emit bdsBlur, centre click does not open
metadata:
  type: project
---

`bds-color-picker` QA facts verified in live Chromium and Playwright WebKit (2026-12-16, EOA-22749 T12 escape check).

- The `value` prop is rewritten to 8-digit hex on load: `value="#000000"` reads back as `#000000FF`. Picks write 6-digit uppercase (`#FFFFFF`, `#0000FF`). Assertions must normalise or expect `#000000FF` before the first pick.
- The playground `#temp-picker-state` readout is unfiltered. It logs `valueChange "100"` and `bdsChange` from the alpha `bds-number-field` inside the popover, because those events bubble to the host. Filter on `event.target === picker` when reading the readout.
- Preset swatch aria-labels follow the preset string's case (`Color #ff0000` for a custom lowercase preset). Default presets are uppercase, so selectors must match case.
- Swatches use a roving tabindex: the selected swatch is `tabindex=0`, the rest are `-1`. Tab leaves the popover from the selected swatch; ArrowRight moves focus without committing; Enter commits.
- An outside click closes the popover and leaves the value committed, but no `bdsBlur` fired in my probe. Blur from popover content may not reach the wrapper's focusout listener. Unverified against a clean baseline; treat as a lead.
- A mouse click at the picker's horizontal centre (x = centre) did not open the popover in my runs, while x = left + 300 did. Not root-caused.
- Playwright `scrollIntoView` followed by a rect read is racy. Pass `behavior: 'instant'` and settle about 1 s before clicking.
- WebKit reached the black swatch in 6 Tab presses, Chromium in 8. Tab order differs by engine; do not hard-code counts.

**Why:** these traps made a first-pass Escape check look like a value revert (readout noise, 8-digit initial value, misfiring clicks). The pick itself commits on click or Enter, before any close.

**How to apply:** when writing or running a picker check, normalise the value, filter readout events by target, use case-matched labels, and use instant scroll plus a settle delay before clicking.

Related: [[bds-button-stops-native-click-propagation]], [[playwright-programmatic-focus-not-focus-visible]]
