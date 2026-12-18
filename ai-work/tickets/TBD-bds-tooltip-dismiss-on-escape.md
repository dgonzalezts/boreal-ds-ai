# TBD — bds-tooltip: a hover-opened tooltip does not close on Escape

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source:** EOA-22749, failure mode FM-TE-82 in `ai-work/testing/failure-modes/bds-text-editor.md` (confirmed again 2026-12-11, 4 of 4 checks, Chromium)
**Overlap:** the same defect is §21 of `TBD-bds-text-editor-shared-component-followups.md` (found in EOA-22368, with acceptance criteria). File only one of the two: this standalone draft for Jira, then remove §21 from the umbrella, or fold this draft into §21.
**Suggested project:** EOA · component: `bds-tooltip` · type: Task

## Summary

A tooltip opened by hovering stays open after Escape until the pointer leaves. A tooltip opened by keyboard focus closes.

## What is known

- Hover the Bold button in `bds-text-editor` and press Escape with the pointer over it: the tooltip stays.
- WCAG 1.4.13 (content on hover or focus) asks that such content be dismissible without moving the pointer.
- The text editor passes through the tooltip behavior of `bds-tooltip`; nothing to change in the editor.

## Scope

**In:**
- Make the hover-opened tooltip close on Escape.
- A unit spec for Escape on a hover-opened tooltip.

## Acceptance Criteria

- [ ] Escape closes a tooltip opened by hover and by focus.
- [ ] The tooltip reopens on the next hover or focus.
- [ ] Existing tooltip specs still pass.

## Open Questions

- Whether Escape should be handled at the tooltip or at the document level (a tooltip nested in a popover must not close the popover).
