# TBD — bds-dropdown and bds-list-menu: reopened list scroll position (and End key)

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source:** EOA-22749, plan task T36 (origin: T11 QA, Chromium); decided 2026-12-17 that the text editor does not fix it
**Overlap:** the End key is §4-A of `TBD-bds-text-editor-shared-component-followups.md`: with a `bds-dropdown` menu open, ArrowLeft, ArrowRight, Home and End close the menu and move focus to a `bds-button-group` or `bds-toolbar` button (found in EOA-18739, with a proposed fix and acceptance criteria, reproduced in three browsers). Decide the End part there, not here. The scroll position on reopen is new and is not in the umbrella.
**Suggested project:** EOA · components: `bds-dropdown`, `bds-list-menu` · type: Task

## Summary

A long list reopens at its previous scroll position with the selected item out of view, and End inside an open list moves focus to the last button of the toolbar around it.

## What is known

- The Size list of `bds-text-editor` reopens at its previous scroll position, with the selected item out of view.
- Pressing End inside an open list moves focus to the toolbar's last button instead of the last list item. This is §4-A of the umbrella ticket (see Overlap).
- Both come from `bds-dropdown` or `bds-list-menu`, not from the editor. Which of the two owns each is not established.

## Scope

**In:**
- Find the owner of each behavior.
- Fix: reopen with the selected item in view; End moves to the last item of the open list.
- Specs for both.

## Acceptance Criteria

- [ ] On reopen the selected item is visible.
- [ ] End in an open list focuses its last item and does not move focus to the surrounding toolbar.
- [ ] The text editor Size and Font menus behave the same, checked in the playground.

## Open Questions

- Which component owns each behavior.
- Whether other components that use the list (select, date picker presets) already rely on the current behavior.
