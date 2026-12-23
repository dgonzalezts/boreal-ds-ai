# PR Title

feat(web-components): EOA-22749 add the html format and its tools to bds-text-editor

---

# PR Body

## Description

Adds `format="html"` to `bds-text-editor`. The editor now reads and writes HTML, with the toolbar tools that HTML needs: format menu, alignment, horizontal line, font, size, text and background colour, and a Source view. Consumers that do not set `format`, or set `whatsapp`, see no change.

The HTML value holds only the formatting the enabled tools allow. Loaded, pasted, dropped and Source view content is cleaned to match, and values written by CKEditor 4 load with their formatting and are stable when loaded and saved again.

## Implementation Details

- Three cleaning layers on every path into the editor: a DOMPurify allow-list built from the enabled tools, a post-sanitizer pass, then the ProseMirror schema parse.
- DOMPurify and the HTML format load lazily, on the first `format="html"`. The plain-text path does not load them. No new runtime dependency.
- A table in pasted or loaded HTML becomes text: a space between cells and one paragraph per row. A bare `<tr><td>` without `<table>` is dropped by the browser parser before cleaning, so its cells still run together.
- A mixed-value state shows when a selection spans different font, size or colour values.
- Drop cleaning goes through the same path as paste. Dragging a field chip inside the editor is unchanged.
- Failed or pending format loads leave the editor read-only with a warning; a reload recovers it.

## Impact Analysis

- Bundle, production build, gzip -9: the main chunk grows by 14.4 KB (+9.2%), from 155.9 KB to 170.3 KB, because the HTML tool registry is static. DOMPurify (22.3 KB) and the `formats/html` loader target (4.3 KB) stay in lazy chunks. Lazy-loading the tools themselves is not planned.
- No change in behaviour, value, events or default toolbar for `text` and `whatsapp`.
- No breaking change.

## Testing Conducted

**Automated:**

- [x] Full unit suite: 478 suites, 11,365 tests pass, with no console output from any spec. The production build finishes with no errors or warnings.
- [x] Coverage over the `bds-text-editor` component folder: statements 98.31%, branches 93.12%, functions 98.30%, lines 98.97%.
- [x] CKEditor 4 corpus: 28 recorded fixtures keep their formatting and are stable on the second pass.
- [x] Attack payloads in a real browser (svg, math, noscript, `javascript:` urls, iframe srcdoc, table-based) executed nothing.

**Manual:**

- [x] Developer pre-run of an earlier 52-case version of the manual test plan in Chromium, Firefox and WebKit: 51 steps pass and the retry after a failed load needs a reload, which is now documented. React and Vue wrappers checked through the packs.
- [ ] The 30-case manual test plan (`ai-work/qa/test-plans/EOA-22749-bds-text-editor-v3-phase-2-test-plan.md`) is a blank form for the QA contact: not run yet. Its playground sections `tc-01` to `tc-30` were loaded in Chromium with no script errors.
- [x] Four brand themes: paragraph contrast 12.63, 14.40, 10.48 and 12.55:1.
- [ ] VoiceOver and NVDA checklist in the test plan: for the reviewer to run, not run yet.
- [ ] Real spreadsheet and Office clipboards, Safari.app: not run.

## Related Changes

- **boreal-docs**: stories and MDX for the new format, mixed state, drop cleaning, format switch and load failure.
- **boreal-react / boreal-vue**: wrappers regenerate; parity checked through the packs.

## Additional Remarks

- Accepted gaps, logged for follow-up: external drop into `text` and `whatsapp` editors is not matched to fields and not cut to the limit (an over-limit drop is refused whole); a hover tooltip stays open after Escape (FM-TE-82, `bds-tooltip`); the bare `<tr><td>` case above.
- Out of this PR: hardening of `bds-toast` custom-content sanitising and the published wrapper types that fail with `skipLibCheck: false` have their own tickets.
- Review follow-up: the editor's repeated constants now live in `utils/constants.ts`, the HTML escaping is one shared helper, the specs print no console output, and the drag event test helper in `utils/testing` takes extra properties. No component behavior changes beyond escaping non-breaking spaces when plain text is pasted as HTML.
- `packages/boreal-web-components/src/index.html` is in this PR for code review only: the 30 `tc-NN` manual QA sections. It is dev-only and is deleted just before merging.
- Merge: set the squash message to keep the title above.

## References

Refs EOA-22749

## Checklist

- [x] Follows conventional commit format: `feat(scope): TICKET-ID description`
- [x] Ticket reference included
- [x] No `any`, no inline comments, `var(--boreal-*)` tokens only
- [x] Unit test coverage ≥ 80% statements
- [x] JSDoc and Storybook stories and MDX added
- [ ] Screen reader verification (VoiceOver/NVDA): pending, see above
- [x] Bundle size impact assessed (+14.4 KB gzip in the main chunk, accepted)
