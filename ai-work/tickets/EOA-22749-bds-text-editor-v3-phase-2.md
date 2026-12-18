# EOA-22749 — bds-text-editor v3, phase 2: HTML formatting

**Ticket:** [EOA-22749](https://telesign.atlassian.net/browse/EOA-22749) (Story, parent EOA-18400, status Open; created 2026-12-11).
**Status:** Planned: `ai-work/plans/EOA-22749-bds-text-editor-v3-phase-2.md` (pending, 2026-12-11). ADR 0026 HTML amendment accepted (2026-12-11). Open prerequisite: the CKEditor 4 corpus (HTML evidence). Phase 1 (EOA-22368) is done and pending its pull request.
**Overview:** `ai-work/tickets/TBD-bds-text-editor-v3-phases-2-3.md` (phases 2 and 3, the "Starting the next phase" checklist, the dependency rule). Phase 3 stays optional and is reviewed after phase 2.

**Design:** `ai-work/sessions/2026-12-11-bds-text-editor-v3-phase-2-design.md`. **Contract:** ADR 0026, amendment "HTML format (phase 2)". **Earlier design and research:** `ai-work/sessions/2026-12-04-bds-text-editor-v3-design.md`, `ai-work/research/2026-12-04-bds-text-editor-v3-spike.md`.

## Jira fields

- **Summary:** bds-text-editor — Text Editor component (Complex) v3, phase 2: HTML formatting
- **Type:** Story, parent EOA-18400 (same epic as EOA-22368)
- **Links:** is blocked by EOA-22368 (Jira has no "follows" link type)
- **Description:** the sections below, from Goal to Dependencies (no local references). Summary, description and link written to Jira on 2026-12-11; keep both in sync.

## Goal

Add an HTML output to `bds-text-editor` with the text-styling tools of the "Edit header and footer" screen, as the second of three deliveries of the Text Editor v3. It replaces the CKEditor 4 formatting on screens that do not need images, tables or lists; those come in the third delivery. Plain text stays the default.

## Scope
### HTML format
- `format` gains `html`. `value` is the cleaned HTML fragment (no html or body element); an empty editor gives an empty string.
- Default toolbar for `html`: `format,font,size,|,textcolor,backgroundcolor,|,bold,italic,underline,strikethrough,|,alignleft,aligncenter,alignright,alignjustify,|,hr,|,fields,source`. An explicit `toolbar` is honoured, as in the other formats.
- The `html` format and its tools load on first use, so plain-text and WhatsApp editors do not download them.

### Allowed markup and cleaning
- Each enabled tool declares the markup it writes; everything else is removed. Written markup: paragraphs, headings 1 to 3, line breaks, horizontal lines, strong, em, u, s, code, and span with inline font-family, font-size, color and background-color. Alignment is written as text-align on the block.
- Reading accepts older shapes and writes the canonical ones: b, i, strike, del, CKEditor 4 font tags and align attributes, and headings 4 to 6 (read as heading 3). Classes are read for styling and never written.
- Loaded values, pastes and Source view content pass three cleaning steps: a sanitiser allow-list built from the enabled tools, the editor's document model, and a value check in each styling tool (font from the list, size from the list, colours as hex).
- Markup of a tool that is not in `toolbar` is removed, so the value never holds formatting the toolbar cannot produce.
- The editor is not a security boundary: values must still be cleaned on the server.

### Tools
- Bold, Italic, Underline, Strikethrough; Code is allowed but not in the default toolbar.
- Format menu: Paragraph, Heading 1, Heading 2, Heading 3, and Clear formatting as the last item.
- Font and Size menus, with CKEditor 4's default lists.
- Text colour and Background colour popovers built from the colour picker panel, without transparency (colours are written as opaque hex), with CKEditor 4's 24 default swatches and a "Remove colour" button.
- Alignment: left, centre, right, justify. Horizontal line.
- Source view: the Source button swaps the editing area for a text area with the HTML; returning re-applies the cleaning. Other tools are disabled while it is open.
- Fields inside rich content, written as their tokens, with the same chip behaviour as the plain-text format.

### Counting
- The character limit counts the visible text and field weights, not markup. Refusals at the limit are announced as in the WhatsApp format, including leaving Source view with content over the limit.

### Colour picker changes
- The colour picker panel parts get an optional way to hide transparency and a label for the "Suggested colors" heading. Their defaults keep today's behaviour.
- The editor's `labels` object gains a key for that heading and the new tools' names.

### Quality
- Test fixtures generated with CKEditor 4 and each HTML screen's toolbar, so values saved by the old screens load correctly.
- A corpus of attack payloads (scripts, event attributes, javascript and data URLs, CSS url and expression, broken nesting) checked against each cleaning step and end to end.
- Mutation testing of the new units: dropped by the user on 2026-12-17 (the suite is too large to mutate in reasonable time); coverage stays the gate.

### Documentation
- Storybook story and docs for the HTML format: allowed markup, cleaning, the tools, Source view and the server-side cleaning note.

## Out of scope
- Image, Table, the Lists menu, Link as a real anchor, and Undo and Redo buttons: the third delivery, reviewed after this one.
- Find, Replace, Maximize and Blockquote.
- Writing classes for styling, a "More" overflow menu, a public plugin API.
- A code editor with syntax highlighting for Source view.

## Acceptance criteria

Checked 2026-12-17 against the evidence named on each line.

- [x] Consumers that do not set `format`, or set `whatsapp`, see no change in behaviour, value, events or default toolbar. Evidence: the editor suite (69 suites, 5,879 tests) covers the text and whatsapp paths; the pre-run covered the text and whatsapp paths in Chromium, Firefox and WebKit.
- [x] The HTML value contains only the formatting the enabled tools allow; loaded, pasted and Source view content is cleaned to match, and every attack payload is removed or neutralised. Evidence: three-layer cleaning with specs for the allow-list, the post-sanitizer pass and the schema parse; real-browser attack payloads (svg, math, noscript, `javascript:` urls, iframe srcdoc, table-based) executed nothing.
- [x] Values generated by CKEditor 4 with the HTML screens' toolbars load with their formatting, and loading then saving gives a stable value. Evidence: `html-corpus.spec.ts` runs the 28 recorded CKEditor 4.22.1 fixtures, "keeps its formatting and writes only canonical markup" and "is stable on the second pass".
- [x] Switching to Source view and back keeps the content. Evidence: Source view specs.
- [ ] Every tool works from the toolbar and its menus with keyboard and pointer, shows its state at the cursor, and is announced correctly by screen readers. Keyboard, pointer, state and focus checks passed in the developer pre-run in three browsers (not the QA contact's run); the VoiceOver and NVDA checklist in the test plan is for the user to run and has not been run.
- [x] Works in Chromium, WebKit and Firefox and through the React and Vue wrappers, in all four brand themes. Evidence: the developer pre-run (52-case version, three engines), the wrapper run through the packs, and the four theme contrasts measured on the 30-case playground in Chromium. The QA contact has not run the 30-case test plan yet.
- [x] Unit test coverage of at least 80% (the mutation score gate was dropped on 2026-12-17). Evidence, measured 2026-12-17 over `bds-text-editor/**`: statements 97.38%, branches 90.96%, functions 96.85%, lines 98.21%.
- [ ] The plain-text bundle grows only by what loading the HTML format needs; no new runtime dependency. DOMPurify and the html format stay lazy and no dependency was added, but the main chunk grows by 14.4 KB gzip (+9.2%) because the html tools sit in it. Accepted by the user on 2026-12-17; the lazy loading of those tools is T53.
- [ ] The rich-content styles are reviewed in Storybook before the pull request. The 12 new stories were checked in four themes in T21, and the plan records the user review of the styles in Storybook as part of that task; the user has not confirmed it in this wrap-up, so it stays unticked until they do.

## Dependencies
- Phase 1 ([EOA-22368](https://telesign.atlassian.net/browse/EOA-22368)) merged: the `format` mechanism, the formatting tools and the toggle-button support.
- Icon request to the icon library owner (not blocking): strikethrough and clear formatting glyphs. Until then, Strikethrough is a text button and Clear formatting is a menu item.
