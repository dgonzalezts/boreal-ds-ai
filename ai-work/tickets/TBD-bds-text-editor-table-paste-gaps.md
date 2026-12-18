# TBD — bds-text-editor html: table paste gaps (bare rows, nested blocks)

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source:** EOA-22749, plan task T52 (fix `973370da`, docs `93861ba0`), known gaps 1 and 2
**Suggested project:** EOA · component: `bds-text-editor` · type: Task

## Summary

A table in pasted or loaded HTML becomes text, one paragraph per row, a space between cells. Two gaps remain.

## What is known

- `<tr><td>` without a `<table>` is dropped by the browser's fragment parser before the sanitizer, so its cells run together.
- `blocksOfRow` in `formats/html/tables.ts` unwraps every `p` and `div` inside a cell, also inside a nested `blockquote` or `li`, which may leave padded spaces there. Reported by the testing agent; not run.
- Real Office and spreadsheet clipboards, Firefox and WebKit were not tried for table paste.

## Scope

**In:**
- Decide whether bare rows are worth handling (for example, by wrapping them in a table before the sanitizer).
- Check the nested block case.
- Specs for both.

## Acceptance Criteria

- [ ] A pasted bare row keeps its cells apart, or the gap is accepted and documented.
- [ ] A cell with a nested `blockquote` or list gives clean paragraphs without padded spaces.
- [ ] Table paste checked with a real spreadsheet copy in Chromium, Firefox and WebKit.

## Open Questions

- Whether either gap is reachable from real clipboards.
