# TBD — bds-text-editor v3, phases 2 and 3: rich HTML output

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Status:** Design validated, spike concluded and ADR 0026 accepted (2026-12-04). Phase 1 (WhatsApp) is Jira story EOA-22368, merged to `develop` as `4254d23c`; its ticket is `ai-work/tickets/EOA-22368-bds-text-editor-v3-phase-1.md`. Phase 2 is Jira story EOA-22749, implemented and closed locally on 2026-12-17 (plan `ai-work/plans/EOA-22749-bds-text-editor-v3-phase-2.md`, status done; the pull request is drafted and not merged yet); its ticket is `ai-work/tickets/EOA-22749-bds-text-editor-v3-phase-2.md`, and its HTML amendment to ADR 0026 is accepted. Phase 3 is optional, reviewed after phase 2 merges, and has no plan.
**Goal:** Grow `bds-text-editor` into the rich HTML editor behind the CKEditor 4 screens it replaces (for example, "Edit header and footer"), on top of the engine and the `format` mechanism phase 1 shipped. Plain text stays the default.

**Design:** `ai-work/sessions/2026-12-04-bds-text-editor-v3-design.md`. **Research:** `ai-work/research/2026-12-04-bds-text-editor-v3-spike.md` (use cases, tool inventory, icons, estimates).

## Jira fields (copy when creating)

- **Summary:** Implement Text Editor v3: rich HTML output (phase 2 and phase 3 stories)
- **Type:** One story per phase (two stories) under the v3 epic that holds EOA-22368; one implementation plan per story, written when its phase is about to start
- **Links:** follows EOA-22368 (phase 1) and the v2 ticket (`EOA-21589-bds-text-editor-v2.md`)

## Scope

One component, `bds-text-editor`, whose `format` prop gains `html` (`text` default, `whatsapp` from phase 1). New tools are internal add-on modules under `tools/`; Emoji, Link and Fields stay in the component as core tools (decided 2026-12-09), and Link moves into the contract in phase 3 when it becomes an anchor. There is no public plugin API. Each phase is one or two reviewable pull requests.

**Phase 2 — HTML base and text styling (about 2 weeks)**

- `html` mode, with pasted and loaded HTML cleaned by `dompurify` (already a dependency) and reduced to what the enabled tools allow.
- Bold, Italic, Underline, Strikethrough.
- Format menu: paragraph, headings, and Clear formatting as its last item.
- Font, Size, Text colour, Background colour: read inline styles and classes, write inline styles.
- Alignment (left, centre, right, justify), Horizontal line.
- Source view as a plain text area.
- Fields inside rich content, with the same token behaviour as v1.

**Phase 3 — structure and media (about 2 weeks)**

- Image and Table.
- Lists menu: bulleted, numbered, increase and decrease indent (Tab and Shift+Tab inside lists).
- Link as a real anchor, with "Remove link" in its popover.
- Undo and Redo buttons (the shortcuts already work).

**Out:**

- Find, Replace, Maximize and Blockquote (dropped 2026-12-04; Maximize appears in two of the three HTML screens, so product can ask for it back).
- A public plugin API; class output for styling (until an in-product use case asks for it); an overflow "More" menu for long toolbars (the toolbar wraps instead).
- Real-time collaboration and comments; SMS segment counting (separate decision); paste from Word beyond what the cleaning keeps.

## Acceptance Criteria (draft)

- [x] ADR 0026's HTML amendment is accepted before phase 2 (2026-12-11).
- [ ] HTML output contains only the formatting the configured tools allow; pasted, loaded and Source-view content is cleaned to match, including a corpus of attack payloads.
- [ ] Switching between Source view and the editor keeps the content.
- [ ] Every tool works in Chromium, WebKit and Firefox and through the React and Vue wrappers, in all four brand themes.
- [ ] Coverage of at least 80% (the mutation score gate was dropped on 2026-12-17, user decision). Phase 2 measured 97.38% of statements over the editor folder.
- [ ] The rich-content styles and the Image and Table forms are reviewed in Storybook before each phase's pull request (no Figma designs).
- [ ] The `text` and `whatsapp` formats keep their behaviour, and the `text`-mode bundle grows only by what the `html` loading mechanism needs.

## Dependencies

- Phase 1 (EOA-22368) merged: it ships the `format` mechanism, the add-on contract, the mark tools and the `bds-button` forwarding that phase 2 builds on.
- **Dependency rule (user decision, 2026-12-11):** the HTML format is built on the current ProseMirror implementation. First-party ProseMirror packages (same project and maintainers as the engine already shipped, lazy-loaded) are allowed; no other new dependency. `dompurify` is already a dependency and can be reused for sanitising. The phase 2 spike lists the HTML features the screens need and marks which ones need a package (lists, tables).
- ADR 0026 amendment for HTML, before phase 2 (allowed markup, cleaning layers, styling read and write rules, the `html` default toolbar).
- Spike checks done on 2026-12-04 (research F10): lazy tool modules with JSX work in both Stencil builds; `prosemirror-schema-list` 1.6.1, `prosemirror-inputrules` 1.7.0 and `prosemirror-tables` 1.8.5 add about 15 kB gzipped, all lazy; the colour tools compose the panel parts of `bds-color-picker`. Fetch current versions from the npm registry before use.
- Icons: 17 needed glyphs exist; every missing one has a fallback. Request Strikethrough, Numbered list and Clear formatting from the icon designer to replace the fallbacks.
- No Figma designs will be requested: behaviour follows CKEditor 4 and 5 and the WAI-ARIA APG toolbar example; visuals come from existing Boreal components.
- HTML contract evidence before phase 2: a value copied from a live screen (`CKEDITOR.instances[<name>].getData()` in the console), or else a corpus generated with CKEditor 4 and each screen's toolbar. The HTML tools are decided by the team (no product input): the phase 2 and 3 lists.
- Phase 2 needs `bds-textarea` (on `develop` since EOA-21591), so it branches after v2 is rebased onto `develop`.
- Phase 3: phase 2 merged; `prosemirror-schema-list` and `prosemirror-tables`.

## Open questions

- Phase 3 proposals, to confirm: Image by URL plus an optional upload hook, `data:` images dropped on paste; tables without merged cells or resizing; anchors without `target`.
- Source view: a plain text area (assumed), or a code editor with highlighting?
- The unidentified block tool in Figma node `4838:2557`.

## Starting the next phase

Run this checklist when a phase's plan reaches its wrap-up task, before that plan is marked done. The phase 1 plan's T27 points here.

1. The previous phase's plan is done, and its pull request is merged or at least in review.
2. Create the phase's Jira ticket with only that phase's scope and no mention of local artifacts (plans, research, ADR files, AI tooling). Nothing is written to Jira until the user confirms.
3. Write the local ticket draft named with the real ID (for example `EOA-XXXXX-bds-text-editor-v3-phase-2.md`), linking back to this overview instead of repeating it.
4. Check the phase's prerequisites:
   - **Phase 2:**
     - [x] The HTML amendment to ADR 0026 is written and accepted (2026-12-11; design `ai-work/sessions/2026-12-11-bds-text-editor-v3-phase-2-design.md`) (allowed markup, cleaning layers, styling read and write rules, `html` default toolbar).
     - [x] (2026-12-14, T2 of the phase 2 plan) HTML evidence gathered: a corpus generated with CKEditor 4.22.1, 28 fixtures kept in `__test__/fixtures/ckeditor4/`.
     - [x] (2026-12-11, `develop` is an ancestor of the branch) The branch includes `bds-textarea` (v2 rebased onto `develop`) for Source view.
     - [x] (2026-12-11: hide alpha and write opaque hex; a `labels` key passed to a new label prop on `bds-color-controls`) The colour-tool gaps are decided: hide alpha or write opaque hex; a prop to localise "Suggested colors".
   - **Phase 3:**
     - [ ] Phase 2 is merged.
     - [ ] The Image, Table and link-anchor proposals are confirmed (URL plus optional upload hook and no `data:` images; no merged cells or resizing; no `target`).
     - [ ] Current versions of `prosemirror-schema-list` and `prosemirror-tables` fetched from the npm registry.
5. Write the plan with `/writing-plans`, named with the ticket ID.
6. Update this overview's status line and `ai-work/plans/INDEX.md`.

## Notes

- Phase 2 has its plan (`EOA-22749-bds-text-editor-v3-phase-2.md`, done). Phase 3 has none: one plan per phase story, written when the phase is about to start, after phase 2 merges (decided 2026-12-04).
- Background: `ai-work/research/2026-11-13-bds-text-editor-engine-spike.md` (ProseMirror was chosen partly because the same engine can grow into this version).
- Related follow-ups: `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` (§19, the `bds-toolbar` text-formatting stories, is unblocked and independent of these phases; §20 to §26 came from phase 1). Phase 2 follow-ups, local drafts: `TBD-bds-text-editor-external-drop-text-whatsapp.md`, `TBD-bds-text-editor-table-paste-gaps.md`, `TBD-bds-tooltip-dismiss-on-escape.md` (also §21), `TBD-bds-dropdown-list-menu-scroll-and-end-key.md` (End is §4-A), `TBD-bds-button-pressed-hover-tint-loss.md`, `TBD-bds-toast-sanitise-custom-content.md`, `TBD-boreal-wrappers-skiplibcheck-types.md`.
- Carry-over from phase 1: the HTML phase should reuse the catalog rows FM-TE-65 to FM-TE-86 as a checklist of editor edge cases, and revisit the accepted limits that depend on the WhatsApp value (a mark next to a field chip, copy round-trip).
- Carry-over from phase 2 for phase 3: a table in pasted or loaded HTML is flattened to text in `formats/html/tables.ts` (`flattenTables`, a space between cells, one paragraph per row), and images are cleaned out by the allow-list; both change when Table and Image become tools (the allow-list is built from the enabled tools). The catalog rows FM-TE-87 to FM-TE-106 are the phase 2 additions to reuse as a checklist.
