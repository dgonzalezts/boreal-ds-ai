---
name: bds-button-host-disabled-not-reflected
description: "bds-button does not reflect disabled on its host, so bds-button:not([disabled]) button still matches a disabled inner button. Use button:not([disabled]) for roving-tabindex selectors."
---

# `bds-button` does not reflect `disabled` onto its host

`bds-button` does not reflect its `disabled` prop onto the host element. The inner `<button>` carries `disabled`, but the host does not.

**Consequence:** the selector `bds-button:not([disabled]) button` matches an inner `<button disabled>`. The selector was meant to skip disabled buttons, but it does not.

**Evidence (EOA-21589):** in `bds-toolbar` a disabled first tool kept the only `tabindex="0"`, so keyboard users could not land on any enabled tool. The same selector was in the editor.

**Fix:** select the inner button directly: `button:not([disabled])` (commit c7e5c5ca in `bds-toolbar` and the editor).

**Still open:** `bds-button-group.tsx` uses the old selector. Tracked in the draft `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` section 10.

**Rule:** when a selector needs to skip disabled controls, test the element that actually carries the attribute. Check the host before assuming a Boreal wrapper mirrors its props.
