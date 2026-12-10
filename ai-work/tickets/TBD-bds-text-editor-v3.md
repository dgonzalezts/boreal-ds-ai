# TBD — bds-text-editor v3

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Status:** Design validated, spike concluded and ADR 0026 accepted (2026-12-04). Phase 1 is Jira story EOA-22368 (description written 2026-12-04 with the phase 1 scope only; summary still says "v3"). Phases 2 and 3 have no Jira ticket yet.
**Goal:** Grow `bds-text-editor` into the editor behind the CKEditor 4 screens it replaces: a WhatsApp composer with formatting markers, and a rich HTML editor (for example, "Edit header and footer"). Plain text stays the default.

**Design:** `ai-work/sessions/2026-12-04-bds-text-editor-v3-design.md`. **Research:** `ai-work/research/2026-12-04-bds-text-editor-v3-spike.md` (use cases, tool inventory, icons, estimates).

## Jira fields (copy when creating)

- **Summary:** Implement Text Editor v3: WhatsApp formatting and rich HTML output
- **Type:** Epic, with one story per phase (three stories); one implementation plan per story, written when its phase is about to start
- **Links:** follows the v2 ticket (`EOA-21589-bds-text-editor-v2.md`)

## Scope

One component, `bds-text-editor`, with a new `format` prop: `text` (default, today's behaviour) | `whatsapp` | `html`. New tools are internal add-on modules; Emoji, Link and Fields stay in the component as core tools (decided 2026-12-09). There is no public plugin API. Delivered in three phases, each one or two reviewable pull requests.

**Phase 1 — WhatsApp on top of the core tools (about 1 week) — Jira EOA-22368**

Contract: ADR 0026 (accepted 2026-12-04). Plan: `ai-work/plans/EOA-22368-bds-text-editor-v3-phase-1.md`.

- **Core and add-ons (decided 2026-12-09; replaces the planned refactor).** Emoji, Link and Fields stay in `bds-text-editor.tsx`, unchanged. The new tools implement an internal add-on contract under `tools/` (contract, registry, toolbar state). The refactor was dropped because verifying it needed a Stryker run of several hours on the component. Moving Link into the contract is reconsidered in phase 3, when it becomes an anchor in `html`.
- **`format` prop:** `'text' | 'whatsapp'` in phase 1 (`'html'` added in phase 2), default `'text'`, not reflected, set once (a runtime change rebuilds and re-parses). Format modules with `parse` and `serialize` under `formats/`; `text` wraps today's serializer.
- **`whatsapp` format** (ADR 0026 §3–4):
  - Tools `bold`, `italic`, `strikethrough`, `code` (inline code), allowed only where their format allows them; ids not allowed in the current format are ignored with a warning.
  - Writes `*bold*`, `_italic_`, `~strike~` and the inline-code marker (exact characters checked against WhatsApp's help page in the plan); boundary whitespace moves outside markers; formatting closes and reopens at line breaks; nesting order bold, italic, strikethrough; code excludes the others; fields allowed inside formatting.
  - Reads paired markers from `value` and paste; unpaired markers stay literal; markers typed by hand stay literal (no input rules).
  - Markers count towards the limit; applying formatting that does not fit is refused.
  - Default `toolbar` when unset: `'emoji,link,|,bold,italic,strikethrough,code'`. Shortcuts `Mod+B`, `Mod+I`, `Mod+Shift+X`, `Mod+E`, shown in tooltips. Strikethrough uses a struck-through "S" text button until the glyph exists.
  - The WhatsApp tools load in the main chunk.
- **On/off state:** `bds-button` forwards host `aria-pressed` to its inner `<button>` live (a `MutationObserver`; removed from the host). No new prop or visual variant. The pressed look is styled inside the editor with an existing selected-state tint, reviewed in Storybook.
- **Mutation testing** of the helper units from the follow-ups draft §18 (`serializer.ts`, `counter.ts`, `plugins/limit.ts`, `plugins/plain-paste.ts`, `emojiSearch.ts`) and the new phase 1 units, at 90% or more per unit. The component files (`bds-text-editor.tsx`, `bds-emoji-picker.tsx`, `bds-toolbar.tsx`) are out of scope (decided 2026-12-09): `bds-text-editor.tsx` alone is 1,149 mutants and several hours.
- **FM-TE-25 spec,** confirmed on 2026-12-04: when room runs out while the emoji picker is open, the picker stays open, and the pick that does not fit is rejected, closes the picker and returns focus to the editor (`ai-work/testing/failure-modes/bds-text-editor.md`).
- **Docs:** stories and MDX for the `whatsapp` format and its tools; the `aria-pressed` forwarding noted in the `bds-button` docs.
- **Out of phase 1:** the `html` format, lazy loading of tools, input rules, WhatsApp lists, quotes and monospace blocks, the §19 story fix (picked up after this phase ships).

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

- [ ] Plain-text consumers from v1 and v2 see no change, and the `text`-mode bundle grows only by the format mechanism and the add-on contract.
- [ ] The existing specs pass unchanged, and the Emoji, Link and Fields code is not moved.
- [ ] `whatsapp` output round-trips: `serialize(parse(x))` keeps the text, and unpaired markers stay literal.
- [x] ADR 0026 is accepted before phase 1 (2026-12-04).
- [ ] ADR 0026's HTML amendment is accepted before phase 2.
- [ ] HTML output contains only the formatting the configured tools allow; pasted, loaded and Source-view content is cleaned to match, including a corpus of attack payloads.
- [ ] Switching between Source view and the editor keeps the content.
- [ ] Toolbar buttons show the formatting active at the cursor, to both sighted and screen-reader users (`aria-pressed` on the inner button, plus the editor's pressed look).
- [ ] Every tool works in Chromium, WebKit and Firefox and through the React and Vue wrappers, in all four brand themes.
- [ ] Coverage of at least 80%, then a mutation score of at least 90% per unit, on the new units and on the helper units listed in the follow-ups draft §18 (component files excluded, 2026-12-09).
- [ ] The editor's pressed look, rich-content styles and the Image and Table forms are reviewed in Storybook before each phase's pull request (no Figma designs).

## Dependencies

- v2 merged. Bitbucket pull request 227 (`feat/EOA-21589-bds-text-editor-v2`, targeting `develop`) was still open on 2026-12-04.
- ADRs 0020 to 0023, accepted on 2026-12-04. ADR 0026 (`format`, the WhatsApp value, on/off tools; accepted 2026-12-04, amends 0021, 0022 and 0023). Before phase 2: its HTML amendment.
- Spike checks done on 2026-12-04 (research F10): lazy tool modules with JSX work in both Stencil builds; `prosemirror-schema-list` 1.6.1, `prosemirror-inputrules` 1.7.0 and `prosemirror-tables` 1.8.5 add about 15 kB gzipped, all lazy; the colour tools compose the panel parts of `bds-color-picker`.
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

Run this checklist when a phase's plan reaches its wrap-up task, before that plan is marked done. The phase 1 plan's T22 points here.

1. The previous phase's plan is done, and its pull request is merged or at least in review.
2. Create the phase's Jira ticket with only that phase's scope and no mention of local artifacts (plans, research, ADR files, AI tooling). Nothing is written to Jira until the user confirms.
3. Write the local ticket draft named with the real ID (for example `EOA-XXXXX-bds-text-editor-v3-phase-2.md`), linking back to this overview instead of repeating it.
4. Check the phase's prerequisites:
   - **Phase 2:**
     - [ ] The HTML amendment to ADR 0026 is written and accepted (allowed markup, cleaning layers, styling read and write rules, `html` default toolbar).
     - [ ] HTML evidence gathered: a value copied from a live screen (`CKEDITOR.instances[<name>].getData()` in the browser console), or else a corpus generated with CKEditor 4 and each screen's toolbar.
     - [ ] The branch includes `bds-textarea` (v2 rebased onto `develop`) for Source view.
     - [ ] The colour-tool gaps are decided: hide alpha or write opaque hex; a prop to localise "Suggested colors".
   - **Phase 3:**
     - [ ] Phase 2 is merged.
     - [ ] The Image, Table and link-anchor proposals are confirmed (URL plus optional upload hook and no `data:` images; no merged cells or resizing; no `target`).
     - [ ] Current versions of `prosemirror-schema-list` and `prosemirror-tables` fetched from the npm registry.
5. Write the plan with `/writing-plans`, named with the ticket ID.
6. Update this overview's status line and `ai-work/plans/INDEX.md`.

## Notes

- No implementation plan exists yet. One plan per phase story, each written when its phase is about to start (decided 2026-12-04): phase 1 drafted on 2026-12-04 after ADR 0026 was accepted; phase 2 after its HTML amendment; phase 3 after phase 2 merges.
- Background: `ai-work/research/2026-11-13-bds-text-editor-engine-spike.md` (ProseMirror was chosen partly because the same engine can grow into this version).
- Related follow-ups: `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md`. §18 (mutation testing) moved into this ticket on 2026-12-04; the Chromatic snapshots in the same section were dropped because they have to run in the CI/CD pipeline. §19 (the `bds-toolbar` text-formatting stories) waits on the `aria-pressed` forwarding from phase 1.
