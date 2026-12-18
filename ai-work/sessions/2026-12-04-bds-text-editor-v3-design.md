---
ticket: TBD
component: bds-text-editor
status: validated
---

# bds-text-editor v3 — validated design

Sections 1 to 4 were reviewed and confirmed by the user on 2026-12-04, as were the phase re-cut and the icon decisions. Evidence, options and measurements are in `ai-work/research/2026-12-04-bds-text-editor-v3-spike.md` (findings F1 to F9). Ticket drafts: `ai-work/tickets/EOA-22368-bds-text-editor-v3-phase-1.md` and `ai-work/tickets/TBD-bds-text-editor-v3-phases-2-3.md`. The v1 design is `ai-work/sessions/2026-11-13-bds-text-editor-design.md`. Mock-ups for review: Part 8 of https://claude.ai/artifact/1DgCn7PhGQZvTyixsViR6p.

## Decisions

| Topic | Decision |
|---|---|
| Component | One `bds-text-editor`. The HTML editor is an opt-in mode, not a separate tag; plain text stays the default. |
| Modes | `format`: `text` (default) \| `whatsapp` \| `html`. WhatsApp is in v3 as the third mode. |
| Structure | Internal tool modules (option A). Rejected: a separate `bds-rich-text-editor` (B) and tools as public custom elements (C). |
| Plugins | Internal only. No public plugin API; ProseMirror stays private (ADRs 0020, 0023). The contract can open later without a breaking change. |
| Refactor | Dropped on 2026-12-09 (user). Emoji, Link and Fields stay in the component as core tools; new tools are add-on modules behind the internal contract. Reason: verifying the move needed a Stryker run of several hours on the component. Link is reconsidered in phase 3. (Was: move the three tools into tool modules as the first task, with Stryker before and after.) |
| Styling output | Read inline styles and classes; write inline styles. Class output only when an in-product use case asks for it; one output setting per styling tool keeps that open. |
| New components | None. Every tool is built from ProseMirror commands and existing Boreal components, including the colour panel parts (Part 3). |
| Designs | No Figma designs will be requested. Behaviour follows CKEditor 4 and 5 and the WAI-ARIA APG toolbar example; visuals come from existing Boreal components; review happens in Storybook and on the design page. |
| Toggle state | `bds-button` forwards `aria-pressed` live from its host to the inner button; the pressed look is editor-local. No `pressed` prop (no design for one). |
| Icons | Every missing glyph has a fallback (Part 3). Request Strikethrough, Numbered list and Clear formatting from the icon designer. |
| Scope cuts | Find, Replace, Maximize and Blockquote dropped. Unlink, Indent and Outdent become menu items, not buttons. |

## Part 1 — Tool modules and file layout

**Amended 2026-12-09:** in phase 1 only the new tools use the contract below. Emoji, Link and Fields stay inline as core tools, and the target of about 600 lines is dropped. The layout describes where tools go when they are added or next changed.

- A tool implements one internal contract: `id`, the `formats` it is allowed in, its `schema` contribution (nodes, marks), `plugins` (shortcuts, paste and input rules), `isActive` (drives `aria-pressed`), `isEnabled`, and `render`.
- Tools with their own UI keep popover state in their own controller and request a re-render, instead of adding `@State()` to the component.
- The component keeps props, form association, validation, lifecycle, label, helper text, counter and toolbar layout. It builds the schema and plugins from the active tools only.
- `text` and `whatsapp` tools stay in the main chunk; the `html` mode and its tools load with `import()` on first use (ADR 0026; the WhatsApp marks are too small to justify a loading state).
- Layout under `bds-text-editor/`: `bds-text-editor.tsx` (target under about 600 lines, from 1,369), `tools/` (registry, contract, toolbar state, shared render, one folder per tool with its specs), `formats/` (`text`, `whatsapp`, `html`), `helpers/` unchanged in phase 1. Full tree in the research doc.

## Part 2 — Modes and value

`value` is always a string. Each mode is a `formats/` module with `parse` and `serialize`.

| | `text` | `whatsapp` | `html` |
|---|---|---|---|
| Value | Plain text (ADR 0021) | Plain text with `*` `_` `~` and code markers | HTML string |
| Reading | As today | Paired markers become marks; an unpaired marker stays literal | `DOMParser.fromSchema`; markup of tools not enabled is dropped |
| Fields | Token | Token | Token inside the HTML |
| Counting | As today | Includes the markers | Visible text and fields, no tags |
| Paste | Plain text | Keeps the mode's marks, the rest as text | `dompurify` (`transformPastedHTML`), then the schema |

- HTML is normalised on load without firing `bdsChange`. The docs state this as the main migration risk.
- Source view (`html` only) swaps the editable area for a plain text area and parses back through the same cleaning path.
- Changing `format` at runtime rebuilds the schema and re-parses `value`. Documented as set once.

## Part 3 — Toolbar

- `toolbar` keeps its syntax. Ids not allowed in the current mode are ignored with a warning.
- Built from `bds-toolbar`, `bds-button-group`, `bds-divider`, `bds-dropdown` + `bds-list-menu` (Format, Lists, Font, Size; showing the current value, blank when mixed) and `bds-popover` with the colour picker parts.
- On/off state (decided 2026-12-04, option C): `bds-button` forwards `aria-pressed` from its host to the inner `<button>` and keeps following it (a `MutationObserver` on the host attribute; the attribute is then removed from the host, where it would be invalid on an element with no role). The existing `inheritAttributes` helper, used by `bds-card`, reads once at load, so it is not enough on its own. No new prop and no visual variant in `bds-button`; the pressed look is editor-local styling on the inner button (`.bds-text-editor__toolbar .bds-button[aria-pressed='true']`; the host no longer carries the attribute), reusing an existing selected-state token pair, reviewed in Storybook. Today `bds-button` forwards no host `aria-*` attribute; the published "Text formatting toolbar" story shows the result (unnamed buttons, no state; F9). A `pressed` prop was rejected because design has not added a pressed variant to `bds-button`; if design adds one later, the editor-local look is swapped for it with no API change.
- Toolbar state is computed once per transaction and rendered once.
- Long toolbars use the existing `bds-toolbar` `wrap` prop (two rows, as CKEditor). An overflow "More" menu is deferred.
- Each tool brings its shortcuts, shown in its tooltip. The one-tab-stop, arrow-key, `Alt+F10` and `Escape` model is unchanged.
- Colour tools compose `bds-color-controls` and `bds-color-format` (the panel parts of `bds-color-picker`) in their own popover, with the CKEditor 4 palette as swatches and a "Remove colour" button. Checked 2026-12-04 (research F10); alpha handling and the "Suggested colors" label are decided in the phase 2 plan.

**Icons.** 17 needed glyphs exist (list in the research doc, F8). The missing ones:

| Missing glyph | Phase | Handling |
|---|---|---|
| Strikethrough | 1 | Text button, the letter "S" struck through, until the glyph arrives |
| Redo | 3 | `arrow-undo` mirrored with CSS |
| Background colour | 2 | `text` glyph on a CSS colour swatch showing the current colour |
| Unlink | 3 | "Remove link" inside the link popover |
| Numbered list, Indent, Outdent | 3 | Items of a Lists menu button (`point-list` icon); Tab and Shift+Tab indent inside lists |
| Clear formatting | 2 | Last item of the Format menu |
| Blockquote | — | Dropped |

## Part 4 — Errors, security and testing

- **Three cleaning layers** on every untrusted path (`value`, paste, Source view):
  1. `dompurify` with its defaults: removes scripts, `on*` handlers and `javascript:` URLs.
  2. The document model: drops every tag and attribute no enabled tool declares.
  3. Value validation in each styling tool's read rule (colours, size pattern, configured fonts), because `dompurify` keeps `style` attributes without checking the CSS inside.
- Link allows `http`, `https`, `mailto` and `tel`; images need `https`. Output comes only from tool write rules.
- The docs state that the editor is not a security boundary: values must be cleaned again on the server before display.
- **Loading the `html` chunk:** the editor shows a loading state; on failure, an error text (new `labels` key) and read-only state. It never serialises an empty document over `value`. A failed dynamic import does not recover without a reload (v2 finding).
- Over-limit content from Source view is kept and reported as `tooLong` (ADR 0022).
- Whether to log a developer warning listing what `dompurify` removed is decided during planning.
- **Tests:**
  - pure specs per tool next to each module (schema, commands, `isActive`, output per mode)
  - round-trip specs per mode (`serialize(parse(x))`, WhatsApp marker edge cases, an HTML corpus of attack payloads, real CKEditor 4 content once a sample exists)
  - component specs for orchestration only; the existing specs pass unchanged
  - coverage, then Stryker at 90% or more per unit on the helper and new units; component files excluded (2026-12-09)
  - failure-modes catalog rows
  - browser QA in Chromium, WebKit and Firefox (selection, IME, paste from Word and Google Docs, `aria-pressed` with screen readers)
  - React and Vue parity through the pack apps
  - a bundle check that the `text`-mode chunk grows only by the format mechanism and the add-on contract

## Delivery

| Phase | Effort (estimate) | Scope |
|---|---|---|
| 1 | about 1 week | Add-on tool contract (core tools unchanged); mode mechanism; `aria-pressed` forwarding in `bds-button`; `whatsapp` mode with Bold, Italic, Strikethrough, Code. Replaces the two WhatsApp screens. |
| 2 | about 2 weeks | `html` mode with cleaning; B/I/U/S; Format menu with headings and Clear formatting; Font, Size, Text and Background colour; Alignment; Horizontal line; Source view; fields inside rich content. |
| 3 | about 2 weeks | Image; Table; Lists menu; link as anchor with "Remove link"; Undo and Redo buttons. |

Phase 4 (Find, Replace, Maximize) was dropped. Maximize appears in two of the three HTML screens, so product can ask for it back. No phase replaces a whole HTML screen until Image and Table exist.

Phase 1 results, decisions taken during the work and the follow-ups are recorded in `ai-work/plans/EOA-22368-bds-text-editor-v3-phase-1.md`.

## Phase 1 decisions (confirmed 2026-12-04)

Recorded in ADR 0026 (`ai-docs/decisions/0026-text-editor-output-formats-and-whatsapp-value.md`), accepted by the user on 2026-12-04. It amends ADRs 0021, 0022 and 0023, which now point to it. Rows 9 and 10 are not in the ADR: the pressed look stays a Storybook review item, and the Jira epic and stories wait for the user's confirmation.

| # | Topic | Proposal |
|---|---|---|
| 1 | Markers and the limit | Markers count: the count is the serialised value plus field weights. Applying formatting can be refused when its markers do not fit. |
| 2 | `</>` | Inline code, not a monospace block. The exact marker is checked against WhatsApp's help page when the plan is written. |
| 3 | What WhatsApp cannot express | The serialiser moves boundary whitespace outside the markers and closes and reopens formatting at each line break; nesting order bold, italic, strikethrough; code excludes the other marks. Mid-word formatting is written as is and may not render (accepted). |
| 4 | Typed markers | Stay literal in phase 1 (no input rules). Paired markers become formatting only through `value` and paste. |
| 5 | Default toolbar | Unchanged for `text`; `'emoji,link,|,bold,italic,strikethrough,code'` for `whatsapp` when `toolbar` is not set. New ids `bold`, `italic`, `strikethrough`, `code`. |
| 6 | Shortcuts | `Mod+B`, `Mod+I`, `Mod+Shift+X`, `Mod+E`, shown in tooltips. |
| 7 | Loading | `whatsapp` tools in the main chunk; only `html` is lazy. |
| 8 | Decision record | ADR 0026 before phase 1 (it was listed for phase 2); the HTML contract is an amendment before phase 2. |
| 9 | Pressed look | A light selected tint, reviewed in Storybook. |
| 10 | Branch and Jira | Branch phase 1 off `feat/EOA-21589-bds-text-editor-v2` and rebase after pull request 227 merges. One v3 epic with a story per phase; one implementation plan per phase, each written when its phase is about to start. |

## Phase 2: HTML tools and contract without a sample (decided 2026-12-04)

- **Tools:** decided by us, not product: everything used in two or three of the three HTML screens, minus the cuts (the phase 2 and 3 lists above). Rejected: only the tools in all three screens (drops strikethrough, alignment, lists and links), every tool in any screen (brings back the cuts), CKEditor 4's standard preset (ignores the screens).
- **Contract evidence,** in order:
  1. Copy a live value: open one of the three screens and run `CKEDITOR.instances[<name>].getData()` in the browser console (use case `4837:2533` shows the app exposes a CKEditor 4 instance).
  2. Otherwise build a sample: CKEditor 4 from a CDN configured with each screen's toolbar, content authored with every tool, the output saved as a corpus.
  3. Otherwise mirror CKEditor 4's default output by reasoning (the current assumption).
- The corpus feeds the phase 2 round-trip specs either way. The HTML contract becomes an amendment to ADR 0026 before phase 2.
- **Branch:** Source view needs `bds-textarea`, which is on `develop` (EOA-21591) but not on the v2 branch, so phase 2 branches after the v2 rebase onto `develop`.

## Phase 3 dependencies and decisions (proposed 2026-12-04)

- **Depends on:** phase 2 merged (`html` mode, cleaning, rich-content styles, the HTML amendment); `prosemirror-schema-list` and `prosemirror-tables`, versions fetched again when the plan is written.
- **Image:** a URL plus an optional app-supplied upload hook shaped like `linkTransform` (could use `bds-file-picker`); `https` only; embedded `data:` images from Word or Google Docs paste are dropped, because many email clients block them.
- **Table:** insert, add and remove rows and columns, header row. Merged cells and column resizing deferred.
- **Link as anchor:** a display-text field and "Remove link"; no `target` attribute (DOMPurify strips it by default; email does not need it). Allowing a new tab later means allowing `target` with `rel="noopener"`.
- **Not dependencies:** icons (every missing glyph has a fallback).

## Still open (for the plan)

- **Spike checks: done (research F10).** Lazy JSX modules work in `dist` and `dist-custom-elements`; `prosemirror-schema-list` 1.6.1, `-inputrules` 1.7.0 and `-tables` 1.8.5 fit the installed versions and add about 15 kB gzipped, all lazy; React and Vue wrappers are a phase 1 QA item.
- **Phase 2 plan:** whether the colour tools hide alpha (a prop on the panel parts) or ignore it and write hex; a prop to localise "Suggested colors".
- **Before phase 1:** ADR 0026 accepted (2026-12-04). Still to do: create the epic and the phase 1 story in Jira (after the user confirms).
- **Before phase 2:** the HTML amendment to ADR 0026, backed by a copied live value or a generated CKEditor 4 corpus (above).
- **WhatsApp inline-code marker:** check the exact characters against WhatsApp's help page.
- **Source view:** a plain text area (assumed) or a code editor with highlighting.
- **Review items without designs:** the editor-local pressed look, rich-content styles inside the editor, the Image and Table forms.
- **Icon request** to the icon designer: Strikethrough, Numbered list, Clear formatting.
- **Docs fix outside the editor:** correct the two `bds-toolbar` text-formatting stories once `bds-button` forwards `aria-pressed`; logged as follow-ups draft §19.
- The unidentified block tool in Figma node `4838:2557`.
