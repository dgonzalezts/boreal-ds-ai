# TBD — bds-text-editor: handle an external drop in the text and whatsapp formats

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source:** EOA-22749, plan task T51 (found in T41, 2026-12-17)
**Suggested project:** EOA · component: `bds-text-editor` · type: Task

## Summary

Text dropped from outside the editor into a `text` or `whatsapp` editor is handled by ProseMirror's own parser, so it is not matched to fields and is not cut to the limit.

## What is known

- `plain-paste.ts` has no drop handler. An external drop of `{{1}}` text is not matched to fields.
- The limit plugin refuses an over-limit drop whole (and announces it) instead of cutting it as paste does.
- Internal drag of a field chip is fine.
- Docs: the Formats section of `bds-text-editor.mdx` already states the gap (added in EOA-22749); update it when this lands.

## Scope

**In:**
- Add a drop handler to those formats that reuses their paste path.
- A drop spec per format.

## Acceptance Criteria

- [ ] Dropped text with a configured field token becomes the field, as paste does.
- [ ] A drop that exceeds `charCount` is cut like paste, not refused whole.
- [ ] Dragging a field inside the editor is unchanged.
- [ ] The docs line in Formats is removed or reworded.

## Open Questions

- Whether cutting an over-limit drop (as paste does) is the wanted behavior, or refusing it whole is acceptable.
