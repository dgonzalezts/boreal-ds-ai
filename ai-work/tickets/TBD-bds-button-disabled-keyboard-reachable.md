# TBD — Keep disabled toolbar buttons keyboard-reachable

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source plan:** `ai-work/plans/EOA-22368-bds-text-editor-v3-phase-1.md` (T25, deferred)
**Suggested project:** EOA · type: Task · components: `bds-button`, `bds-text-editor` (and any other toolbar built from `bds-button`, such as `bds-toolbar`)

**Status (2026-12-10):** draft. Found by the Modern Web Guidance Gate while planning T14 of EOA-22368; deliberately not fixed in that phase.

## Jira fields (copy when creating)

- **Summary:** Keep disabled toolbar buttons focusable so keyboard users can discover them
- **Type:** Task
- **Links:** found in EOA-22368 (T25)

## Problem

The web platform guidance for toolbars (`modern-web-guidance`, guide `toolbar`) says to disable a toolbar control with `aria-disabled="true"` instead of the native `disabled` attribute, so the control stays focusable and reachable by arrow keys, and to ignore activation while it is set.

`bds-button` renders its inner `<button>` with both `disabled` and `aria-disabled` (`bds-button.tsx`, `render()`). The native `disabled` attribute removes the button from the tab order and from arrow-key movement. In `bds-text-editor`, tools are disabled in real situations, for example the emoji button when no space is left (`disabled={this.isDisabled || noSpaceLeft}`) and every tool when the editor is disabled.

Consequences for keyboard and screen-reader users:

- A disabled tool is skipped, so the user cannot find out it exists or why it is unavailable.
- Focus on a button that becomes disabled while focused is lost.

This is an existing behaviour of `bds-button`, not introduced by the v3 work.

## Decisions needed

1. **Where to change it:** `bds-button` for every consumer, only the toolbar-building components (`bds-text-editor`, `bds-toolbar`), or a new opt-in on `bds-button`. Changing `bds-button` alters tab order and click handling everywhere it is disabled, so it needs a full wrapper-parity (React and Vue) and regression pass.
2. **Which disabled cases count:** an editor that is disabled as a whole (a disabled form control should leave the tab order) is different from a single tool that is temporarily unavailable (it should stay reachable).
3. **How a disabled tool is explained:** the tooltip or label should say why, since the user can now reach it.

## Acceptance criteria (draft)

- A disabled tool inside a toolbar is reachable with the toolbar's keyboard navigation and announced as disabled; activating it does nothing.
- The same component, disabled as a whole, keeps its current behaviour (not reachable).
- Disabled styling and the focus ring are unchanged for the visual states that already exist.
- Specs cover focus, arrow-key movement and activation on a disabled tool; the shared keyboard utilities are reused.
- React and Vue wrappers verified through the pack pipelines; behaviour documented in the `bds-button` and toolbar docs.

## Out of scope

- The `bds-text-editor` v3 phases (EOA-22368 and later); this does not block them.
- Other recommendations from the toolbar guide that exceed the supported browser floor (`focusgroup`, `interestfor`, `popover="hint"`).

## Reference

- Digest entry "toggle button pressed state" in `ai-docs/guidelines/modern-web-patterns.md`.
- Guide: `npx -y modern-web-guidance@latest retrieve "toolbar"`.
