# EOA-22368 — bds-text-editor v3, phase 1: WhatsApp formatting

**Ticket:** [EOA-22368](https://telesign.atlassian.net/browse/EOA-22368) (Jira story, description written 2026-12-04 with the phase 1 scope only; the summary still says "v3")
**Status:** Implementation done 2026-12-11, pending the pull request (target `develop`). Plan: `ai-work/plans/EOA-22368-bds-text-editor-v3-phase-1.md` (done). Design validated, spike concluded and ADR 0026 accepted (2026-12-04).
**Goal:** Add a WhatsApp composer to `bds-text-editor`: a `format` prop with a `whatsapp` value, formatting tools that write WhatsApp markers, and the `bds-button` state forwarding the tools need. Plain text stays the default.
**Remaining work:** phases 2 and 3 (rich HTML output, structure and media) are in `ai-work/tickets/TBD-bds-text-editor-v3-phases-2-3.md`.

**Design:** `ai-work/sessions/2026-12-04-bds-text-editor-v3-design.md`. **Research:** `ai-work/research/2026-12-04-bds-text-editor-v3-spike.md` (use cases, tool inventory, icons, estimates).

## Jira fields

- **Summary:** Implement Text Editor v3 phase 1: WhatsApp formatting
- **Type:** Story, under the v3 epic (one story per phase)
- **Links:** follows the v2 ticket (`EOA-21589-bds-text-editor-v2.md`)

## Scope

One component, `bds-text-editor`, with a new `format` prop: `text` (default, today's behaviour) | `whatsapp` in this phase. New tools are internal add-on modules; Emoji, Link and Fields stay in the component as core tools (decided 2026-12-09). There is no public plugin API.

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

## Acceptance Criteria

- [x] Plain-text consumers from v1 and v2 see no change, and the `text`-mode bundle grows only by the format mechanism and the add-on contract.
- [ ] The existing specs pass unchanged, and the Emoji, Link and Fields code is not moved. Not ticked: the refactor was dropped (T7), and no single check backs "unchanged" for every spec.
- [x] `whatsapp` output round-trips: `serialize(parse(x))` keeps the text, and unpaired markers stay literal.
- [x] ADR 0026 is accepted before phase 1 (2026-12-04).
- [x] Toolbar buttons show the formatting active at the cursor, to both sighted and screen-reader users (`aria-pressed` on the inner button, plus the editor's pressed look).
- [ ] Every tool works in Chromium, WebKit and Firefox and through the React and Vue wrappers, in all four brand themes. Not ticked: Firefox and WebKit were not run through the wrappers or in the final QA pass; the four themes were checked in Chromium.
- [x] Coverage of at least 80%, then a mutation score of at least 90% per unit, on the new units and on the helper units listed in the follow-ups draft §18 (component files excluded, 2026-12-09).
- [ ] The editor's pressed look and rich-content styles are reviewed in Storybook before the pull request (no Figma designs).

## Dependencies

- v2 merged. Bitbucket pull request 227 (`feat/EOA-21589-bds-text-editor-v2`, targeting `develop`) was still open on 2026-12-04.
- ADRs 0020 to 0023, accepted on 2026-12-04. ADR 0026 (`format`, the WhatsApp value, on/off tools; accepted 2026-12-04, amends 0021, 0022 and 0023).
- No Figma designs will be requested: behaviour follows CKEditor 4 and 5 and the WAI-ARIA APG toolbar example; visuals come from existing Boreal components.

## Notes

- Related follow-ups: `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md`. §18 (mutation testing) moved into this ticket on 2026-12-04; the Chromatic snapshots in the same section were dropped because they have to run in the CI/CD pipeline. §19 (the `bds-toolbar` text-formatting stories) was unblocked by the `aria-pressed` forwarding and is still open. §20 to §26 were found during this phase.
- Results, decisions taken during the work and the failure-mode catalog rows are recorded in the plan and in `ai-work/testing/failure-modes/bds-text-editor.md` (FM-TE-65 to FM-TE-86).
