---
ticket: EOA-22749
component: bds-text-editor
status: done
created: 2026-12-11
---

# bds-text-editor v3 phase 2 (HTML format and text styling) Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use executing-plans to implement this plan task-by-task.

**Goal:** Add `format="html"` to `bds-text-editor`: a cleaned HTML value, lazy-loaded, with Bold, Italic, Underline, Strikethrough (Code allowed), the Format menu with Clear formatting, Font, Size, Text and Background colour, Alignment, Horizontal line, Source view and fields in rich content.

**Ticket brief:** [`ai-work/tickets/EOA-22749-bds-text-editor-v3-phase-2.md`](../tickets/EOA-22749-bds-text-editor-v3-phase-2.md) · Overview: [`TBD-bds-text-editor-v3-phases-2-3.md`](../tickets/TBD-bds-text-editor-v3-phases-2-3.md) · Previous phase: [`EOA-22368-bds-text-editor-v3-phase-1.md`](./EOA-22368-bds-text-editor-v3-phase-1.md)

**Design:** [`ai-work/sessions/2026-12-11-bds-text-editor-v3-phase-2-design.md`](../sessions/2026-12-11-bds-text-editor-v3-phase-2-design.md) · Earlier design: [`2026-12-04-bds-text-editor-v3-design.md`](../sessions/2026-12-04-bds-text-editor-v3-design.md) · Design page: https://claude.ai/artifact/1DgCn7PhGQZvTyixsViR6p (Part 8)

**Decisions:** ADR 0026, amendment "HTML format (phase 2)" (accepted 2026-12-11) — the contract for allowed markup, cleaning, value, counting, toolbar ids and Source view. Also ADR 0020 to 0023, 0014 and 0025 — `ai-docs/decisions/`.

**Architecture:**

- **Lazy format module.** `FORMAT_MODULES` is a synchronous record today (`formats/index.ts`), and the component calls `formatModule.parse` synchronously in about ten places (mount, value watch, `measure`, `applyFormat`, plugins). `html` keeps that synchronous contract once loaded: an async loader (`loadFormatModule`) imports `formats/html/` and DOMPurify, then the component builds the editor. `text` and `whatsapp` stay synchronous and in the main chunk.
- **Schema from enabled tools.** The `html` module is a factory: `createHtmlFormat(tools)` builds the schema, the DOMPurify allow-list and the style checks from the enabled tool ids, memoised per tool set. Changing `toolbar` in `html` rebuilds it and re-parses `value`, as `format` changes do.
- **Cleaning.** DOMPurify (through the shared sanitizer, extended for a per-call config and a synchronous call after loading) → ProseMirror schema → per-tool style value checks. Every path in uses one `clean(html)` function: `value`, paste, leaving Source view.
- **Tools.** New tools are add-ons on the phase 1 contract (`tools/types.ts`): mark tools (Underline, plus the four phase 1 marks gaining `html`), block tools (Format menu, alignment, horizontal line), style tools (Font, Size, colours) and Source view. Emoji, Link and Fields stay core tools.

**Tech Stack:** As phase 1. ProseMirror packages already installed (`prosemirror-model`, `-state`, `-view`, `-commands`, `-history`, `-keymap`); `DOMParser`/`DOMSerializer` from `prosemirror-model` for HTML. `dompurify` (already a dependency). No new dependency (dependency rule, 2026-12-11). Fetch current API docs with Context7 before writing ProseMirror or DOMPurify code.

**Branch:** `feat/EOA-22749-bds-text-editor-v3-phase-2`, created from `feat/EOA-22368-bds-text-editor-v3-phase-1` because phase 1 is not merged yet; rebased onto `develop` once phase 1 merges. Target: `develop`. Confirm in T1.

**Commit ticket:** `EOA-22749`; the user confirms every message before each commit.

**Working rules:** as phase 1: `eval "$(fnm env --shell bash)" && fnm use`, Context7 before library code, no inline comments, no `any`, tokens only, `src/index.html` never committed (QA scenarios appended as visible `.section` blocks and kept), no ticket IDs in tests, no version labels in consumer text, commits only after the user confirms the message, no `Co-Authored-By`. Memory pressure: one heavy command at a time, Jest/Stencil with `--max-workers=2`, Stryker with `concurrency: 2`.

**Spec invariant:** `text` and `whatsapp` behaviour does not change; their existing specs pass with no assertion change.

**JSDoc gate:** every task that declares a `@Prop`, `@Event` or `@Method` keeps JSDoc to 1–2 consumer-facing sentences, per `ai-docs/guidelines/jsdoc-template.md`. No JSDoc in type or interface files.

**Design gate (no Figma):** no Figma designs exist or will be requested for v3. Styling tasks replace the Figma pull with a **reference pass** over existing Boreal components and get approved in Storybook.

**Modern Web Guidance Gate:** applied 2026-12-11. One new entry, "sanitize untrusted html" (`sanitize-untrusted-html`): DOMPurify only, the native Sanitizer API exceeds the floor. Reused entries: "toggle button pressed state", "focus visible ring", "forced colors mode styles". Searched "paste html clipboard": no paste guide (only `copy-button`), as the existing "paste plain text clipboard" entry recorded.

**Phase 3:** not part of this plan.

---

## Files to create / modify

All component paths are under `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/` unless stated.

| File | Notes |
| --- | --- |
| `formats/html/index.ts` | New — `createHtmlFormat(tools)`: schema, parse, serialize, count, clean |
| `formats/html/schema.ts` | New — node and mark specs per tool id |
| `formats/html/clean.ts` | New — allow-list builder and `clean(html)` |
| `formats/html/style-values.ts` | New — font, size and colour value checks and normalisation |
| `formats/html/lists.ts` | New — CKEditor 4 default font list, size list and 24 colour swatches |
| `formats/index.ts` | Modify — `html` entry and async `loadFormatModule` |
| `helpers/plugins/html-paste.ts` | New — HTML paste through `clean` and the limit |
| `helpers/plugins/index.ts` | Modify — pick the paste plugin per format |
| `tools/marks/marks.ts`, `tools/registry.ts` | Modify — Underline; mark tools allowed in `html` |
| `tools/blocks/format-menu.tsx` | New — Paragraph, Heading 1 to 3, Clear formatting |
| `tools/blocks/alignment.tsx`, `tools/blocks/horizontal-rule.tsx` | New |
| `tools/styles/font-menu.tsx`, `tools/styles/size-menu.tsx` | New |
| `tools/styles/colour-tool.tsx` | New — Text colour and Background colour popovers |
| `tools/source/source-view.tsx` | New — `bds-textarea` toggle |
| `types/enum.ts`, `types/types.ts`, `types/ITextEditor.ts` | Modify — `HTML` format, new tool ids, labels |
| `utils/constants.ts` | Modify — `html` default toolbar, new labels |
| `bds-text-editor.tsx`, `bds-text-editor.scss` | Modify — async format load, rich-content styles |
| `__test__/fixtures/ckeditor4/*.html` | New — corpus generated with CKEditor 4 |
| `__test__/fixtures/attacks.ts` | New — attack payload corpus |
| `src/utils/dom/sanitizer/html/dompurify.ts`, `src/types/sanitizer.ts` | Modify — per-call config, synchronous call after load; T26 also changes `sanitize` |
| `feedback/bds-toast/utils/__test__/ToastService.spec.ts` | Modify (T26) — DOMPurify spied as supported |
| `forms/bds-color-picker/bds-color-controls/bds-color-controls.tsx` | Modify — hide alpha, suggested-colours label |
| `forms/bds-color-picker/bds-color-format/bds-color-format.tsx` | Modify — hide alpha |
| `apps/boreal-docs/src/stories/forms/bds-text-editor/*` | Modify — HTML format story and MDX |
| `packages/boreal-web-components/src/index.html` | Playground scenarios (never committed) |

---

## Progress

**Jira subtasks (option B, created 2026-12-11):**

| # | Key | Summary | Plan tasks |
|---|---|---|---|
| 01 | EOA-22750 | 01-Initial Review | T1, T2 |
| 02 | EOA-22751 | 02-HTML value and cleaning | T3, T4, T5 |
| 03 | EOA-22752 | 03-Add the html format | T6, T7 |
| 04 | EOA-22753 | 04-Text formatting tools | T8, T9, T10 |
| 05 | EOA-22754 | 05-Font, size and colour tools | T11, T12, T13 |
| 06 | EOA-22755 | 06-Source view, fields and rich-content styles | T14, T15, T16 |
| 07 | EOA-22756 | 07-Unit and mutation tests | T17, T18, T19 |
| 08 | EOA-22757 | 08-Documentation | T20, T21 |
| 09 | EOA-22758 | 09-Manual QA | T22 |
| 10 | EOA-22759 | 10-Check for the Definition of Done | T23, T24, T25 |

| Task | Jira subtask | Status |
|---|---|---|
| T1 Branch and baseline | 01 | done |
| T2 CKEditor 4 corpus | 01 | done |
| T3 Shared sanitizer: per-call config and synchronous use | 02 | done |
| T4 HTML schema, parse, serialize and count | 02 | done |
| T5 Cleaning: allow-list and style value checks | 02 | done |
| T6 `html` format: lazy loading, prop and default toolbar | 03 | done |
| T7 HTML paste | 03 | done |
| T8 Mark tools in `html` and Underline | 04 | done |
| T9 Format menu and Clear formatting | 04 | done |
| T10 Alignment and Horizontal line | 04 | done |
| T11 Font and Size menus | 05 | done (`e19c008e`, `3612e321`) |
| T12 Colour picker parts: hide alpha, suggested-colours label | 05 | done (`2d5dbec3`) |
| T13 Text colour and Background colour tools | 05 | done (`b93e8b69`) |
| T14 Source view | 06 | done (`54ce408e`) |
| T15 Fields in rich content | 06 | done (`4516379d`) |
| T16 Rich-content and tool styles | 06 | done (`3a1bc984`) |
| T17 Colour picker unit tests | 07 | done (`5e7ffad8`) |
| T18 Editor unit tests for phase 2 | 07 | done (`876b3c03`) |
| T19 Pure specs: HTML format, cleaning, corpus | 07 | done (slice A `95501968`, slice B committed below; 62 suites, 5,674 tests) |
| T20 JSDoc audit | 08 | done (commit below; every member at or under 120 characters, longest `linkTransform` 110) |
| T21 Stories and MDX | 08 | done (`53a6ad60`) |
| T22 QA: browsers, screen readers, React and Vue, themes | 09 | done (2026-12-17; VoiceOver and NVDA checklist is for the user) |
| T23 Bundle check | 10 | done (accepted, see T53) |
| T24 Failure-modes catalog | 10 | done |
| T25 Wrap-up | 10 | done (2026-12-17) |
| T26 Harden `bds-toast` custom-content sanitising (follow-up, no subtask yet) | — | re-scoped to its own ticket (draft) |
| T27 Centralise node and block names (follow-up, user-approved exception to the scope rule) | 04 | done |
| T28 One descriptor table for the html marks (follow-up, from the T27 review) | 04 | done |
| T29 Small duplication fixes: validation timing compare, alignment values, heading tags (follow-up, from the T27 review) | 04 | done (`e91e2ee0`; alignment item done in T10) |
| T30 Popover tool mechanism and tool descriptors (prerequisite of T13, from the bds-text-editor.tsx review) | 05 | done (`7bc9743f`) |
| T31 Alignment keyboard shortcuts (follow-up, from the T10 review) | 04 | done (`e07d9c45`) |
| T32 One button renderer for the mark, alignment and line tools (follow-up, from the T10 review) | 04 | done (`105c12e7`) |
| T33 Narrow toolbar: overflow is clipped and unreachable (follow-up, from the T11 review) | 04 | done (`3612e321`, wraps between groups) |
| T34 Font and Size trigger for a selection across blocks with different rendered sizes (follow-up, from the T11 review) | 04 | done (`5efb9e40`; docs in `90b4941a`) |
| T35 Pressed toolbar button loses its hover tint while focused (follow-up, from the T11 review) | 04 | done (`11542d19`) |
| T36 Value menus: reopened list keeps its scroll position, End key leaves the open list (follow-up, from the T11 review) | 04 | done (`c69ddb6a`) |
| T37 WebKit pass (T37a) and final React and Vue smoke run (T37b) (follow-up) | 04 | done |
| T38 Toolbar tab stop stays on a previously focused tool when the tool set changes (follow-up, from the T11 review) | 04 | done (`e06e0b6d`) |
| T39 `toolbarSnapshot` changes during `componentDidLoad()` (Stencil dev warning, follow-up, from the T38 review) | 04 | done (`26302148`) |
| T40 Background colour glyph clip depends on the icon font drawing (follow-up, from the T13 review) | 05 | done |
| T41 Dragging a chip turns it into token text, and dropped HTML skips cleaning (follow-up, from the T15 review) | 06 | done (`7459ae4e`) |
| T42 Colour, font and size controls show default for a chip-only selection (follow-up, from the T15 review) | 06 | done (`7c63ffa1`) |
| T43 Toolbar icon contrast under 3:1 in three themes (follow-up, from the T16 review) | 06 | done (accepted as-is, matches Figma) |
| T44 Toolbar overflows by 1px at 300px (follow-up, from the T16 QA) | 06 | done (`8e87346b`) |
| T45 Arrow keys do not select a horizontal line (follow-up, from the T16 QA, to confirm) | 06 | done (not reproduced) |
| T46 Decide four pending failure-mode rows from the T18 specs (follow-up) | 07 | done (`90b4941a`) |
| T47 Toolbar stays enabled after a failed html load (follow-up, from T22) | 07 | done (`de834a0c`) |
| T48 Decide the retry after a failed html load (follow-up, from T22) | 07 | done (`90b4941a`) |
| T49 `BdsColorFormat` requires `hsva` in the wrapper types (follow-up, from T22) | 07 | done (`90b4941a`) |
| T50 Published wrapper types fail with `skipLibCheck: false` (follow-up, from T22) | 07 | re-scoped to its own ticket (draft) |
| T51 External drop in the text and whatsapp formats skips field matching and the limit cut (follow-up, from T41) | 05 | gap accepted and documented; fix re-scoped to its own ticket (draft) |
| T52 Table cells run together when html is dropped or pasted (follow-up, from T41, to confirm) | 05 | done |
| T53 Load the html tools lazily so text and whatsapp users do not download them (follow-up, from T23, low priority, only if a measured problem appears) | 10 | dropped (user, 2026-12-17) |


## Reuse rule (decision 2026-12-15)

Follows `ai-docs/guidelines/development-standards.md` §3.4. In this plan: T27 centralised the node and block names, T28 gives the html marks one descriptor table, T11 extracts the value menu before Font and Size, and T30 extracts the popover tool mechanism and the tool descriptors before T13. Each task's utility discovery names the shared pieces it reuses or extracts first.

---

### Task 1: Branch and baseline

**Status:** done
**Executor:** main thread
**Files:** none

**Acceptance criteria:**

- The user confirms the branch base (phase 1 branch, or `develop` if phase 1 merged meanwhile) before the branch is created.
- Baseline recorded in this plan: `stencil test --spec` for the editor suites (count and pass), editor bundle sizes from a production build (main chunk and the `bds-text-editor` entry), to compare in T23.
- No new package is added; confirm in `package.json` that `dompurify` is a runtime dependency of `boreal-web-components`.

**Manual test _(required — not waiveable)_:** Run the editor spec suites; pass: all green, numbers recorded.

**Commit:** none (no code).

**Baseline (2026-12-11, branch `feat/EOA-22749-bds-text-editor-v3-phase-2` at `75b11354`, created from the phase 1 branch; `develop` is an ancestor, phase 1 not merged):**

- Specs: `stencil test --spec -- src/components/forms/bds-text-editor` → 38 suites, 3,668 tests, all passed.
- `dompurify` `^3.4.17` is in `dependencies` of `boreal-web-components` (runtime).
- Production build (`dist/esm`, gzip -9):

| Chunk | Raw bytes | Gzip bytes |
|---|---|---|
| `bds-text-editor.entry.js` | 664,008 | 155,927 |
| Entry plus its 15 static imports (concatenated) | 837,007 | 196,624 |
| `purify.es-*.js` (DOMPurify, lazy, not loaded by the editor today) | 84,166 | 22,358 |

The editor entry already imports `sanitizerFactory-*.js` (823 bytes, shared with `bds-card`); its `import()` stays lazy.

---

### Task 2: CKEditor 4 corpus

**Status:** done
**Executor:** main thread
**Files:**

- `__test__/fixtures/ckeditor4/*.html` (create, one file per case)

**Acceptance criteria:**

- A throwaway page in the session scratchpad (never committed, no dependency added) loads CKEditor 4 from its CDN. Fetch the latest open-source CKEditor 4 version from the npm registry (`ckeditor4`) and the toolbar config API from Context7 or the official docs first.
- The page is configured three times, with the toolbars of the Figma use cases `4838:2542`, `4838:2557` and `4838:2560` (tool lists in `ai-work/research/2026-12-04-bds-text-editor-v3-spike.md`, F1 table).
- For each configuration, every phase 2 tool is applied (bold, italic, underline, strike, each heading, paragraph, font, size, text and background colour, the four alignments, horizontal line, Remove Format, a field-like token `{{1}}` inside formatting), and `getData()` is saved as a fixture. Also save a mixed real-looking document per screen (a header and a footer).
- The progress note records the exact legacy shapes found (for example `&nbsp;`, size units, how alignment, colour and font are written, `font` tags or `span` styles), which T4, T5 and T11 use instead of assumptions. The Font and Size default lists and the 24 default colours are read from the same CKEditor 4 build and recorded for `formats/html/lists.ts`.
- If the user later supplies a real `getData()` value, it is added as one more fixture.

**Manual test _(required — not waiveable)_:** Open the scratchpad page, apply one tool per screen configuration and compare the saved fixture to `getData()` in the console. Pass: identical strings.

**Commit:**

```bash
git commit -m "test(web-components): EOA-22749 add ckeditor 4 html fixtures for bds-text-editor"
```

**Progress note (2026-12-11):**

- CKEditor 4.22.1 (Full, CDN), the last open-source release: 4.24.0 and later carry a commercial licence. Harness and driver in the session scratchpad (`ck4/index.html`, `ck4/run.cjs`, `ck4/verify-clicks.cjs`); nothing committed besides the fixtures.
- 76 fixtures generated, 28 kept in `__test__/fixtures/ckeditor4/` (user decision 2026-12-11): the 26 `header-footer--*` cases (every phase 2 tool) plus `text-block--legacy-input` and `full-editor--legacy-input`; the other 48 were identical to the `header-footer` ones. Named `<screen>--<case>.html`. Screens: `text-block` (`4838:2542`, no Strike or Remove Format), `full-editor` (`4838:2557`), `header-footer` (`4838:2560`). Tools were applied through the same commands and styles the toolbar buttons use; a click check (Bold, Strike, Underline, Align centre) gave identical strings. Every fixture is stable: `setData(getData())` returns the same string. The only case that differs between screens is `legacy-input` (the Advanced Content Filter follows each toolbar).
- Shapes CKEditor 4 writes:
  - Marks: `strong`, `em`, `u`, `s`. Reading converts `b`, `i`, `strike`; `del` is dropped to its text. Without Strike in the toolbar, `s` is dropped too.
  - Alignment: `style="text-align:center|right|justify"` on `p` and headings; left writes no style. `align="center"` attributes are dropped on load.
  - Font, size, colours: one `span` per style, nested (`<span style="background-color:#f1c40f"><span style="font-size:12px">…`). Marks wrap the spans. Colours are lowercase hex; legacy `font` tags become a span with `color`, `font-family:Arial` and a keyword size (`size="4"` → `font-size:large`).
  - Blocks are separated by a blank line; `br` is written `<br />` plus a newline; `hr` is `<hr />`; an empty paragraph is `<p>&nbsp;</p>`; an empty editor gives `''`; lists are indented with tabs.
  - Entities: named (`&eacute;`, `&ntilde;`, `&euro;`, `&ldquo;`, `&copy;`, `&nbsp;`).
  - `h4`, `h5`, `div`, `blockquote` (full editor) and lists survive; margins on `p` survive as `margin-left`/`margin-right`; classes are dropped.
- Default lists (for `formats/html/lists.ts`):
  - `font_names`: Arial (`Arial, Helvetica, sans-serif`), Comic Sans MS (`Comic Sans MS, cursive`), Courier New (`Courier New, Courier, monospace`), Georgia (`Georgia, serif`), Lucida Sans Unicode (`Lucida Sans Unicode, Lucida Grande, sans-serif`), Tahoma (`Tahoma, Geneva, sans-serif`), Times New Roman (`Times New Roman, Times, serif`), Trebuchet MS (`Trebuchet MS, Helvetica, sans-serif`), Verdana (`Verdana, Geneva, sans-serif`). Written with commas and no spaces (`Georgia,serif`).
  - `fontSize_sizes`: 8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24, 26, 28, 36, 48, 72 (px).
  - `colorButton_colors` (24, 6 per row): 1ABC9C, 2ECC71, 3498DB, 9B59B6, 4E5F70, F1C40F, 16A085, 27AE60, 2980B9, 8E44AD, 2C3E50, F39C12, E67E22, E74C3C, ECF0F1, 95A5A6, DDD, FFF, D35400, C0392B, BDC3C7, 7F8C8D, 999, 000 (four are 3-digit hex). CKEditor also has "Automatic" and "More Colors".
  - `format_tags`: p, h1–h6, pre, address, div.
- Decisions taken from these findings (user, 2026-12-11; ADR 0026 amendment §7, applied to T4, T5, T11 and T13): legacy `div`, `pre`, `address`, `blockquote` and list items read as paragraphs; keyword font sizes map to the nearest list size; left alignment writes no style; one nested span per style; colours read as 3- or 6-digit hex and written as lowercase 6-digit hex; characters written as characters, not named entities.

---

### Task 3: Shared sanitizer: per-call config and synchronous use

**Status:** done
**Executor:** @frontend-subagent
**Files:**

- `src/types/sanitizer.ts` (modify)
- `src/utils/dom/sanitizer/html/dompurify.ts` (modify)
- `src/utils/dom/sanitizer/html/__test__/*` (modify or create)

**Utility discovery:** searched `src/utils/dom/sanitizer/`, `src/types/` for `dompurify`, `sanitize`, `IHtmlSanitizer`. Found `getHtmlSanitizer()` (singleton `DomPurifySanitizer`, lazy `import('dompurify')`) used only by `bds-toast` (`ToastService.ts:245`). Fit: partial. `IHtmlSanitizer.sanitize(html, options?)` declares `options` but `DomPurifySanitizer` ignores it and always uses the toast's `SANITIZER_CONFIG`; it is async only, while ProseMirror paste and parse are synchronous. Gap handling: extend the shared class, do not import DOMPurify separately in the editor.

**Integration research pass:**

- [ ] Call sites: `sanitize` is called from `ToastService.ts` only — its behaviour must not change (no `options` passed → `SANITIZER_CONFIG` as today).
- [ ] Boundary case: a synchronous call before the library has loaded → throws the existing "No HTML handler instance found" error; the editor always awaits `load()` first (T6).
- [ ] Default/empty state: `options` given → used instead of `SANITIZER_CONFIG`, not merged with it (the toast allow-list includes `bds-button` and attributes the editor must not keep).
- [ ] Reactivity: not applicable.

**Acceptance criteria:**

- `IHtmlSanitizer` gains `load(): Promise<void>` and `sanitizeSync(html, options): DocumentFragment` (a fragment, not a string, so ProseMirror's `DOMParser` reads the sanitised nodes directly and nothing is serialised and re-parsed: mutation XSS, see the `sanitize untrusted html` guideline). `sanitizeSync` fails closed: it throws if the library is not loaded or reports `isSupported === false` (DOMPurify otherwise returns its input unchanged). `sanitize(html, options?)` honours `options`.
- `bds-toast` behaviour and its specs are unchanged.
- No `any`; DOMPurify's `Config` type is used.

**Manual test:** Non-visual. Validate with the sanitizer specs and the `bds-toast` specs (`--max-workers=2`). Pass: green, toast specs unchanged.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 let the shared html sanitizer take a config and run synchronously"
```

**Progress note (2026-12-14):**

- Done: `IHtmlSanitizer` has `load()` and `sanitizeSync(html, options)`; `sanitize(html, options?)` uses the given options instead of `SANITIZER_CONFIG` (default unchanged). `sanitizeSync` returns a `DocumentFragment` (`RETURN_DOM_FRAGMENT`, no string round trip) and fails closed when DOMPurify is not loaded or not supported. New spec `src/utils/dom/sanitizer/html/__test__/dompurify.spec.ts` (11 tests). Sanitizer, `bds-toast` and `bds-card` specs: 17 suites, 144 tests, all passed. Prettier and eslint clean on the changed files. `tsc` errors exist only in `bds-tab-group.events.spec.ts` (not touched).
- Checked in real Chromium (scratch script, not committed): with the editor-style config DOMPurify returns a real `DocumentFragment` and removes `<script>`, `onclick` and the unlisted `bds-button`; calling it with the toast config in between does not leak into the next editor call (config is parsed on every call).
- Finding: in Stencil's spec environment (mock-doc) DOMPurify reports itself unsupported and returns its input unchanged, so specs cannot test what DOMPurify removes (the existing toast `customContent` spec does not either). T3's spec tests the wiring with a spy on `DOMPurify.sanitize` (`jest.mock` is not hoisted by Stencil's transformer).
- Testing decision (user, 2026-12-14): no browser specs for this component. CI covers our own logic with the sanitizer faked (the allow-list builder, schema, parse, serialize, style value checks, wiring). What DOMPurify itself removes, and the attack corpus end to end, are checked in real browsers during the QA task (T22) with a repeatable script, and the results are recorded. T5 and T19 follow this.

---

### Task 4: HTML schema, parse, serialize and count

**Status:** done
**Executor:** @frontend-subagent
**Files:**

- `formats/html/schema.ts`, `formats/html/lists.ts` (create; `lists.ts` starts with the keyword-size table and T5 adds the default lists)
- `formats/html/index.ts` (create, without `clean` yet)
- `types/enum.ts`, `helpers/schema.ts` (modify: tool ids; export `fieldSpec` and the phase 1 mark specs)

**Utility discovery:** reuse `helpers/schema.ts` (`fieldSpec`, the phase 1 marks `bold`, `italic`, `strikethrough`, `code` with their `parseDOM` rules), `helpers/serializer.ts` (token matching, longest first) and `helpers/counter.ts` (`countGraphemes`, `fieldLength`, `PARAGRAPH_BREAK_LENGTH`). Export the specs the HTML schema needs instead of redefining them.

**Acceptance criteria:**

- New tool ids in `TEXT_EDITOR_TOOL` (`TEXT_EDITOR_FORMAT.HTML = 'html'` moves to T6, where the format is wired: adding it earlier makes `format="html"` valid while no module exists, and breaks the registry specs that count one module per declared format): `underline`, `format`, `font`, `size`, `textcolor`, `backgroundcolor`, `alignleft`, `aligncenter`, `alignright`, `alignjustify`, `hr`, `source`.
- `createHtmlFormat(tools)` returns a `TextEditorFormatModule` whose schema holds only what the enabled tools declare (ADR 0026 amendment §1): `paragraph` always; `heading` (levels 1 to 3) with `format`; `horizontal_rule` with `hr`; `hard_break` always; a block `textAlign` attribute with any alignment tool; marks per tool; `font`, `size`, `textColor`, `backgroundColor` marks as `span` with one inline style each; `field` always. Memoised per tool set.
- Reading accepts the legacy shapes recorded in T2 (`b`, `i`, `strike`, `del`, `font` tags, `align` attributes, `h4` to `h6` as heading 3); writing produces only canonical shapes.
- Legacy blocks (ADR 0026 amendment §7): `div`, `pre`, `address`, `blockquote` and each list item are read as a paragraph, keeping text and inline formatting. Left alignment writes no style (`align-left` fixture round-trips to a plain `p`). Each style mark writes its own `span`, nested as in the `nested-styles` fixture. Characters are written as characters, not named entities (`&eacute;` reads as `é` and is written `é`); `&nbsp;`, `&amp;`, `&lt;` and `&gt;` stay escaped.
- `serialize` writes the HTML fragment (no `html`/`body`), `''` for an empty document, a field as its token text. `parse` turns tokens back into chips with the shared longest-first matching; tokens inside attributes or style values never become chips.
- `count` is the visible text plus field weights; markup does not count; block boundaries count as `PARAGRAPH_BREAK_LENGTH`, as in `text`.
- `text` and `whatsapp` schemas and modules unchanged.

**Manual test:** Non-visual (the format is not wired yet). Validate with a quick spec run of the new module (written in T19) or `tsc` and a scratch Jest file deleted afterwards. Pass: round trip of each T2 fixture is stable on the second pass.

**Progress note (2026-12-14):**

- Done: tool ids added; `createHtmlFormat(tools)` (memoised per schema-affecting tool set) with schema, parse, serialize and count; `helpers/schema.ts` exports `fieldSpec` and `whatsappMarks`; `lists.ts` holds the keyword-size table (CSS keywords and the legacy `size` 1 to 7, nearest list size, ties to the lower one: `small` 12, `xx-large` 28).
- Finding: ProseMirror's `DOMParser` and `<template>` work in Stencil's spec environment, so parse, round trips and chips are testable in CI without a browser.
- Round trip: all 28 fixtures are stable on the second pass (scratch spec, deleted). Legacy shapes read: `b`, `i`, `strike`, `del`, `font` tag (face, size, colour), `align` attribute, `h4` to `h6` as heading 3, `div`, `pre`, `address`, `blockquote` and list items as paragraphs.
- Canonical writing: blocks are joined without whitespace; one nested `span` per style; mark nesting order outside to inside: underline, italic, bold, strikethrough, code, background colour, text colour, size, font (matches the `nested-styles` fixture); `&nbsp;`, `&amp;`, `&lt;`, `&gt;` escaped, other characters written as is; a single empty paragraph writes `''`.
- Count: text graphemes, field weights, a line break counts 1, each boundary between blocks counts 1 (`hr` is a block, so it adds its boundary only).
- Chips: tokens in text nodes become fields, also inside marks (the field keeps the marks); tokens in attributes or style values stay as written (T5 drops invalid style values).
- Structure: `schema.ts` builds marks and nodes from ordered tables (`markEntries`, `nodeEntries`); marks are named after their tool id (`textcolor`, `backgroundcolor`, `size`, `font`); `withAlignment` adds `textAlign` to paragraph and heading only when an alignment tool is enabled. With any alignment tool all four alignments are read (T5 tightens the values).
- Temporary: `parse` reads the string through an inert `<template>`; T5 replaces this step with `clean`.
- Checks: eslint, prettier and tsc clean for the text editor; text editor specs 38 suites, 3,668 tests, all passed. Unit specs for the new module come with T19.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 add the html format schema and serializer for bds-text-editor"
```

---

### Task 5: Cleaning: allow-list and style value checks

**Status:** done
**Executor:** @frontend-subagent
**Files:**

- `formats/html/clean.ts`, `formats/html/style-values.ts`, `formats/html/lists.ts` (create)
- `formats/html/index.ts` (modify)
- `__test__/fixtures/attacks.ts` (create)

**Modern web guidance:**

- Pattern: sanitize untrusted HTML — guide `sanitize-untrusted-html` (digest entry: "sanitize untrusted html")
- Floor decision: DOMPurify only (native Sanitizer API exceeds the floor)

**Acceptance criteria:**

- The DOMPurify config is built from the enabled tools: `ALLOWED_TAGS` and `ALLOWED_ATTR` (`style` only when a style or alignment tool is enabled, plus `align` and `face`/`size`/`color` on `font` for legacy reading), `ALLOW_ARIA_ATTR: false`, `ALLOW_DATA_ATTR: false`; content of removed elements is kept as text (a pasted table becomes its text), except `script`, `style` and `template`, which are removed with their content.
- Style values are checked per property after DOMPurify: `font-family` in the font list (case- and quote-insensitive), `font-size` in the size list (units normalised as recorded in T2; keyword sizes from `font` tags map through a fixed table to the nearest list size, for example `large` → 18 px, ADR 0026 amendment §7), `color` and `background-color` normalised to lowercase 6-digit opaque hex (`rgb()`, named, 3- and 6-digit hex accepted, so `#DDD` becomes `#dddddd`; alpha dropped by compositing is not attempted — a colour with alpha below 1 keeps its RGB); `text-align` one of four values. Anything else is dropped, never kept as written. No `url(`, `expression(` or other value survives.
- `clean(html)` is the single entry point used by `value`, paste and Source view, and is synchronous after load.
- `formats/html/lists.ts` holds the CKEditor 4 default lists recorded in T2, and the keyword-size table.
- `attacks.ts` lists the attack corpus: script tags, event attributes, `javascript:` and `data:` URLs in any attribute, CSS `url()` and `expression()`, `@import`, broken and deeply nested markup, SVG and MathML payloads, mutation-XSS samples from DOMPurify's own test vectors (fetched, not recalled).

**Manual test:** Non-visual. Validate with specs (T19 extends them). Pass: every attack payload comes out stripped or normalised.

**Progress note (2026-12-14):**

- Done: `formats/html/clean.ts` (`buildPurifyConfig(tools)`, `cleanStyle`, `createHtmlCleaner(tools, sanitizer)`), `style-values.ts` (font family, size, colour and alignment normalisers), `lists.ts` (default fonts, sizes and 24 swatches, keyword sizes, basic colour names), `__test__/fixtures/attacks.ts` (102 payloads: 49 written for this plan and 53 mutation, namespace-confusion and nesting vectors taken from DOMPurify 3.4.17's own `test/fixtures/expect.mjs`, fetched not recalled). `createHtmlFormat(tools, sanitizer?)` now reads through `clean` (the temporary `<template>` read is gone) and exposes `clean` (type `TextEditorHtmlFormatModule`); the optional sanitizer argument lets specs fake the library.
- Layer 1 (DOMPurify config): block tags always allowed so block boundaries survive (a removed `div` or `h5` would glue text together); mark tags, `span`, `font`, `hr`, `style`, `align`, `face`/`size`/`color` only when the tool that reads them is on; `ALLOW_ARIA_ATTR` and `ALLOW_DATA_ATTR` false; DOMPurify's own `FORBID_CONTENTS` removes `script`, `style`, `template`, `svg`, `math` with their content.
- Layer 3 (style values): each property is allowed only with its tool and rebuilt from a normalised value, never copied: `font-family` to the list value (`Georgia,serif`), `font-size` to a list size (keywords map to the nearest list size), colours to lowercase 6-digit hex (3, 4, 6 and 8-digit hex, `rgb()` and `rgba()` read, alpha dropped, RGB kept), `text-align` to center, right or justify (`left` removed). Legacy `font` attributes and `align` get the same checks.
- Decision (user, 2026-12-14): named colours are limited to the 17 CSS basic names plus `grey` (black, silver, gray, grey, white, maroon, red, purple, fuchsia, green, lime, olive, yellow, navy, blue, teal, aqua, orange); other names are dropped, not kept as written, so imported content loses that colour silently. The full 148-name table (generated from Chromium, not typed) stays an option if real content shows a need. The brand palette package `boreal-style-guidelines` is not used here: it has no JS entry, no named colours, and its values change per brand.
- Verified with scratch specs (deleted) and a scratch Chromium script (not committed):
  - Sanitizer faked as the identity (so only layers 2 and 3 act): all 102 payloads serialise to only allowed tags and `style` values, with no `javascript:`, `url(`, `expression`, `@import` or event attribute; one payload (a NUL byte in a tag name) throws inside mock-doc's HTML parser, which a real browser does not. All 28 CKEditor fixtures stay stable on the second pass.
  - Real DOMPurify 3.4.17 in Chromium with the editor config: 0 alerts fired, no tag or attribute outside the allow-list for 102 payloads (all tools and bold only); the only leftovers are `style` values, which layer 3 removes (confirmed above).
- Open for T19: unit specs for the normalisers, `cleanStyle`, `buildPurifyConfig` per tool set, and the corpus run with the faked sanitizer.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 clean html for the bds-text-editor html format"
```

---

### Task 6: `html` format: lazy loading, prop and default toolbar

**Status:** done
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `formats/index.ts`, `bds-text-editor.tsx`, `utils/constants.ts`, `types/ITextEditor.ts` (modify)

**Integration research pass:**

- [ ] Call sites: `this.formatModule` (`getFormatModule(this.activeFormat)`) is read in `mountEditor`, `measure`, the `value` watch, `applyFormat`, `buildPlugins`, the limit checks (`fitsWithinLimit` ×2), `handleDocChange` and the `EditorState.create` fallback (lines about 339, 397, 497, 504, 748, 802–819, 915, 943, 996, 1010, 1055). Confirm each works through one resolved module field set after load, not a getter that can return `undefined`.
- [ ] Boundary case: `format="html"` set, then `value` or `toolbar` changed before the module has loaded → the latest values apply once loaded; the editor is not mounted twice.
- [ ] Boundary case: `format` switched from `html` to `text` while loading → the load result is discarded.
- [ ] Boundary case: the dynamic import fails (offline) → the editor stays read-only showing the raw value as text, logs a development warning, and stays so until the page is reloaded (reworded 2026-12-17 by T48; the browser keeps the failed dynamic import).
- [ ] Default/empty state: before load, the editing area shows nothing editable and `value` is untouched (form value is still `value`).
- [ ] Reactivity: `toolbar` changes in `html` rebuild the format (schema per tool set) and re-parse `value`.

**Acceptance criteria:**

- `TEXT_EDITOR_FORMAT.HTML = 'html'` is added (moved from T4); `FORMAT_MODULES`, `DEFAULT_TEXT_EDITOR_TOOLBAR` and the registry specs (`formats/__test__/index.spec.ts`: "an unknown name" currently uses `html`, and "one module per declared format") are updated with it.
- `format` accepts `html`. `loadFormatModule(format, tools)` resolves synchronously-available modules for `text` and `whatsapp`, and `import()`s `formats/html/` plus `getHtmlSanitizer().load()` for `html`.
- `DEFAULT_TEXT_EDITOR_TOOLBAR.html` holds the ids implemented so far; each tool task appends its id, ending with ADR 0026 amendment §5's default.
- `text` and `whatsapp` stay synchronous and in the main chunk; no change to their timing (existing specs unchanged).
- JSDoc for `format` updated to list `html` (1–2 consumer-facing sentences).

**Manual test _(required — not waiveable)_:**

Playground scenarios in `packages/boreal-web-components/src/index.html`:

- Scenario 1: `format="html"` with a `value` taken from a T2 fixture.
- Scenario 2: a button switching `format` between `text`, `whatsapp` and `html`.
- Scenario 3: network throttled to "Slow 3G", `format="html"` set on load.

Run `pnpm dev:components`:

- [ ] Given scenario 1, when the page loads, then the fixture's paragraphs and text appear (formatting comes with later tools). Pass: no console error; the HTML chunk loads once.
- [ ] Given scenario 2, when switching formats, then each format renders its own toolbar and value. Pass: no duplicate editor.
- [ ] Given scenario 3, when loading, then nothing editable shows until the chunk arrives, and then the editor works. Pass: no flash of raw markup.

**Progress note (2026-12-14):**

- Done: `TEXT_EDITOR_FORMAT.HTML`; `DEFAULT_TEXT_EDITOR_TOOLBAR.html = 'fields'` (the only tool the html format implements so far; each tool task appends its id); `formats/index.ts` keeps `text` and `whatsapp` synchronous (`FORMAT_MODULES`, `getFormatModule`) and adds `resolveLoadedFormat` (sync, `undefined` until loaded) and `loadFormatModule` (`import()` of `formats/html/` together with `getHtmlSanitizer().load()`, one shared promise, reset on failure so the next call retries); the `format` JSDoc lists `html`; the registry spec is updated (`html` accepted, `markdown` as the unknown name, one synchronous module per format except html, loading tests).
- Component: `activeModule` replaces the per-call `getFormatModule`; `formatPending` and `formatFailed` states; `resolveFormatModule()` runs in `componentWillLoad`, on `format` change and, in `html`, on `toolbar` change (the schema follows the tool set); every `resolveFormatModule()` bumps a request token so a load that finishes after a newer change is discarded; `adoptFormat(rewriteValue)` mounts, remounts or reconfigures the editor. `measure()` returns 0, the toolbar snapshot is empty and `isEditable` is false while pending or failed; `mountEditor()` is now idempotent (without it a load finishing between render and `componentDidLoad` mounted two editors).
- Behaviour: the initial html load never rewrites `value` and emits no `valueChange` (the fixture stays byte for byte until the user edits); switching format at runtime still rewrites it as before; a failed load logs one development warning per editor, mounts the raw value read-only as text and retries on the next format or toolbar change.
- Checks: eslint, prettier, tsc clean; text editor and sanitizer specs 39 suites, 3,679 tests, all passed. Production build: main chunk 667,871 raw / 156,893 gzip (T1 baseline 664,008 / 155,927: +3.9 KB raw, +1.0 KB gzip for the registry and loading code); the html format is its own chunk (21,184 raw / 5,826 gzip) and DOMPurify stays a separate lazy chunk (84,166 / 22,358, unchanged).
- Manual test (scratch Chromium scripts on `pnpm dev:components`, playground scenarios 1 to 3 kept in `src/index.html`, never committed):
  - Scenario 1: fixture value shows its text, one editor, no console error, 0 `valueChange` on load, value untouched, DOMPurify chunk requested once.
  - Scenario 2: whatsapp, html, text and html again: one editor each time; toolbars are emoji and link (text), plus bold, italic, strikethrough and code (whatsapp), and fields only (html).
  - Scenario 3: with the network throttled (400 ms, 500 kbit/s) the first samples show no editor, then an editable one with the text and no raw markup; with the DOMPurify chunk blocked, and separately with the html format chunk itself blocked, the editor is read-only, shows the raw value as text, keeps `value` and logs one warning per editor; switching html to whatsapp while the chunk is still loading ends with one whatsapp editor and the late load discarded.
- Note: the plan names `@qa-subagent` for the manual test; I ran it directly with the same checks.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 load the html format lazily in bds-text-editor"
```

---

### Task 7: HTML paste

**Status:** done
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `helpers/plugins/html-paste.ts` (create), `helpers/plugins/index.ts` (modify)

**Utility discovery:** `helpers/plugins/plain-paste.ts` cuts pasted text to the space left and owns `clipboardTextSerializer`; `helpers/plugins/limit.ts` refuses over-limit changes. Reuse the cutting and the limit; only the HTML flavour handling is new.

**Integration research pass:**

- [ ] Call sites: `buildPlugins` picks paste behaviour for every format — `text` and `whatsapp` keep `plain-paste` unchanged.
- [ ] Boundary case: a paste with only `text/plain` in `html` → treated as paragraphs of plain text.
- [ ] Boundary case: a paste larger than the space left → cut at whole characters of visible text; markup is never cut mid-element.
- [ ] Default/empty state: copy and cut in `html` write `text/html` (the serialised slice) and `text/plain` (its visible text).

**Acceptance criteria:**

- In `html`, pasted `text/html` goes through `clean` and the schema; the result is cut to the space left and announced as in phase 1 when cut or refused.
- Formatting of disabled tools is removed from pastes (ADR 0026 amendment §1).

**Manual test _(required — not waiveable)_:**

- Scenario: `format="html"`, `charCount=200`, and a source block in the playground with formatted text, a table, an image and a `<script>` to copy from.
- [ ] Given the editor, when pasting the formatted block, then enabled formatting is kept and the rest is text. Pass: no table, image or script in `value`.
- [ ] Given 10 characters left, when pasting a long formatted paragraph, then 10 visible characters are pasted and the cut is announced. Pass: count stays at the limit.

**Progress note (2026-12-14):**

- Done: `helpers/plugins/html-paste.ts` (`createHtmlPastePlugin`, `buildHtmlPasteTransaction`); `createTextEditorPlugins` picks it when `htmlPaste` is set (the component sets it for `html`), `text` and `whatsapp` keep `plain-paste`. Pasted `text/html` goes through the format `parse` (clean, then schema), trailing blank blocks (the `<br class="Apple-interchange-newline">` Chromium appends) are dropped, the result is cut to the space left on whole graphemes with marks kept, and `onLimitBlocked` fires when anything was cut or refused. `text/plain` becomes escaped paragraphs and goes through the same path. Copy and cut keep the default `text/html` of the schema and write the visible text as `text/plain` (fields as their token).
- Manual test (scratch Chromium, real copy and paste, playground scenario `s7-1`): table, image and script never reach `value` (their text stays as paragraphs); with 170 characters typed, a paste of the source block ends at 200/200 with "Character limit reached"; plain text with `<b>` and a line break gives two paragraphs with the tag as text.
- Not yet verifiable: "enabled formatting is kept" needs the formatting tools, which arrive in T8 to T13 (the default `html` toolbar is only `fields` today, so the schema has no marks); a scratch spec with bold and centre enabled kept `<strong>` and dropped italic, and the T8 manual test repeats this paste in the browser. Mock-doc does not read inline `style`, so alignment is only checkable in a browser.
- Follow-up found in manual QA: copying a field chip from the editor wrote its label (`First name`) and pasting it back gave plain text; `transformCopied` now writes fields as their token, so copy from the editor and paste back restores the chip (checked with the Playwright MCP). Chrome on the QA machine put `&nbsp;` on every space next to inline formatting in the copied source block (8 in the clipboard, 8 in `value`); not reproducible in Chrome 159 via the Playwright MCP, headless Chromium or headed Chrome; the QA machine's clipboard HTML showed `<span>&nbsp;</span>` around each formatted word, so a single `&nbsp;` between other characters is now turned into a normal space on paste (runs of two or more and whitespace-only blocks keep theirs). A paste from the Raycast clipboard history carries only `text/plain`; a blank line in it becomes an empty paragraph, as in the other formats.
- Specs for this plugin are written in T19.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 paste cleaned html in the bds-text-editor html format"
```

---

### Task 8: Mark tools in `html` and Underline

**Status:** done
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `tools/marks/marks.ts`, `tools/registry.ts`, `utils/constants.ts`, `types/types.ts` (modify)

**Integration research pass:**

- [ ] Call sites: `MARK_TOOL_FORMATS` feeds every mark tool; adding `html` must not change `whatsapp` (its serializer only knows four markers — `underline` stays `html`-only through its own formats list).
- [ ] Default/empty state: Underline shortcut `Mod-u`, tooltip from the phase 1 shortcut formatter; icon from `ICONS` if it exists (check), else a text button with an underlined "U" (the strikethrough fallback pattern).

**Acceptance criteria:**

- `bold`, `italic`, `strikethrough`, `code` are allowed in `html`; `underline` is allowed only in `html`. `code` is not in the `html` default toolbar.
- New label `underline` ("Underline") in `DEFAULT_TEXT_EDITOR_LABELS`.
- Pressed state, announcements and the limit behave as in phase 1.

**Manual test _(required — not waiveable)_:**

- Scenario: `format="html"` with the default toolbar plus `code`.
- [ ] Given selected text, when pressing each mark button and shortcut, then the mark toggles and `value` writes `strong`, `em`, `u`, `s`, `code`. Pass: `aria-pressed` follows the cursor.
- [ ] Given `format="whatsapp"` and `toolbar` containing `underline`, then a warning is logged and the tool is not rendered. Pass: phase 1 behaviour unchanged.

**Progress note (2026-12-14):**

- Done: `bold`, `italic`, `strikethrough` and `code` are allowed in `whatsapp` and `html`; the new `underline` tool (`Mod-u`, a text button with an underlined "U" because `ICONS` has no underline icon) is allowed in `html` only; the registry takes each tool's formats from `MARK_TOOL_FORMATS` with a `whatsapp` and `html` default; label `underline` ("Underline") added to the types and `DEFAULT_TEXT_EDITOR_LABELS`; the default `html` toolbar is now `bold,italic,underline,strikethrough,|,fields` (`code` stays out); JSDoc of the class, `labels` and `toolbar` updated.
- Specs that used `underline` as the example of an unknown tool now use `blink`; the registry, marks and toolbar-state specs cover five mark tools; text editor specs 38 suites, 3,684 tests, all passed; eslint, prettier, tsc clean.
- Styling: the toolbar rules only targeted the strikethrough glyph (`.bds-button__content-text > s`), so the underline `<u>` glyph came out with the wrong size, alignment and colour; the four selectors in `bds-text-editor.scss` (default, pressed, and the two forced-colours blocks) now cover `> u` too; computed size, width, margin and colour match the strikethrough glyph and the icon buttons in default and pressed states. The wider toolbar style review stays in T16.
- Manual test (Playwright MCP, Chrome 159 on macOS, playground scenarios `s8-1` and `s8-2`): each button and shortcut writes `strong`, `em`, `u`, `s`, `code` on its own word and `aria-pressed` follows the cursor (bold only on the bold word, underline only on the underlined one); the live region says "Code on"; `aria-keyshortcuts` is `Meta+B`, `Meta+I`, `Meta+U`, `Meta+Shift+X`, `Meta+E`; with `format="whatsapp"` and `toolbar="bold,underline"` one warning is logged and only Bold renders; the T7 source block pasted with these tools enabled keeps bold, italic and underline and drops colour, centring, table, image and script.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 add underline and allow mark tools in the bds-text-editor html format"
```

---

### Task 9: Format menu and Clear formatting

**Status:** done (commit b7e6b027)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `tools/blocks/format-menu.tsx` (create); `tools/registry.ts`, `utils/constants.ts`, `types/types.ts` (modify)

**Utility discovery:** the Fields menu (`bds-dropdown` + `bds-list-menu`, `bds-text-editor.tsx` about line 1332) is the pattern for a toolbar menu; reuse its trigger, selection handling and focus return. `setBlockType` from `prosemirror-commands` (installed).

**Acceptance criteria:**

- Menu items: Paragraph, Heading 1, Heading 2, Heading 3, a separator, Clear formatting. The trigger shows the block type at the cursor; the current item is marked selected in the list.
- Clear formatting removes every mark on the selection (fields kept) and does not change the block type or alignment.
- Labels: `format`, `paragraph`, `heading1`, `heading2`, `heading3`, `clearFormatting`.
- Escape closes the menu and returns focus to the menu trigger, as in the Fields menu (the usual menu pattern). §25 of the follow-ups draft is about popovers (emoji, and the colour popovers in T13), not menus: do not fix it here.

**Manual test _(required — not waiveable)_:**

- [ ] Given a paragraph, when choosing Heading 2, then the block becomes `h2` and the trigger reads Heading 2. Pass: `value` has `<h2>`.
- [ ] Given bold, coloured, underlined text, when choosing Clear formatting, then only the text and fields remain. Pass: no `span`, `strong` or `u` in the selection.

**Progress note (2026-12-14):**

- Done: the `format` add-on (`tools/blocks/format-menu.tsx`, `tools/blocks/block-commands.ts`), `html` only. Add-ons gained an optional `getValue(state)`; the toolbar snapshot carries it as `value` (compared in `sameToolbarSnapshot`) and the render context receives it, so the trigger shows the block type at the cursor and the list marks the current item. Commands: `setBlock` changes every textblock in the selection and keeps `textAlign` when the schema has it; `clearFormatting` removes every mark in the selection (fields stay) or the stored marks at a cursor. Labels `format`, `paragraph`, `heading1`, `heading2`, `heading3`, `clearFormatting` added (types, defaults, JSDoc, labels spec). Default `html` toolbar is now `format,|,bold,italic,underline,strikethrough,|,fields` (T11 will put Font and Size after `format`).
- Specs: registry, marks and toolbar-state specs now count the format menu as the sixth add-on; editor specs 38 suites, 3,685 tests, all passed; eslint, prettier, tsc clean. The unit specs for the block commands and the menu are written in T18.
- Manual test (Playwright MCP, Chrome 159 on macOS, playground scenario `s9-1`): the menu lists Paragraph, Heading 1 to 3, a separator and Clear formatting, with the current block marked; choosing Heading 2 writes `<h2>`, the trigger reads "Heading 2" and the list marks it; the trigger follows the cursor between a paragraph and a heading; select-all then Heading 1 converts both blocks and Paragraph converts them back with their marks kept; Clear formatting on a whole block or a selected word removes `strong` and `u` only there, keeps the field and the block type, and returns focus to the editor; arrow keys walk Paragraph, Heading 1, 2, 3, Clear formatting without stopping on the separator; Escape closes the menu.
- Escape: focus lands on the menu trigger, the same as the Fields menu, so this is the expected menu behaviour and not the §25 popover gap (corrected 2026-12-14; the acceptance line said the editor by mistake). Alignment kept by `setBlock` cannot be seen yet: the alignment tools arrive in T10 and the schema has no `textAlign` until then.
- A collapsed cursor with no stored marks: Clear formatting does nothing, by design.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 add the format menu to the bds-text-editor html format"
```

---

### Task 10: Alignment and Horizontal line

**Status:** done (2026-12-15, `f5870b95`)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `tools/blocks/alignment.tsx`, `tools/blocks/horizontal-rule.tsx` (create); registry, constants, types (modify)

**Acceptance criteria:**

- Alignment values and the `text-align` style come from one list and one helper shared by the schema, the writer and the cleaner (T29, alignment item); no second copy of `center`, `right`, `justify`.
- Four toggle buttons; exactly one is pressed at the cursor (left by default). Applying sets `text-align` on every block in the selection; left writes no style.
- Horizontal line inserts `hr` after the current block and puts the cursor in a paragraph after it; it counts as zero characters plus one block break.
- Icons `align-left` etc. from `ICONS` (check names); labels `alignLeft`, `alignCenter`, `alignRight`, `alignJustify`, `horizontalLine`.

**Manual test _(required — not waiveable)_:**

- [ ] Given two selected paragraphs, when pressing Align centre, then both are centred and the button is pressed. Pass: `style="text-align: center"` on both.
- [ ] Given the cursor mid-paragraph, when pressing Horizontal line, then a rule appears after the paragraph. Pass: typing continues below it.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 add alignment and horizontal line to bds-text-editor"
```

---

**Progress note (2026-12-15):**

- Done: `formats/html/alignments.ts` holds the one alignment table (`ALIGNMENTS`: tool and written value, left is null) with `alignmentTools()`, `normaliseAlignment`, `readAlignment` and `alignmentDeclaration`. The schema, the writer and the cleaner use them; the second copy of `center`, `right`, `justify` (in `style-values.ts` and `schema.ts`) and the separate `ALIGNMENT_TOOLS` list are gone. This closes T29's alignment item.
- `tools/blocks/alignment-commands.ts` (`alignmentAt`, `setAlignment`, `keepsAlignment` moved out of `block-commands.ts`), `alignment.tsx` (four tools built from `ALIGNMENTS`, appearance keyed by the `AlignmentTool` type so a fifth alignment fails to compile until it has a label and icon), `horizontal-rule.tsx` (inserts `hr` plus an empty paragraph after the current top-level block and puts the cursor in it).
- Extracted on the second copy: `tools/shared/button-tooltip.ts` (tooltip show and hide, was inside `mark-tool.tsx`) and `tools/shared/icon-button.tsx` (icon button used by the alignment and horizontal line tools). Planned as its own refactor commit, before the feature commit.
- Icons added to `ICONS`: `AlignTextLeft`, `AlignTextCenter`, `AlignTextRight`, `AlignJustifiedText`, `Minus`. Labels `alignLeft`, `alignCenter`, `alignRight`, `alignJustify`, `horizontalLine` with defaults. The default html toolbar now ends `...,|,alignleft,aligncenter,alignright,alignjustify,|,hr,fields`.
- No new spec files (the plan assigns them to T18 and T19). Existing registry, marks and toolbar-state specs were adjusted for the larger add-on list; the labels spec has the five new labels.
- Checks: eslint, prettier, tsc clean; editor specs 39 suites, 3,705 tests passed (a scratch spec with 20 checks of the commands passed and was removed). Chrome: only Align left pressed at the start; Align center on a two-paragraph selection writes the style on both and presses the button; Align left removes it; Horizontal line puts the rule after the paragraph and typing continues below it; loaded centred heading and right paragraph keep their alignment and the matching button is pressed; no console errors.

---

### Task 11: Font and Size menus

**Status:** done (2026-12-15; extraction `e19c008e`, Font and Size menus, trigger look, mixed label and wrapping `3612e321`)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `tools/shared/value-menu.tsx`, `tools/shared/list-menu-value.ts` (create, extracted from the Format menu); `tools/blocks/format-menu.tsx`, `bds-text-editor.tsx` (`handleFieldSelect`) (modify to use them)
- `tools/styles/font-menu.tsx`, `tools/styles/size-menu.tsx` (create); registry, constants, types (modify)

**Shared piece first (reuse rule):** before writing the Font and Size menus, extract from `format-menu.tsx` the markup and logic every value menu needs: the `bds-dropdown` with `bds-list-menu`, the trigger showing the current value, the selected item, the divider, and the unwrapping of the list-menu event detail (today in `format-menu.tsx` `selectedValue` and in `bds-text-editor.tsx` `handleFieldSelect`). The Format menu and the Fields menu move onto it with no behaviour change (specs unchanged, T9 manual test repeated), as its own commit. Font and Size are then two option lists passed to it. If T28 is done, their style rows come from its descriptor table.

**Acceptance criteria:**

- The extraction commit leaves 38 suites, 3,685 tests green and the T9 manual test passing; the Font and Size menus add no copy of the dropdown or event-unwrapping code.
- Menus built like the Format menu, with the lists from `formats/html/lists.ts`. Decision 2026-12-15 (user, revised): there is no "Default" row. The default is the entry whose value equals what the editor really renders in the block at the cursor (the first family name and the pixel size of that block, so a heading has its own size). It is an ordinary list entry, shown once, selected when no style is set, and shown in the trigger; choosing it removes the style (html stays clean). When the rendered default is not in the list (the Inter family, a Heading 2 size of 21px) it is added as an entry in its sorted place (families alphabetically, sizes numerically), never at the top and never repeating a value, so the list order is unchanged. A set style shows its own entry selected. A mixed selection (decision 2026-12-15, user): the trigger text is empty for both menus and no entry is selected, as in Word and Google Docs; the button's accessible name says `Font: Mixed` / `Size: Mixed` through a new overridable label `mixed` ("Mixed"). `defaultFont`/`defaultSize` remain only as the fallback text when the rendered value cannot be read.
- Trigger look (user, 2026-12-15, from the design images): the Format, Font and Size triggers look outlined (border and radius with the outline variant's tokens, read from `bds-button.scss`), are separated by a gap from the spatial gap token (the toolbar's `$boreal-spatial-gap-s`), keep full corner radii, and the label sits at the left with the chevron anchored at the right edge whatever the label (also when empty). `bds-button-group` writes its own `variant` onto every child button, so the look is styled in `bds-text-editor.scss` on the value-menu triggers only and is not set through the `variant` prop; the icon, mark and Fields buttons stay plain.
- The Font, Size (and Format) triggers have a fixed width so a long value never pushes the next tools: Format 112px, Font 144px, Size 80px (user, 2026-12-15: keep the Font button narrow and cut long family names with an ellipsis so the chevron never moves; 184px, the width that fits "Lucida Sans Unicode", made the full toolbar overflow; "Default size" reads "Def…" at 80px, decision pending); a longer label is cut with an ellipsis and the full name stays in the button's accessible name.
- Each list item renders in its own font (Font menu only).
- Values written are exactly the list values (checked by T5's style checks on the way back in). A keyword size read from a legacy `font` tag shows as its mapped list size in the trigger.
- Labels: `font`, `size`, `defaultFont`, `defaultSize`.

**Manual test _(required — not waiveable)_:**

- [ ] Given selected text, when choosing a font and a size, then the text changes and `value` has one `span` per style. Pass: re-loading `value` shows the same fonts in the triggers.

**Progress note (2026-12-15), extraction step:**

- Done: `tools/shared/list-menu-value.ts` (`listMenuValue`, `valueChangeHandler`) and `tools/shared/value-menu.tsx` (`renderValueMenu`: trigger content, items, optional footer after a divider, change handler). The Format menu and the Fields menu (`renderFieldsTool`, `handleFieldSelect`) now use them; `format-menu.tsx` has no markup left of its own.
- Checks: eslint, prettier, tsc clean; editor specs 38 suites, 3,691 tests passed with no spec changes; Chrome check of Format (selected item, divider, Clear formatting, heading change, trigger text) and Fields (insert, no divider) passed.
- Next: Font and Size menus on `renderValueMenu` (`tools/styles/`), as the feature commit.

**Progress note (2026-12-15), Font and Size menus:**

- Done: `tools/styles/style-commands.ts` (`styleValueAt`, `setStyle`), `style-menu.tsx` (one factory for both menus, attribute name read from `STYLE_MARKS`), `font-menu.ts` and `size-menu.ts` (option lists from `FONT_FAMILIES` and `FONT_SIZES`); `ValueMenuItem` gained `style` so each font shows in its own typeface. Registered after `format`; default html toolbar is now `format,font,size,|,...`; labels `font`, `size`, `defaultFont`, `defaultSize` added with Spanish copy in the labels spec. The plan's `font-menu.tsx`/`size-menu.tsx` became `.ts` files over one shared factory.
- Checks: eslint, prettier, tsc clean; editor specs 38 suites, 3,693 tests passed. Chrome (scenario `s11-1`): items listed in their own font; Georgia and 24px written as one `span` each; triggers follow the cursor; mixed selection shows the default text; "Default font" removes only the font; a legacy `font size="5" face="Verdana"` shows Verdana and 24px; a typed run after choosing Courier New is styled.
- QA (independent, `@qa-subagent`, 2026-12-15): first run failed the reload criterion (font family from parsed html showed the default text, because the browser re-serialises `Georgia,serif` as `Georgia, serif`). Fixed by `@frontend-subagent`: `readFontFamily` in `formats/html/style-values.ts`, set as `read` on the font entry of `STYLE_MARKS`. Re-run passed: five families (plain, quoted, spaced), round trip, unknown family (default text, no error), the full scenario, keyboard (ArrowRight from Format to Font, Enter, ArrowDown, Enter; focus returns to the editor), no console errors. Chromium only. Scenario step 4 reworded: the readout keeps the legacy markup until the first edit.
- Review (2026-12-15, user): (1) the Font, Size, Format and Fields triggers wrapped onto two lines in a narrow editor (34px grew to 54px): fixed in `bds-text-editor.scss` with `white-space: nowrap` and a fixed height built from the button tokens, by `@frontend-subagent`, to be checked by `@qa-subagent`; (2) default shown as its real value (decision above), by `@frontend-subagent`; (3) the pressed look of the alignment buttons renders in the playground (border and tint, same rule as the mark buttons); if the user still sees it missing, get the scenario and compare with Figma in T16 (states row "pressed").
- QA 2 (independent, `@qa-subagent`, Chromium, 2026-12-15): no failures. Triggers stay 34px tall, nowrap, at 260/200/160px (Format, Font, Size, Fields). Real default shown: paragraph "Inter"/"14px", headings their own size (Heading 1 28px, Heading 2 21px, Heading 3 rounds 16.38px to 16px), first list item carries the same text and is selected when unset, choosing it removes only that style, set styles show their list label, a styled-versus-plain range shows "Default font"/"Default size", legacy html, empty editor, disabled editor, repeat choice (no change), long lists scroll and flip inside the viewport. Not run: WebKit; scenario step 5 (collapsed caret, Courier New, typing) passed in QA 1.
- QA 3 (independent, `@qa-subagent`, Chromium full run, WebKit for widths, tool positions, keyboard and mouse path, 2026-12-15): all passed. Fixed widths Format 112, Font 184 (since set to 144 by the user), Size 80, height 34, one line, in every state (10 font entries, 16 sizes, Paragraph and Heading 1 to 3, mixed, disabled), identical in both engines; the x of every tool right of Font is unchanged after picking Lucida Sans Unicode and Heading 1. No "Default" row: Inter is the top Font entry (in Inter), 14px appears once, the default entry is selected when unset, choosing it removes only that style, choosing the selected entry changes nothing; Heading 1 selects 28px, Heading 2 (21px) gets an added first entry, Heading 3 (16.38px) shows and selects 16px. Reload, legacy html, keyboard and console passed. Open: the mixed Size label reads "Def…" at 80px (expected "Default s…"); the Fields trigger width was not exercised (no fields prop in the test toolbar). Note for QA: a value-menu pick with a collapsed caret writes a stored mark only, so `value` changes only with a range selected.
- Follow-up (2026-12-15, `@frontend-subagent`, own browser check in Chromium, not yet re-run by QA): Font trigger 144px with ellipsis (chevron 9px inside the right edge, unchanged after a heading); an added default entry is inserted in sorted place: Inter between Georgia and Lucida; 21px between 20px and 22px; existing order untouched.
- QA 4 (independent, `@qa-subagent`, Chromium full run, WebKit for layout, 2026-12-15, on the mixed-label and wrapping build): mixed state passed (empty text, nothing selected, `Font: Mixed`/`Size: Mixed`, 5 cycles in both engines); wrapping passed at 900/640/448/300/200/160px (breaks only between groups, no divider at a row start or end, nothing visible clipped, keyboard order and focus ring on later rows, parent resize refreshes dividers without a re-render); regression passed. Failures: chevron moves with the text (Font 9 to 60px from the right edge, Size 11 to 28px): fixed in the trigger look change below. Accepted without change: marks and alignment groups split at 164px and below (the 12px toolbar padding leaves 134px for a 139px group, so the group is wider than the space available); a consumer-supplied `bds-divider` inside the slot is not a supported pattern (the editor draws the slot's own divider, which is hidden correctly). Observed: WebKit sends Tab from the editor into its own toolbar (also on `#t9-1`, not shown to predate this work), logged in T37; the default `html` toolbar now wraps to two rows at 800px (wider with font and size), expected.
- QA 5 (independent, live editor, Chromium full run, WebKit for layout, 2026-12-15, on the trigger look build): chevron 9.00px from the right edge and text 9.00px from the left for every value of Format, Font and Size in both engines; 1px border (rgb(227,227,230)), 4px radius on all corners, 12.00px gaps, widths 112/144/80, height 34, ellipsis, accessible names, hover, focus-visible, open and disabled states, DOM-order keyboard navigation, regression steps and console (0 errors) all passed. One row fits down to 780px (the build note said about 820px). Failures: the Font trigger ends 8px past the container at 160px (the 144px trigger plus the toolbar's 24px padding exceeds 160px; accepted, below any real use, like the 164px group split); a 11px indent on the Font and Size rows when the Format, Font and Size group splits (360px and below), caused by the `margin-inline-start` between triggers landing at a row start (to fix before the commit). Mismatch logged in T34: select-all (anchor on the editor root) reads Paragraph and 14px in a Heading 1 block. Logged in T36: the open menu stays open when the editor is disabled. The Fields trigger was not exercised (`#t11-1` has no fields); `#t9-1` shows it plain.
- Trigger look (`@frontend-subagent`, static harness only, to be checked live): class `bds-text-editor__fixed-menu` on the value-menu dropdowns that have a fixed width, outline-like border (`$boreal-stroke-default-light`), radius `var(--bds-button-radius, $boreal-radius-xs)`, `$boreal-spatial-gap-s` between triggers, label left and chevron 9px from the right edge for every value; the Format, Font and Size group grows by 22px so row breaks shift (one row now needs about 820px instead of 800px).
- Findings logged as tasks: T33 (narrow toolbar), T34 (size across blocks), T35 (hover on a focused pressed button), T36 (menu scroll position and End key), T37 (WebKit run of the new menus).
- Unit specs for the menus are T18/T19.

**Commits:**

```bash
git commit -m "refactor(web-components): EOA-22749 share the bds-text-editor value menu"
git commit -m "feat(web-components): EOA-22749 add font and size menus to bds-text-editor"
```

---

### Task 12: Colour picker parts: hide alpha, suggested-colours label

**Status:** done (2026-12-16, `2d5dbec3`; prop named `hideAlpha` by user decision; QA passed in Chromium and Playwright WebKit; the picker's Escape behaviour was checked against a baseline and is fine; default `@slot` JSDoc added in the same commit)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `forms/bds-color-picker/bds-color-controls/bds-color-controls.tsx` (modify)
- `forms/bds-color-picker/bds-color-format/bds-color-format.tsx` (modify)

**Integration research pass:**

- [ ] Call sites: both parts are rendered by `bds-color-picker`; it passes neither new prop, so its behaviour is unchanged.
- [ ] Default/empty state: alpha shown by default (`hideAlpha` false); label defaults to "Suggested colors".
- [ ] Boundary case: `hideAlpha` set while `hsva.alpha` is below 1 → the parts keep emitting the received alpha untouched; the editor writes opaque hex (T13).

**Acceptance criteria:**

| Component | Prop | Type | Default | Reflect | Description |
| --- | --- | --- | --- | --- | --- |
| `bds-color-controls` | `hideAlpha` | `boolean` | `false` | no | Hides the opacity slider. |
| `bds-color-controls` | `suggestedColorsLabel` | `string` | `'Suggested colors'` | no | Heading above the suggested colours. |
| `bds-color-format` | `hideAlpha` | `boolean` | `false` | no | Hides the opacity input. |

- Decision 2026-12-16 (user): the prop is `hideAlpha` with default false, so it satisfies `stencil/ban-default-true`; it follows `hideControls`, `hideArrow` and `hideCurrentTime`. The editor passes `hideAlpha` in T13.
- JSDoc on every new `@Prop` is 1–2 sentences, consumer-facing only (JSDoc Content Gate).
- `bds-color-picker` specs and stories unchanged.

**Manual test _(required — not waiveable)_:**

- [ ] Given `bds-color-controls` with `hideAlpha` and a Spanish label, then no opacity slider shows and the heading is translated. Pass: `bds-color-picker` on the same page still shows alpha.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 let the color picker parts hide alpha and localise the suggested colors heading"
```

---

### Task 13: Text colour and Background colour tools

**Status:** done (2026-12-16, `b93e8b69`; user decisions: `runCommand` takes a `restoreFocus` option so the panel stays open; html colours are normalised to six-digit hex on read with `readColour`; background colour button is the `text` glyph on a 24px square with the underline clipped (18%, 1px) and a neutral grey square for mixed; QA passed in Chromium, Firefox and Playwright WebKit at device ratios 1 to 2; editor suite 42 suites / 3,819 tests)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `tools/styles/colour-tool.tsx` (create); registry, constants, types (modify)
- Depends on T30 (popover tool mechanism); no per-tool popover members are added to `bds-text-editor.tsx`.

**Utility discovery:** popover open state, anchor, Escape, close and the shared `bds-popover` props come from T30's popover tool controller, the same one emoji and link use; the two tools share one panel renderer and differ only by id, label and the mark they apply. Compose `bds-color-controls` and `bds-color-format` (T12) inside `bds-popover`, as decided in the design (research F10). Reuse the colour helpers of `bds-color-picker` (`HsvColor`, its hex conversion) instead of new ones.

**Acceptance criteria:**

- Two tools from one module: each opens a popover with the panel (no alpha: the editor passes `hideAlpha` to both parts), CKEditor 4's 24 swatches from `lists.ts`, and a "Remove colour" button. Choosing a colour applies it to the selection as lowercase 6-digit opaque hex (the 3-digit swatches `DDD`, `FFF`, `999`, `000` are written `#dddddd`, `#ffffff`, `#999999`, `#000000`); Remove deletes the style.
- Text colour button: the `text` glyph with a bar showing the colour at the cursor. Background colour: the fallback from the design (glyph on a swatch).
- Labels: `textColor`, `backgroundColor`, `removeColor`, `suggestedColors` (passed to `suggestedColorsLabel`).
- Focus moves into the popover on open; Escape closes it and restores the selection.

**Manual test _(required — not waveable)_:**

- [ ] Given selected text, when picking a swatch, then the text takes the colour and `value` has `color: #xxxxxx`. Pass: no `rgba(` anywhere.
- [ ] Given coloured text, when pressing Remove colour, then the style is gone. Pass: `value` has no colour span.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 add text and background colour tools to bds-text-editor"
```

---

### Task 14: Source view

**Status:** done (2026-12-16, `54ce408e`; user decisions: editor stays mounted but hidden while open; Source-closed folded into `isEditable`; disabled/readonly or a toolbar change that drops `source` closes it and discards the edits; an external `value` change reseeds the textarea; default html toolbar now ends `hr,|,fields,source`; only the `source` label, over-limit reuses `limitReached`; QA passed in Chromium, WebKit smoke and Firefox smoke; editor suite 42 suites / 3,819 tests)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `tools/source/source-view.tsx` (create); `bds-text-editor.tsx`, registry, constants, types (modify)

**Integration research pass:**

- [ ] Call sites: form value, validation, `bdsInput`/`bdsChange`/`valueChange` and the counter all read the editor document today; decide and state which reads the textarea while Source view is open (decision: none — `value` keeps the editor's last state until return).
- [ ] Boundary case: returning with content over the limit → refused, announced, Source view stays open.
- [ ] Boundary case: `disabled`/`readonly` set while open → Source view closes first.
- [ ] Default/empty state: focus moves into the textarea on open and back to the editor on return.

**Acceptance criteria:**

- The Source button is a toggle (`aria-pressed`); while open, the editing area is replaced by `bds-textarea` holding the serialised value; other tools are disabled (native `disabled`).
- Returning runs `clean` and `parse`; the value updates once, with one `bdsInput`.
- Labels: `source` ("Source"), `sourceTooLong` announcement reuses `limitReached`.

**Manual test _(required — not waveable)_:**

- [ ] Given formatted content, when opening Source, editing a tag and returning, then the edit appears. Pass: `value` updated once.
- [ ] Given Source with `<script>` and `<table>` typed in, when returning, then the script is gone and the table is text. Pass: no script in `value`.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 add source view to the bds-text-editor html format"
```

---

### Task 15: Fields in rich content

**Status:** done (2026-12-16, `4516379d`; user decisions: chip sized in `em` and follows colour marks through CSS variables; a chip inside a bold mark renders bold; the Fields menu pick inherits the marks at the cursor in `html` only (departs from ADR 0026 decision 7 for the menu; the public `insertField` stays unformatted); a Fields pick replaces the selection, a selected chip or `hr` included; drag/drop and the chip-only style display are follow-ups T41 and T42)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `formats/html/*`, `bds-text-editor.tsx` (modify only if gaps are found)

**Acceptance criteria:**

- Chips work inside headings, aligned blocks and every mark and style; the Fields menu's limit behaviour (options disabled when they do not fit) and refusal announcements match `text`.
- A token inside an attribute or style value stays text; a token split by markup (`{{<b>1</b>}}`) stays text.
- The phase 1 accepted limits that depend on the WhatsApp value (a mark next to a chip; copy round trip) are re-checked: in `html` a mark next to a chip is representable.

**Manual test _(required — not waiveable)_:**

- [ ] Given a heading, when inserting a field, then the chip shows at heading size and `value` holds `<h1>… {{1}}</h1>`. Pass: reloading shows the chip.

**Commit:**

```bash
git commit -m "fix(web-components): EOA-22749 keep field chips working in bds-text-editor rich content"
```

---

### Task 16: Rich-content and tool styles

**Status:** done (2026-12-16, `3a1bc984`; QA passed in Chromium, WebKit and Firefox; follow-ups T43, T44, T45; disabled `hr` uses `stroke-default-light` because `ui-default-light` flips direction across themes; Source focus is a single 1px `stroke-focus` border via `:focus-within`, ring removed; user decisions on the reference pass: headings use the heading-xl/lg/md utility tokens (28/20/16px) with block margins and a nested-selector isolation from page rules; `hr` is a border in `stroke-default-dark` with the focus ring when selected; `line-height: normal` on font-size spans; chip radius `radius-full`; Source textarea inner border removed with CSS only; swatch constants moved to tokens; the manual test is reworded to "wraps without overflow" because the default toolbar measures three rows at 448px in all four themes; icon contrast under 3:1 is T43)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `bds-text-editor.scss` (modify); tool modules if they need class hooks

**Reference pass (no Figma; complete before writing SCSS):**

- [ ] Region: typing area — headings 1 to 3 against `bds-typography` heading tokens; paragraph spacing; `hr` against `bds-divider`.
- [ ] Region: toolbar — menu triggers (Format, Font, Size) against the Fields trigger; colour button bar and background swatch; text-glyph buttons (strikethrough, underline) against the icon buttons.
- [ ] States: default, hover, focus-visible, pressed, disabled, read-only for every new button; pressed + hover and pressed + focus pulled separately (phase 1 pattern).
- [ ] Modifier: forced colours for the colour bar, swatch and pressed state (digest "forced colors mode styles").
- [ ] Dimensions: toolbar wrapping to two rows at the default 448 px width.

**Acceptance criteria:**

- Heading styles are the editor's own and isolated from the host page: `h1` to `h3` inside the editing area set their margin, size and weight from `--boreal-*` tokens, so a page rule such as `h3 { margin-top: 32px }` (the playground has one) cannot change them. Found in T9 manual QA: Heading 3 showed a 32px top margin from that playground rule because the editor renders in light DOM and has no heading styles yet. Verify with a page that has global `h1` to `h3` rules.
- Every reference row is recorded with the token chosen before the first SCSS line.
- `var(--boreal-*)` tokens only; user colours and fonts in content come from inline styles and are not overridden.
- Pressed and focus rules follow the digest entries "toggle button pressed state" and "focus visible ring".
- Verified against compiled CSS.
- Reviewed by the user in Storybook in T21.

**Manual test _(required — not waveable)_:**

- [ ] Given the default toolbar at 448 px, then it wraps without overflow (three rows measured) in all four themes. Pass: screenshots attached to the progress note.

**Commit:**

```bash
git commit -m "style(web-components): EOA-22749 style rich content and html tools in bds-text-editor"
```

---

### Task 17: Colour picker unit tests

**Status:** done (2026-12-16, `5e7ffad8`; 5 new spec files, 28 tests; the colour picker folder passes 29 suites, 290 tests)
**Executor:** @testing-subagent
**Files:** `forms/bds-color-picker/bds-color-controls/__test__/*`, `forms/bds-color-picker/bds-color-format/__test__/*` (modify)

**Unit tests to cover:**

- `hideAlpha` hides the slider and the input; default shows them; the heading uses `suggestedColorsLabel`.
- Added 2026-12-16 (from the T12 review): an empty `suggestedColorsLabel` renders no heading element; `hideAlpha` set while `hsva.alpha` is below 1 still emits the received alpha untouched from the hex input and the channel inputs; both props re-render when changed after mount; the default slot still projects the format panel.
- `bds-color-picker` output unchanged.
- Coverage-phase only (≥ 80%); mutation testing dropped (user, 2026-12-17).

**Manual test:** N/A — validated via the spec run and coverage report.

**Commit:**

```bash
git commit -m "test(web-components): EOA-22749 cover hideAlpha and label props of the color picker parts"
```

---

### Task 18: Editor unit tests for phase 2

**Status:** done (2026-12-16, `876b3c03`; 53 suites, 4,284 tests; `html-paste.ts` is at 11% and belongs to T19; decision (user): the Source specs stub the html format's `clean`; the real cleaning stays covered by T19's pure specs; no new dependency)
**Addition (2026-12-16, from the T31 review):** cover `tools/shared/shortcuts.ts` (`formatShortcut`, `formatAriaShortcut`, `describeShortcut`, `shortcutKeymap`, `claimShortcut`), the alignment tool's `plugins` entry and tooltip, the handler returning true when the block is already aligned, and the Caps Lock fallback case.
**Executor:** @testing-subagent
**Files:** `__test__/bds-text-editor.html.spec.ts`, `__test__/bds-text-editor.html-tools.spec.ts`, `__test__/bds-text-editor.source.spec.ts` (create)

**Unit tests to cover:**

- `html` — lazy load, switching formats, toolbar change rebuild, load failure, value and toolbar set before load.
- `html-tools` — each tool's command, pressed state, labels override, limit refusals and announcements, disabled and read-only.
- `html-tools`, rendered buttons (added 2026-12-15): the five mark buttons are already covered by `tools/__test__/marks.spec.ts` ("rendered button": `aria-pressed` as a string, `aria-keyshortcuts` and tooltip per platform, icon and glyph variants and their tooltip slots, click and tooltip handlers); keep those green and do not duplicate them. New specs for the tools built on the shared icon button:
  - Alignment buttons: tooltip with the shortcut and `aria-keyshortcuts` per platform (the original label-only wording was superseded by the alignment shortcuts), exactly one pressed for the block at the cursor (left when no style), pressing sets `textAlign` on every block in the selection and left clears it, nothing happens when already aligned, disabled when read-only.
  - Horizontal line: no `aria-pressed`, inserts the rule and an empty paragraph after the current top-level block, the cursor lands in that paragraph, the limit refuses it when no room is left, a schema without the rule inserts nothing.
  - Shared icon button: with an icon the tooltip sits in the `icon` slot; with a glyph it sits in the default slot; `tooltip` falls back to the label; `aria-pressed` absent unless `pressed` is given.
  - Every html-only tool is rejected in the whatsapp format with the existing warning.
- `source` — toggle, return with cleaning, over-limit refusal, events fired once. Added 2026-12-16 (T14): the Source flows are not covered by any spec yet; also cover unchanged return (no events), `disabled`/`readonly` or a toolbar change that drops `source` closing it and discarding the edits, an external `value` change reseeding the textarea, the other tools disabled while open, the Source button staying keyboard reachable, and `setFocus()` targeting the textarea. The Stencil test environment (`mock-doc`) has no `DocumentFragment.querySelectorAll`, which the html format's `clean` needs: the specs need a jsdom-style environment or a stubbed `clean` (decide in this task).
- `colour` — added 2026-12-16 (T13): specs for `tools/styles/colour-tool.tsx` (swatch pick writes lowercase six-digit hex, remove clears the style, the bar and swatch follow the cursor colour, mixed state, `restoreFocus: false` keeps the panel open) and for `readColour` in `formats/html/style-values.ts` / `marks.ts` (rgb, named, rgba and three-digit values are normalised on read).
- Existing `text` and `whatsapp` specs unchanged.
- Coverage-phase only (≥ 80%); mutation testing dropped (user, 2026-12-17).

**Manual test:** N/A — validated via the spec run and coverage report.

**Commit:**

```bash
git commit -m "test(web-components): EOA-22749 cover the html format and its tools in bds-text-editor"
```

---

### Task 19: Pure specs: HTML format, cleaning, corpus

**Status:** done (2026-12-16; slice B done, commit `test(web-components): EOA-22749 cover the ckeditor 4 corpus and html count`: 62 suites, 5,674 tests passing; `html-paste.ts` at 100% statements and 96.8% branches (was 11%); the copy serialiser writes one line break around a horizontal rule, not two, so the spec expects that; a first subagent run stopped on a quota error, the specs it left were verified and finished in the main session. Slice A done `95501968`: 4 specs and a helper, `clean.ts` 100%, 57 suites 5,432 tests; observations: the corpus has two payloads both named SVG, the allow-list lets color/size/face through on any element but only font elements are checked, real DOMPurify and the null-bytes payload stay with T22). Two slices, each its own commit so a stop never leaves half a task: slice A = `formats/html/clean.ts` (`buildPurifyConfig` per tool set, `cleanStyle`, `createHtmlCleaner` with the sanitizer faked) and the attack corpus (`fixtures/attacks.ts`, per layer and end to end), commit `test(web-components): EOA-22749 cover html cleaning and the attack corpus`; slice B = the 28 CKEditor 4 fixtures (parse then serialize stable on the second pass, formatting kept), schema per tool set, count (markup excluded, fields weighted, block breaks), sanitizer `options` and the synchronous-call-before-load throw, and `helpers/plugins/html-paste.ts` (11% covered after T18), commit `test(web-components): EOA-22749 cover the ckeditor 4 corpus and html count`. Resume rule: read the git log and the existing `formats/html/__test__/` files first and continue from the first uncovered bullet.
**Executor:** @testing-subagent
**Files:** `formats/html/__test__/*.spec.ts`, `src/utils/dom/sanitizer/html/__test__/*` (create or modify)

**Unit tests to cover:**

- Every T2 fixture: parse then serialize is stable on the second pass, and formatting is kept.
- Every attack payload: stripped or normalised, per layer and end to end.
- Schema per tool set: markup of a disabled tool is removed.
- Style checks: each property's accepted, normalised and rejected values.
- Count: markup excluded, fields weighted, block breaks counted.
- Sanitizer: `options` honoured, synchronous call before load throws, toast path unchanged.
- Coverage-phase only; mutation testing dropped (user, 2026-12-17).

**Manual test:** N/A.

**Commit:**

```bash
git commit -m "test(web-components): EOA-22749 cover html cleaning and the ckeditor 4 corpus"
```

---

### Task 20: JSDoc audit

**Status:** done (2026-12-16; the frontend-subagent run stopped on a quota error before editing, so the main session made the edits; members at or under 120 characters; `Alt+F10` hint removed from the class block, to go to the MDX in T21; `labels` and `toolbar` detail stays out of the JSDoc, the T21 MDX carries it)
**Executor:** @frontend-subagent
**Files:** `bds-text-editor.tsx`, `bds-color-controls.tsx`, `bds-color-format.tsx`

**Acceptance criteria:** brevity audit of the whole component, not only what this phase touched (decision 2026-12-15, user):

- Every `@Prop`/`@Event`/`@Method` in `bds-text-editor.tsx` is one consumer-facing sentence, aiming at about 100 characters; a second sentence only when the behaviour cannot be understood without it; anything over 120 characters is justified in the task note. (2026-12-15 lengths: `labels` 601, `toolbar` 495, class block 468, `linkTransform` 206, `insertField` 178, `fields` 158, `insertText` 154.)
- A JSDoc never repeats what the generated manifest already shows (type, default, allowed values, readonly or required) and never carries implementation, CSS values or pixel sizes.
- `labels`: one sentence ("overrides the built-in texts"), with no key list; the key reference moves to the MDX (T21). `toolbar`: one sentence ("comma-separated tools in the order written; `|` starts a new group"), with no tool list, defaults or warning behaviour; those move to the MDX (T21).
- The class block is a one-line summary plus the `@slot` entries, as `ai-docs/guidelines/jsdoc-template.md` says; it no longer lists tools or formats.
- `format` mentions `html` in its single sentence; the colour controls' touched members follow the same rules.
- The `@prop` comments in `bds-text-editor.scss` stay one line each (the three public properties; `--bds-text-editor-menu-width` is internal and stays undocumented).
- A throwaway length report (printed in the task note, nothing committed) shows each member's length before and after.

**Manual test:** Non-visual; `pnpm lint` for the touched files passes.

**Commit:**

```bash
git commit -m "docs(web-components): EOA-22749 audit jsdoc for the bds-text-editor html format"
```

---

### Task 21: Stories and MDX

**Status:** done (2026-12-17, `53a6ad60`; 12 new stories checked in four themes; not-included notes, shortcuts consolidated under Accessibility > Keyboard, first-level table of contents; the React and Vue html example waits for T22)
**Executor:** @documentation-subagent
**Files:** `apps/boreal-docs/src/stories/forms/bds-text-editor/*`, `apps/boreal-docs/src/stories/forms/bds-color-picker/*` (modify)

**Acceptance criteria:**

- An HTML format story with the default toolbar and a fixture value; a story per tool group; Source view.
- MDX: allowed markup, the cleaning rule ("not a security boundary: clean on the server"), counting, default toolbar, labels, lazy loading.
- MDX, "Colours" section (decision of 2026-12-14, T5): colours are read as 3, 4, 6 or 8-digit hex, `rgb()` or `rgba()` and written as lowercase 6-digit hex (alpha is dropped, the RGB kept); named colours are limited to the 17 CSS basic names plus `grey` (black, silver, gray, grey, white, maroon, red, purple, fuchsia, green, lime, olive, yellow, navy, blue, teal, aqua, orange); any other name, `transparent` or `currentcolor` is dropped, so the text or background takes the default colour. Also document the related rules: font families, sizes and alignment outside the allowed lists are dropped; `text-align:left` is not written. Verify each statement against `formats/html/style-values.ts` and `lists.ts` at writing time.
- MDX, "Default toolbar" section (decision of 2026-12-14, T8): the `html` default toolbar has no `emoji` and no `link` (it follows the HTML editor design); both are allowed in every format, so a consumer adds them through `toolbar` (show an `emoji` example); `emoji` inserts a character as plain text; `link` inserts the URL as plain text, not an anchor, because the `html` schema has no link mark until the Link tool exists. Add a story "Adding emoji" with that `toolbar` value. Verify each statement against `DEFAULT_TEXT_EDITOR_TOOLBAR`, `tools/registry.ts` and the html schema at writing time.
- Colour picker parts docs mention the new props.
- No version labels or ticket IDs in consumer text.
- The user reviews the rich-content styles (T16) in `pnpm dev:docs` before T22.
- MDX "Toolbar" section rewrite (added 2026-12-15, from the T11 review; the current tool table and the formats table still describe phase 1 only): the id table lists every tool with its formats; the formats table has an `html` row with its default toolbar. The prop's behaviour is documented from the code: with `toolbar` never set the default follows `format`; any assigned value, including `""`, takes over, and setting it back to `undefined` afterwards gives an empty toolbar, not the default; tools render in the order written; `|` starts a new group and repeated or leading dividers collapse; a duplicate id appears once, at its first position; an unknown tool, or one the format does not allow, is ignored with a console warning; `fields` shows only when the `fields` prop has items; the toolbar is hidden when the editor is read-only; behaviour in a narrow editor follows T33.
- MDX reference for the detail removed from the JSDoc in T20 (decision 2026-12-15, user): a labels table listing every key with its English default, and a toolbar tools table (id, formats, what it does) next to the default per format and the warning behaviour; the JSDoc points here instead of repeating it.
- MDX shortcut table (added 2026-12-16, from the T31 review): `bds-text-editor.mdx` lists the mark shortcuts only (line 195 onwards); add the four alignment shortcuts (`Mod-Shift-l`, `Mod-Shift-e`, `Mod-Shift-r`, `Mod-Shift-j`) and any `Mod-Alt` alternative chosen in T31.
- MDX note (added 2026-12-16, user): a tool's keyboard shortcut is active only while that tool is in `toolbar`; hiding a tool also removes its shortcut.
- Not-included notes (decision 2026-12-17, user, option B): under **Formats > HTML format** add a "Not included" subsection with a table (feature, current behaviour) for Image and Table (not available; pasted or loaded images and tables are cleaned out), lists and indent (no tool), Link as a real anchor (`link` inserts the URL as plain text), Undo and Redo buttons (the shortcuts work, no buttons), Find, Replace, Maximize and Blockquote, class-based styling output, an overflow "More" menu (the toolbar wraps), a plugin API, and out of scope items (real-time collaboration, comments, SMS segment counting), closed by one sentence: not available today; it can be added if there is a real use case, ask the Boreal DS team. One line at the end of **Toolbar > Default toolbar** ("Tools for lists, images and tables are not available.") and one line in **Link and Short URL** (in the `html` format `link` inserts the URL as plain text, not a clickable anchor). Each row is verified against the code at writing time. No phase labels, version labels or ticket IDs; known behaviours tracked as follow-ups (chip drag and drop) stay out.
- Toolbar stories, one scenario each with the Source view: minimal and extended; default per format; a custom order with dividers as groups; `html` with every tool; a deliberately wrong `toolbar` that shows the console warning.

**Manual test _(required — not waveable)_:** `pnpm dev:docs`; every new story renders without console errors in all four themes.

**Commit:**

```bash
git commit -m "docs(docs): EOA-22749 document the bds-text-editor html format"
```

---

### Task 22: QA: browsers, screen readers, React and Vue, themes

**Status:** done (2026-12-17). Part 1: 52 cases in Chromium, Firefox and WebKit, 51 pass, TC-04 fails (T48), toolbar finding T47. Part 2: React and Vue through the packs match the raw component; findings T47 to T50. Run plan: `ai-work/qa/test-plans/EOA-22749-bds-text-editor-v3-phase-2-test-plan.md`. Two parts, run one after the other (memory): part 1 = the manual test plan with `qa-test-planner` plus the web component run in Chromium, Firefox and WebKit, four themes and forced colors; part 2 = React and Vue through the pack pipelines. Findings are logged as follow-up tasks.
**Executor:** @qa-subagent
**Files:** none (findings become new tasks)

**Acceptance criteria:**

- A manual test plan with `qa-test-planner` (`ai-work/qa/test-plans/`), covering T6 to T16 and the failure-mode rows FM-TE-65 to FM-TE-86 that apply to `html`.
- Chromium, Firefox and WebKit; React and Vue through the pack pipelines (`dev:pack:react`, `dev:pack:vue`), not a live dev server; four brand themes; forced colours.
- VoiceOver and NVDA checks listed for the user (not run by the subagent).
- Focus checks against WCAG 2.2 and the APG (validated 2026-12-14): Escape from the Format and Fields menus returns focus to the trigger (APG menu pattern); choosing a menu item or an emoji returns focus to the editor; arrow keys skip the separator; the popover content (emoji, colour pickers) sits next to its trigger in the Tab order, or the departure is recorded (SC 2.4.3 failure F85). Popover Escape landing in the editor body is the known §25 gap (APG dialog default), not a WCAG failure: record it, do not fail on it.
- Any regression is logged as a new task, not fixed inline.

**Manual test:** the plan itself; pass: every case passes or has a task.

**Commit:** none.

---

### Task 23: Bundle check

**Status:** done (2026-12-17; decided by the user: accept the main chunk growth; the criterion is reworded below; low-priority follow-up T53 logged)
**Executor:** main thread
**Acceptance criteria (reworded 2026-12-17, user):** compared with the T1 baseline, DOMPurify and the `formats/html` chunk (cleaner configuration and allow-lists) sit in lazy chunks, and the growth of the main chunk is recorded here and stated in the PR description. The html tools stay in the main chunk because the tool registry is shared by every format.

**Measurement (2026-12-17, branch HEAD `90b4941a`, isolated production build with the repo config, `dist/esm`, gzip -9; the build output was deleted afterwards):**

| Chunk | T1 baseline raw / gzip | Now raw / gzip | Change |
|---|---|---|---|
| Editor main (T1 `bds-text-editor.entry.js`; now a 764 / 399 byte stub plus `bds-text-editor-*.js` 731,035 / 169,931) | 664,008 / 155,927 | 731,799 / 170,330 | +67,791 raw (+10.2%), +14,403 gzip (+9.2%) |
| Entry plus its static imports (19 files now, 15 at T1) | 837,007 / 196,624 | 937,440 / 223,025 | +100,433 raw (+12.0%), +26,401 gzip (+13.4%) |
| `purify.es-*.js` (DOMPurify, lazy) | 84,166 / 22,358 | 84,166 / 22,336 | none |
| `formats/html` loader target `index-*.js` (lazy, new) | none | 15,352 / 4,293 | new, lazy |

- Lazy as intended: DOMPurify (through `sanitizerFactory`'s `import()`, unchanged size) and the `formats/html` chunk (the cleaner configuration and the allow-lists); the main chunk imports it only with `import('./html')`.
- Not lazy: the html tools and their data sit in the main chunk: the Format, Font and Size lists (for example `Lucida Sans Unicode`, `Georgia`, the 16 sizes), alignment (`text-align:`), colors, the Source view, the shortcuts and the `bds-color-controls` use. The tool registry imports them statically for every format, and the shared `formats/html` modules they use (`alignments`, `marks`, `lists`) are bundled into main with them.
- The criterion says the main chunk grows only by the html loader and the new ids and labels, and that the tools are lazy. Measured: +67.8 KB raw (+14.4 KB gzip) in the main chunk, which is the html tools and their shared helpers. Decision needed: accept and amend the criterion (the tools are registered for every format), or add a follow-up task to load the html tools with the html chunk. Not attributed per module.

**Cost assessment (2026-12-17):** +14.4 KB gzip (+9.2%) on the main chunk, paid only by pages that render `bds-text-editor` (Stencil loads the entry lazily); the editor main chunk is the largest JS chunk of the library (731 KB raw, 170 KB gzip). Estimates, not measured: about 70 ms of transfer on Lighthouse Slow 4G and 30 to 150 ms of parse on a mid-range phone. Source growth minified with esbuild: editor 59.9 KB to 104.6 KB raw, stylesheet source 9.3 KB to 17.6 KB; about 15 KB raw of the +68 KB is not explained by source growth (shared dependencies, not attributed; no source maps). Avoidable by lazy html tools: about 14 to 20 KB raw, 6 to 8 KB gzip, 3 to 4% of the main chunk, paid by text and whatsapp users. Brotli not measured.

**Manual test:** production build; pass: numbers recorded and within the rule.

**Commit:** none.

---

### Task 24: Failure-modes catalog

**Status:** done (2026-12-17; rows FM-TE-99 to FM-TE-106 added for T34, T35, T36, T39, T41, T42, T44, T51 and T52, FM-TE-98 extended; FM-TE-87 to FM-TE-97 already cover T14 to T22; re-check of rows 1 to 86 is limited, see below)
**Executor:** main thread
**Acceptance criteria:** new rows in `ai-work/testing/failure-modes/bds-text-editor.md` for the HTML format; existing rows re-checked for `html`.

**Result (2026-12-17):** 106 rows. New: FM-TE-99 drag and drop in html, 100 external drop in text and whatsapp (T51, pending-decision), 101 table cells (T52, pending-decision), 102 first toolbar state (T39), 103 style controls on a chip (T42), 104 Mixed across blocks (T34), 105 value menus on disable (T36), 106 layout and pressed styles (T35, T43, T44). FM-TE-98 gained the `readOnly` plus real `BdsDropdown` mock-doc loop. Pending-decision rows left: FM-TE-60, 82, 84, 85, 100, 101.
**Limit of the re-check:** rows 1 to 86 were not each re-read against the html behavior. Only row 81 mentions html. What was checked: the html format runs through the same specs for emoji, link transform, tool popovers and announcements (html appears in those spec files), the count and `\r\n` paths are shared, and `insertion.ts` has no format branch. Not checked row by row: that each of those rows' input also holds with an html document.
 N/A (docs).

**Commit:** none (`ai-work/` is not tracked).

---

### Task 25: Wrap-up

**Status:** done (2026-12-17; sub-steps below; docs line in `d38bab70`, merge `b982c288`)
**Executor:** main thread
**Acceptance criteria:**
- Every done follow-up that changed consumer-visible behaviour has its docs line in `bds-text-editor.mdx` (see the "Tests and docs" line of each follow-up) and its unit tests; checked one by one before the plan is marked done.

- Manual test plan and playground for reviewers and manual QA, in the shape of commit `75b11354` (phase 1):
  - Plan: `ai-work/qa/test-plans/EOA-22749-bds-text-editor-v3-phase-2-test-plan.md` (written in T22; T25 aligns it with the playground and records the results), one case per `TC-NN` with priority, type, browsers, who runs it, anchor, preconditions and numbered steps each ending in an expected result; its `INDEX.md` row; the same Scope, Environment, Time budget and Pass and fail rules sections as the phase 1 plan.
  - Playground: `packages/boreal-web-components/src/index.html` holds one `<section class="section" id="tc-NN">` per case, with the anchor the plan names. Each has an `<h2>` reading "TC-NN · title", an `<ol>` whose items state the step and a `<strong>Expected:</strong>` line, then the editors and `demo-controls` buttons, a `readout` and, where events matter, a `log`.
  - Same styling and brevity as `75b11354`: the shared `<style>` block (`.section`, `.demo-controls`, `.readout`, `.log`), one IIFE script at the end with `byId` and `logEntry` helpers and `data-fields` and `data-log` attributes, steps in one or two sentences, no prose beyond the steps. The scratch T-numbered scenarios (s6-1 to s16-1) are folded into the `TC-NN` sections, none is lost.
  - The playground is dev-only: the user commits `src/index.html` manually; it is never staged by the agent.
- Ticket criteria ticked against evidence; unticked ones explained.
- Integrate `develop` before the PR (decided 2026-12-17, user; run after T37a and T37b, with the working tree otherwise clean of QA builds): `origin/develop` holds one commit this branch lacks, `4254d23c`, the squash-merge of phase 1 (EOA-22368); its tree is identical to the phase 1 branch tip `96d9029d`. This branch already holds all phase 1 content through the unsquashed merge of 2026-12-15; the only phase 1 change it lacks is `96d9029d`, which cleans `src/index.html` (about 1,800 lines down to 5). A plain merge conflicts in 25 files and a favor-ours auto-merge duplicates methods in `bds-text-editor.tsx`, so do not use them. Steps: (1) fetch and repeat the dry run (`git merge-tree --write-tree --name-only HEAD origin/develop`; if develop gained other commits, stop and re-plan with the user); (2) back up the working `src/index.html` (user's scenarios) outside the repo; (3) `git merge --no-commit -s ours origin/develop`, then take develop's cleaned `src/index.html` (`git checkout origin/develop -- packages/boreal-web-components/src/index.html`) in the same merge commit; (4) the merge commit title is confirmed with the user before committing; (5) restore the backed-up `src/index.html` as an uncommitted change (the user commits it manually); (6) check `git diff origin/develop --stat` lists only phase 2 changes and that the editor suite still passes.
- PR description drafted with `create-pr` (target `develop`).
- Every follow-up task added during execution is done or re-scoped with the user before the plan is marked done. Open at the time of writing: T26.

**Sub-steps (2026-12-17):**
1. Docs and unit tests per follow-up: done 2026-12-17, see Audit. 
2. Test plan aligned with the playground, `tc-NN` sections: the plan was merged from 52 to 30 cases (user, 2026-12-17; TC-30 is a one-step smoke; Scope and Time budget sections added; `INDEX.md` row updated). The playground is rebuilt in three batches of `tc-NN` sections (all 30 sections in place, no scratch section left, one style block and one script; checked statically, `node --check` on every script, and run in Chromium from a temporary production build: 30 sections, 38 editors, no script errors, every demo button clicked, the four theme contrasts match the plan's 12.63, 14.40, 10.48 and 12.55:1; the console shows only the expected 404s for the payload image and favicon and a warning that `underline` is ignored in the whatsapp editor). Not run: Firefox and WebKit on the new page, and the manual steps (blocked `purify.es` request, real clipboard, real drag, forced colours, hover then Escape). The test plan is a blank form for the QA contact (user, 2026-12-17: results are filled by QA, not by the agents): no results, findings or run logs in it. The developer pre-run of the 52-case version (its findings, logs and numbering table) was removed from the repo on request; its findings are in the failure-modes catalog and the follow-up tasks. The QA run of the 30 cases is pending and is the QA contact's.
3. Ticket criteria ticked against evidence: done 2026-12-17. Six of nine ticked; coverage measured over the editor folder (statements 97.38%, branches 90.96%, functions 96.85%, lines 98.21%; 69 suites, 5,879 tests pass). Three stay unticked and explained in the ticket: screen reader announcement (the VoiceOver and NVDA checklist is the user's to run), the bundle line (+14.4 KB gzip in the main chunk, accepted, T53), and the Storybook style review (the user has not confirmed it in this wrap-up).
4. Integrate `develop`: done 2026-12-17, merge commit `b982c288` (title confirmed by the user; `-s ours`). Decision 2026-12-17 (user): the playground `src/index.html` stays in the PR for code review and the user deletes it just before merging, so the merge commit keeps the user's pushed version (`b315f2ef`) instead of `develop`'s cleaned one; the amend staged that one file on the user's instruction. Local only, not pushed. Diff against `origin/develop`: only the text editor, the colour picker parts, the sanitizer, the icon list and the docs. Editor, colour picker and sanitizer suites after the merge: 99 suites, 6,183 tests pass.
5. PR description with `create-pr`: drafted 2026-12-17 in `.claude/pr-description.md` (title `feat(web-components): EOA-22749 add the html format and its tools to bds-text-editor`, 84 characters; template: feature). To redo if the merge in step 4 or the open decisions change the content.
6. Every follow-up done or re-scoped: done 2026-12-17 (user). T51 accepted and documented in the Formats section (docs committed in `d38bab70`). T26, T50, T51 and the other follow-ups have local ticket drafts `ai-work/tickets/TBD-*.md` (not in Jira): external drop, `bds-tooltip` Escape, `bds-dropdown` and `bds-list-menu`, `bds-button` tint, table paste gaps, `bds-toast`, wrapper types. T36's scroll position and End key stay undocumented (go to the `bds-dropdown` ticket). T53 stays pending, not planned. The Jira title of EOA-22756 is left as it is (user: forget it).

**Audit of step 1 (2026-12-17):** every done follow-up's docs line and unit tests exist, checked against the mdx and the spec folders: T34, T41, T46 to T49, T52 docs in the mdx; T39 first-paint spec, T42 chip cases in `style-commands.spec.ts`, T47 failed-load specs in `bds-text-editor.html.spec.ts`, T36 value-menus spec, T29 headings spec. No docs line owed by T35, T37, T43 (user: no note), T44, T45 (closed). Two items left open: T51 (gap to accept, docs sentence in Formats owed once accepted) and T36 (scroll position and End key in an open list: go to the `bds-dropdown` and `bds-list-menu` ticket; a docs limit line only if the user wants one).

**Manual test:** N/A.

**Commit:** none.

---

### Task 26: Harden `bds-toast` custom-content sanitising (follow-up)

**Status:** re-scoped (2026-12-17, user): own ticket and pull request, draft `ai-work/tickets/TBD-bds-toast-sanitise-custom-content.md`, not in Jira
**Executor:** @frontend-subagent (implementation), @qa-subagent (manual test)
**Origin:** found in T3 (2026-12-14): `DomPurifySanitizer.sanitize`, used only by `bds-toast`, gets a cleaned string from DOMPurify and sets `template.innerHTML` to it, which serialises and re-parses the sanitised markup (mutation XSS surface). The new `sanitizeSync` returns nodes instead. Low severity: DOMPurify documents `innerHTML` with its output as normal use; this is hardening required by the `sanitize untrusted html` guideline. Placement is decided with the user in T25: ship in this pull request, or its own ticket and pull request (a separate ticket does not exist yet; none is assumed).
**Files:**

- `src/utils/dom/sanitizer/html/dompurify.ts` (modify)
- `src/components/feedback/bds-toast/utils/__test__/ToastService.spec.ts` (modify)
- `src/utils/dom/sanitizer/html/__test__/dompurify.spec.ts` (modify)

**Utility discovery:** the shared `DomPurifySanitizer` already has the fail-closed fragment path from T3 (`sanitizeSync`). Reuse it; do not add a second DOMPurify call site. Gap: `sanitize` still takes the string path.

**Modern web guidance:**

- Pattern: sanitize untrusted html — guide `sanitize-untrusted-html` (digest entry: "sanitize untrusted html")
- Floor decision: DOMPurify only (native Sanitizer API exceeds the floor)

**Integration research pass:**

- [ ] Call sites: `sanitize` is called from `ToastService._verifyCustomContent` only (`ToastService.ts`, which clones the fragment into the toast) — its code and the public toast API must not change; the returned fragment keeps the same content.
- [ ] Boundary case: DOMPurify unsupported or not loaded. Today `sanitize` returns the input unchanged (fail-open). After: it throws like `sanitizeSync` does. Stencil's spec environment reports DOMPurify as unsupported, so the toast `customContent` specs must spy on DOMPurify as supported (as in `dompurify.spec.ts`); they cannot test removal.
- [ ] Default/empty state: empty or whitespace `customContent` gives an empty fragment, as today.
- [ ] Reactivity: not applicable.

**Acceptance criteria:**

- `sanitize(html, options?)` asks DOMPurify for a `DocumentFragment` and returns it; no `template.innerHTML` step. Default options stay `SANITIZER_CONFIG`.
- The unsupported and not-loaded checks are one private helper shared with `sanitizeSync`; `sanitize` fails closed.
- `bds-toast` `customContent` renders the same in a real browser as before: `bds-button` and the allowed attributes kept, `<script>` and event attributes removed.
- Existing toast and sanitizer specs updated and green (`--max-workers=2`); no `any`.
- Real-browser check, recorded in this plan: a repeatable Playwright script runs a few payloads (script, `onclick`, `javascript:` URL, nested `bds-button`, a mutation-XSS sample from DOMPurify's own test vectors, fetched not recalled) through the old and the new path with `SANITIZER_CONFIG` and compares the results.

**Manual test _(required — not waiveable)_:**

Playground scenario to add in `packages/boreal-web-components/src/index.html` (never committed):

- Scenario 1: a toast with `customContent` holding `<span>safe</span>`, `<script>`, an `onclick` attribute, a `javascript:` link and a `bds-button`.

Run `pnpm dev:components` and validate:

- [ ] Given scenario 1, when the toast opens, then the text and the button show. Pass: no script runs, no `onclick` attribute in the DOM, the link has no `javascript:` URL, no console error.

**Commit:**

```bash
git commit -m "fix(web-components): EOA-22749 keep bds-toast custom content as sanitised nodes instead of re-parsing a string"
```
**Tests and docs (added 2026-12-17):** unit tests: the two spec files listed under Files cover the new fragment path and the toast behaviour; docs: no consumer-visible change expected; if the `bds-toast` MDX describes how custom content is sanitized, update that sentence in `apps/boreal-docs/src/stories/feedback/bds-toast/`.

---

### Task 27: Centralise node and block names (follow-up)

**Status:** done (2026-12-15, commit de5d8833)
**Executor:** main thread
**Origin:** found in T9 review (2026-12-14): `paragraph`, `heading` and the `heading1` to `heading3` ids were repeated across the new block code, and the node names were bare strings in about ten existing files. The user approved touching those files as a one-off exception to the scope rule.
**Files:** `types/enum.ts`, `types/types.ts`, `tools/blocks/block-options.ts` (create), `tools/blocks/block-commands.ts`, `tools/blocks/format-menu.tsx`, `formats/whatsapp.ts`, `formats/html/index.ts`, `formats/html/schema.ts`, `helpers/schema.ts`, `helpers/serializer.ts`, `helpers/insertion.ts`, `helpers/field-view.ts`, `helpers/plugins/plain-paste.ts`, `helpers/plugins/html-paste.ts`.

**Progress note (2026-12-15):**

- Done: `TEXT_EDITOR_NODE` (doc, paragraph, heading, hard_break, field, horizontal_rule, text) and `TEXT_EDITOR_HEADING_LEVELS` live in `types/enum.ts`; the schemas, serializers, paste plugins, field view and block code use them, so source holds those names only in the enum (specs keep literals on purpose). `BLOCK_OPTIONS` is derived from the node names and the level list; the menu items and order, the label key, `blockValueAt` and the command lookup all read from it. The old `HEADING_LEVELS` export of the html schema is gone: the level list now sits in the main chunk with the other constants, so the menu does not import the lazy html schema.
- Guard: adding a fourth level makes `tsc` fail in `block-options.ts` until the `heading4` label exists in `TextEditorLabels` (checked by adding the level and reverting).
- Checks: eslint, prettier, tsc clean; editor specs 38 suites, 3,685 tests passed; Chrome (Playwright MCP) Format menu re-test: Paragraph and Heading 1 to 3 convert, the trigger and the marked item follow the cursor, Clear formatting removes `strong` and `u`, keeps the field, and focus returns to the editor (one run missed the clear because of my script's short waits; the same sequence with longer waits passed).

**Manual test:** done as above.

**Commit:** `refactor(web-components): EOA-22749 centralise the bds-text-editor node and block names`

---

### Task 28: One descriptor table for the html marks (follow-up)

**Status:** done (2026-12-15, commit 5a15325e)
**Executor:** main thread, `@frontend-subagent` if split
**Origin:** T27 review (2026-12-15). The same mark facts are written three times: `formats/html/schema.ts` (`markEntries`, `styleMark` arguments: tag, CSS property, attribute, legacy `font` selector), `formats/html/index.ts` (`MARK_TAGS`, `MARK_STYLES`: tag, property, attribute) and `formats/html/clean.ts` (the allow-list tags per tool, the `face`, `size`, `color` legacy attributes, the style rules with property and normaliser). Adding or changing one mark today means three edits, and a missed one fails only in the browser (mock-doc does not exercise DOMPurify).
**Acceptance criteria:** one table keyed by tool id (tags read and written, CSS property, mark attribute, legacy attribute, normaliser) in the html format folder; the schema, the writer and the cleaner derive from it; the 28 round-trip fixtures and the clean specs stay green unchanged; adding a mark needs one row. Recommended before T11 (decision 2026-12-15 pending the user's go-ahead), because T11 to T13 add four of these rows.
**Manual test:** the T8, T11 to T13 paste scenarios still keep bold, italic, underline, colour and drop the rest.

**Progress note (2026-12-15):**

- Done: two tables. `helpers/mark-tags.ts` (`TAG_MARKS`: underline, italic, bold, strikethrough, code with their written tag and legacy tags) is shared by the html schema, the html writer, the cleaner and, new, the whatsapp marks (`helpers/schema.ts`, order bold, italic, strikethrough, code kept). `formats/html/marks.ts` (`STYLE_MARKS`: background colour, text colour, size, font with CSS property, mark attribute, normaliser, optional legacy `font` attribute and read function). `schema.ts` builds every mark from them; `index.ts` drops `MARK_TAGS`, `MARK_STYLES` and the hand-written `SCHEMA_TOOLS`; `clean.ts` drops its tag list, style tools, `FONT_ATTRIBUTES` and style rules. `ALIGNMENT_TOOLS` is exported once from `schema.ts` (was in two files and spelled out in a third). Adding a mark is one row in a table. `normaliseLegacyFontSize`, `readFontSize` and the `Normaliser` type moved into `style-values.ts`.
- Dropped: the `font[bgcolor]` parse rule for background colour. The cleaner never allows the `bgcolor` attribute, so with real DOMPurify it never fired (confirmed in Chrome: `<font bgcolor="red">x</font>` gives `<p>x</p>`).
- Safety net: a scratch spec (deleted) recorded the DOMPurify config, the schema specs, `clean`, `parse` plus `serialize` for 8 samples, written output for combined marks, and the 28 fixtures (once and twice), for 10 tool subsets, before and after: identical except the dropped `bgcolor` rule, which differed only because the spec's pass-through sanitizer keeps that attribute.
- Checks: eslint, prettier, tsc clean (the top-level call ban meant the derived lists are functions, not constants); editor specs 38 suites, 3,685 tests passed. Chrome: legacy `b`, `i`, `strike`, `del`, `u`, `code` read as strong, em, s, u, code; the five shortcuts write `u`, `em`, `strong`, `s`, `code` nesting; `style`, `onclick`, `script`, `img` removed; whatsapp `*bold _both_* ~strike~ `code`` keeps its marks and nesting.
- Not covered by a real browser yet: the style marks (size, font, colours), because their tools arrive in T11 and T13; the baseline spec covers their schema, writer and cleaner output.

---

### Task 29: Small duplication fixes (follow-up)

**Status:** done (2026-12-17, `e91e2ee0`; validation timing, alignment and invalidUrl were already satisfied by T10 and the link error constants; heading tags now come from `formats/html/headings.ts` (HTML_HEADING_LEVELS, headingTag) used by clean, schema and the serializer; spec `headings.spec.ts`)
**Executor:** main thread
**Origin:** T27 review (2026-12-15).
**Acceptance criteria:**

- Validation timing: `bds-text-editor.tsx` compares `this.validationTiming === 'input'`; use `TEXT_EDITOR_VALIDATION_TIMING.INPUT` as `bds-textarea` does with its constants. Literal `@Prop` defaults stay (same as the sibling components).
- Alignment: `HTML_ALIGNMENTS` (`schema.ts`) and `ALLOWED_ALIGNMENTS` (`style-values.ts`) are the same list; keep one, and write the `text-align` style from one helper (`schema.ts` `alignmentStyle` and `index.ts` build it separately). Do it inside T10, which adds the alignment tools.
- Heading tags: `clean.ts` lists `h1` to `h6` one by one and `schema.ts` builds `1..6`; derive both from one constant.
- `invalidUrl` repeated three times in `bds-text-editor.tsx`: confirm the link error type is the label-key type so a rename is compiler-checked; otherwise type it.
- Not worth changing (checked): `'span'` and similar tag names that appear once per concern, the keyword and pixel size tables in `lists.ts` (data), and the two `255` colour-channel limits in `style-values.ts`.
**Tests and docs (added 2026-12-17):** unit tests: existing suites stay green; add a spec in `formats/html/__test__/` only if a shared alignment or heading helper is extracted; docs: none (internal only).

---

### Task 30: Popover tool mechanism and tool descriptors (prerequisite of T13)

**Status:** done (2026-12-16, `7bc9743f`; one commit instead of the planned two because the controller and the table rewrite the same component code; specs added in this task by `@testing-subagent`: 4 files, 123 tests; editor suite 42 suites / 3,817 tests; QA passed in Chromium and Playwright WebKit)
**Executor:** main thread, `@qa-subagent` (manual test)
**Origin:** review of `bds-text-editor.tsx` (2026-12-15). Emoji and link repeat the same members and handlers (refs, anchor sync, open state, toggle, Escape, close, the `bds-popover` props), every built-in tool is named in five places (`renderTool`, `toolSegments`, `showEmoji` and `showLink`, the removal block in `onToolbarChange`, `groupLabel`), and add-on tools are stateless render functions that cannot own a popover.
**Files:** `helpers/popover-tool.ts` (create); `tools/core-tools.tsx` (create); `bds-text-editor.tsx`, `tools/types.ts`, `tools/registry.ts`, `types/types.ts` (modify); specs for the new modules.

**Utility discovery:** searched `bds-text-editor.tsx`, `tools/`, `helpers/` for popover and tool handling; `TOOL_POPOVER_OPTIONS`, `TextEditorAddOnTool` and `selectRenderedAddOns` are the pieces to build on. No shared abstraction for tool popovers exists; this task adds it.

**Acceptance criteria:**

- One popover tool controller owns what emoji and link each repeat: element refs, anchor sync, open state, toggle, Escape with today's focus return, close and the shared `bds-popover` props. Emoji and link use it, and their duplicated members leave the component; only the picker content and the link form stay specific.
- Core tools (emoji, link, fields) are declared in a descriptor table with their availability, render and optional popover, and the five places above read from it. Adding a core tool is one entry.
- Add-on tools can own a popover through the same controller, so T13 adds no state members to the component.
- The small repeats from the review are removed in the same pass: one `refreshValidity`, one count refresh, one doc sync and one plugin reconfigure, with the link error keys and the validation timing compare using constants (T29 item).
- No behaviour change: 38 suites and 3,685 tests pass unchanged.

**Manual test _(required — not waiveable)_:**

- [ ] Given the `text`, `whatsapp` and `html` formats, when using emoji and link, then they behave as before: open, close, Escape, focus return, limit refusal, link transform failure and insert-as-is, toolbar change while a popover is open. Pass: no difference from the phase 1 scenarios.

**Commits:**

```bash
git commit -m "refactor(web-components): EOA-22749 share the bds-text-editor popover tool mechanism"
git commit -m "refactor(web-components): EOA-22749 declare bds-text-editor core tools in one table"
```

---

### Task 31: Alignment keyboard shortcuts (follow-up)

**Status:** done (2026-12-16, `e07d9c45`; QA passed in Chromium, Playwright WebKit and Firefox on macOS; not verified: headed browsers, Safari.app, Windows, Linux, the real Caps Lock key; `Mod-Alt-r` stays an unused fallback because the reload never ran)
**Order (user, 2026-12-15):** runs right after T38 and before T12.
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Origin:** T10 review (2026-12-15). T10 shipped the four alignment buttons without shortcuts; no plan item, ticket or design note asked for them, so it was an omission, now a decision to add them later.
**Research (2026-12-15, primary sources, partial):** Tiptap's TextAlign extension binds `Mod-Shift-l`, `Mod-Shift-e`, `Mod-Shift-r`, `Mod-Shift-j` (opt-in); Google Docs uses Ctrl or Cmd plus Shift plus L, E, R, J. CKEditor 5's alignment plugin source, TinyMCE's shortcut reference and Quill bind none. No library documents a method for choosing keys that avoid browser shortcuts; they scope handlers to the focused editor and call `preventDefault` only when a command handled the key. Not confirmed: CKEditor 4 and Lexical (pages unreachable).
**Acceptance criteria:**

- Shortcuts `Mod-Shift-l`, `Mod-Shift-e`, `Mod-Shift-r`, `Mod-Shift-j` on left, centre, right, justify, as an optional `shortcut` of each alignment row, through a keymap plugin like the mark tools use.
- The shortcut handler returns true whenever the editor has the focus, even when the block is already aligned, so the browser default (for example the reload on Ctrl+Shift+R) never runs after a press that the editor owns.
- Tooltip text and `aria-keyshortcuts` use the existing shortcut formatters through the shared button renderer (T32).
- Browser conflict check before choosing: press each combination with the focus in the editor in Chrome, Firefox and Safari where available, and note any that reload, open developer tools or the sidebar. If one cannot be prevented, document it and pick a `Mod-Alt` alternative for that action only.
- Does not shadow `Alt+F10`, `Esc`, the history shortcuts or the mark shortcuts (`Mod-b`, `Mod-i`, `Mod-u`, `Mod-Shift-x`, `Mod-e`).

**Manual test _(required — not waiveable)_:**

- [ ] Given a paragraph, when pressing each shortcut with the focus in the editor, then the paragraph aligns, the matching button is pressed and the page does not reload. Pass: `value` shows `text-align` as expected, and pressing the same shortcut again changes nothing and does not reload.

**Commit:**

```bash
git commit -m "feat(web-components): EOA-22749 add alignment shortcuts to bds-text-editor"
```

---

### Task 32: One button renderer for the mark, alignment and line tools (follow-up)

**Status:** done (2026-12-15, `105c12e7`)
**Executor:** main thread
**Origin:** T10 review (2026-12-15). `renderMarkButton` and `renderIconButton` build the same `bds-button` (key, label, disabled, click handling, icon, manual tooltip, `aria-pressed` rule, one `ICON_SLOT` constant each).
**Acceptance criteria:**

- `renderIconButton` gains `tooltip`, `keyshortcuts` and `glyph` (all optional); `renderMarkButton` is replaced by a call to it; one `ICON_SLOT`. The tooltip slot stays `icon` when there is an icon and the default slot when there is a glyph. `aria-pressed` stays always `'true'` or `'false'` for toggles and absent for actions.
- The choice of `<u>` or `<s>` for the text glyphs is data in the mark definition, not a test on the tool id.
- `isEditable` and the html-only format list are written once and used by the mark, format, alignment and line tools.
- No behaviour change: editor specs unchanged and green; Chrome check of the five mark buttons (`aria-pressed`, `aria-keyshortcuts`, tooltip text with shortcut, glyph and icon buttons) and of the alignment and line buttons (label-only tooltip, no `aria-keyshortcuts`).
- Rendered-button specs are written in T18, not here.
- Not in scope: the core Emoji and Link buttons (they live in the component; task 31 covers them).

**Commit:**

```bash
git commit -m "refactor(web-components): EOA-22749 build the bds-text-editor mark buttons with the shared icon button"
```

**Progress note (2026-12-15):**

- Done: `renderIconButton` takes `tooltip`, `keyshortcuts` and either `icon` or `glyph`; `renderMarkButton` only builds its options and calls it. The `<u>` or `<s>` choice is `textTag` in the mark definitions. `tools/shared/tool-defaults.ts` holds `HTML_ONLY_FORMATS` and `isEditable`, used by the mark, format, alignment and line tools and the registry.
- Correction: the earlier claim that the rendered mark button had no unit tests was wrong; `marks.spec.ts` already covers it, and it guarded this refactor. Only the definitions spec changed (`textTag` on the two glyph tools).
- Checks: eslint, prettier, tsc clean; editor specs 38 suites, 3,691 tests passed.

---

### Task 33: Narrow toolbar overflow (follow-up)

**Status:** done (2026-12-15, `3612e321`; QA 4 and QA 5 passed, 160px clip and sub-165px group split accepted)
**Reference (user, 2026-12-15):** the Tiptap document editor collapses each toolbar group (Font, Paragraph, Styles) into one button on a narrow screen and opens the group's controls in a floating panel on click; on a wide screen the same groups sit in a ribbon. Our toolbar already has groups (format and font, marks, alignment, insert, core). Options: wrap the rows, scroll horizontally, collapse groups into buttons with panels (needs a ResizeObserver, since container queries are outside the browser floor), or an overflow menu. Decision input (user, 2026-12-15): there is no Figma design for the narrow toolbar; the wish is to follow the Tiptap behaviour, with the fallback of wrapping the tools onto a new row as in the design image "toolbar wraps to two rows" (T16 already requires two rows at the default 448px width). Responsive behaviour is decided here and also covers the narrow-screen use of every later tool group.
**Origin:** T11 QA. With the triggers no longer wrapping, a toolbar narrower than its buttons keeps one nowrap row and the rest is clipped by `.bds-text-editor__container` (overflow-x hidden): at 160px the Font trigger reads "Inte" and Size, Bold and Italic are unreachable by pointer. Decide the behaviour (wrap the toolbar, scroll it, or collapse into an overflow menu), check the Figma toolbar design, then implement and test. Belongs with the T16 toolbar styling review if it is a styling-only choice.
**Acceptance criteria (decision):** the toolbar breaks onto a new row only between groups (a group is what sits between `|` dividers and is never split, unless that one group is wider than the toolbar); a divider that would end a row or start the next one is hidden; row gap from a spacing token; keyboard order and roving tabindex are unchanged; no horizontal clipping at any width; the default toolbar wraps to two rows at 448px (T16 row). Browser floor respected (no feature outside Chrome 79, Firefox 67, Safari 14 without a feature-detected fallback). Manual test: resize the playground editor from 900px down to 160px and check the rows, dividers and keyboard order.

---

### Task 34: Size trigger across blocks (follow-up)

**Status:** done (2026-12-17, `5efb9e40`; Format, Font and Size read Mixed across blocks from rendered values, colors stay mark-based; empty trigger with the accessible name carrying Mixed) (decided 2026-12-17 (user): show the mixed label when rendered values differ across blocks)
**Origin (addition):** select-all with the anchor at the editor root reads the first block's rendered values (Paragraph and 14px in a Heading 1 block); selecting from inside the heading reads Heading 1 and 28px.
**Origin:** T11 QA. A selection from a Heading 2 (21px) into a paragraph (14px) shows the size of the focus end only (14px or 21px depending on direction). Mixed is defined as styled versus plain; decide whether different rendered sizes or families across blocks must show the default label (mixed), then adjust `readRendered` handling and cover it in T18/T19.
**Tests and docs (added 2026-12-17):** unit tests: done in the commit. Docs, in the single docs commit after T46, T48 and T49: reword the `mixed` row of the Labels table in `bds-text-editor.mdx` to "Shown in the accessible name of the Format, Font and Size triggers when the selection mixes values"; add one short paragraph under Toolbar: when a selection spans blocks whose rendered Font or Size differ, or block types that differ, the trigger is empty and its accessible name reads "Format: Mixed", "Font: Mixed" or "Size: Mixed"; colors read Mixed only when the marks differ. (user approved 2026-12-17) Docs done in `90b4941a`.

---

### Task 35: Pressed button hover while focused (follow-up)

**Status:** done (2026-12-17, `11542d19`; reference pass, no Figma: a pressed button with keyboard focus and hover keeps the hover tint and the focus ring; the hover shadow cannot show with the ring because both use box-shadow, same as bds-button; a mouse click does not leave focus on the button; bds-button primary, success and danger variants have the same latent tint loss and were left alone)
**Origin:** T11 QA. In the toolbar a pressed button darkens on hover, but while it has focus the hover tint disappears (`:focus` rule after `:hover` in `bds-text-editor.scss`). Check the Figma states "pressed + hover" and "pressed + focus" and fix the rule order or specificity; part of T16 if Figma agrees.
**Tests and docs (added 2026-12-17):** unit tests: none (style-only, no SCSS assertions); the manual test covers it; docs: none.

---

### Task 36: Value menu scroll and keyboard details (follow-up)

**Status:** done (2026-12-17, `c69ddb6a`; an open Format, Font, Size or Insert field menu closes when the editor becomes disabled; read-only removes the toolbar and Source view already closes the list, so no change there; scroll position and End key remain with bds-dropdown/bds-list-menu) (decided 2026-12-17 (user): fix only the open menu closing when the editor is disabled; scroll position and End key go to a `bds-dropdown` or `bds-list-menu` ticket)
**Origin (addition):** a value menu left open stays open when the editor becomes disabled.
**Origin:** T11 QA. The Size list reopens at its previous scroll position with the selected item out of view; End inside an open list moves focus to the toolbar's last button. Both come from `bds-dropdown`/`bds-list-menu`; decide whether they are in scope for the text editor or for those components, and open a ticket if not.
**Tests and docs (added 2026-12-17):** unit tests: a spec for any change made in the text editor (disabled editor closes an open value menu); changes in `bds-dropdown` or `bds-list-menu` follow their own ticket; docs: none unless the decision is to leave a limit, then add it to the Accessibility > Keyboard notes.

---

### Task 37: WebKit pass and final React and Vue smoke run (follow-up)

**Status:** done (2026-12-17: T37a WebKit pass: checks 1, 2, 4, 5, 6 and 8 pass in WebKit and Chromium with no WebKit difference, the click-then-Tab symptom did not reproduce, not run: Courier New step, last tool focus ring at 300px, a chip inside bold or colored text, one candidate (a divider measured at the end of a row) to confirm visually, probably the hidden row-edge divider; T37b final React and Vue run: no difference from the part 2 results in any engine, the T41, T47, T49, T34 and T36 cases pass in both wrappers, raw-component chip checks inconclusive because the scratch page never rendered chips, the external drop was a synthetic DataTransfer drop; results in the test plan under Wrapper run > Final run (T37b))
**Origin (addition):** in WebKit a click into the editor and then Tab enters the editor's own toolbar instead of the next control (`#t9-1` shows it too); check whether it predates phase 2. **Origin:** T11 QA could only run Chromium. Run the Font and Size menus, the nowrap triggers, the pressed alignment buttons and the focus ring in WebKit (Safari 14 floor) by `@qa-subagent`.
**Tests and docs (added 2026-12-17):** unit tests: none (manual WebKit pass); docs: if a WebKit-only limit remains, add it to Accessibility in `bds-text-editor.mdx`; otherwise none.
**T37b: final React and Vue smoke run (decision 2026-12-17, user):**
**Executor:** @qa-subagent
**Strategy:** one run after the fix tasks (T41, T39, T42, T45, T34, T36, T35, T44, T29) and the T46, T48 and T49 docs and tests are done, and before T23, so the bundle check measures the final code. Not after each task: none of those tasks changes a prop, event or type, and each pack pipeline run takes about 30 minutes and rewrites tracked files temporarily. A task that does change a public prop, event or type gets its own wrapper check right away.
**Scope:** the part 2 harness kept in `/private/tmp/claude-502/s/437711984596/scratchpad/qa-wrappers/`, through `dev:pack:react` and `dev:pack:vue` (not a live dev server). Chromium in full and Firefox and WebKit as smoke, for the 16 part 2 cases that cross the wrapper boundary, plus: a drop of external html updating the controlled value and firing `bdsInput` and `valueChange` in both wrappers (T41); the failed-load toolbar with every tool disabled (T47); the type-compile consumer with `hsva` documented (T49).
**Acceptance criteria:** results table added to the "Wrapper run" section of the test plan; any difference from the web component is logged as a new task; afterwards `git status` shows no change from the pipelines (the pack manifests and `pnpm-lock.yaml` restored by the pipeline or by the main thread, never by the agent without asking).
**Manual test:** the run itself; pass: every case passes or has a task.
**Commit:** none.


---

### Task 38: Toolbar tab stop after the tool set changes (follow-up)

**Status:** done (2026-12-16, `e06e0b6d`; QA passed in Chromium and Playwright WebKit; a mouse click on a tool returns focus to the editor, so the stop stays on the first tool, accepted). The WebKit click-then-Tab symptom of T37 did not reproduce, so T37 can shrink.
**Order (user, 2026-12-15):** runs first after the T11 commit; then T31, then T12; wait for the user's confirmation after each task.
**Executor:** @frontend-subagent (implementation), @qa-subagent (manual test)
**Origin:** T11 review (user, 2026-12-15). In s6-1 Tab from the editor lands on Fields (the last tool) instead of the first; in s6-2, after switching whatsapp to html, it lands on Bold and skips Format, Font and Size. Likely cause (read from code, not yet reproduced live): `bds-toolbar`'s roving tabindex keeps the item that already has `tabindex="0"`, so a tool that was the only or the remembered tab stop before the toolbar grew keeps it.
**Acceptance criteria:**

- After a format change or after the lazy html tools appear, the toolbar's single tab stop is the first tool, unless the user has moved focus inside the toolbar since.
- If the tab stop's tool is removed, the first remaining tool becomes the tab stop.
- Arrow keys, Home/End and Alt+F10 behave as before; the fix lives in the editor or in `bds-toolbar` once, not duplicated.
**Manual test:** s6-1 and s6-2 (and a runtime toolbar change): Tab into the toolbar lands on the first tool.

---

### Task 39: toolbarSnapshot changes during componentDidLoad (follow-up)

**Status:** done (2026-12-17, `26302148`; the warning fires only when the html module is already cached; first refresh deferred one microtask; 8 specs)
**Executor:** @frontend-subagent
**Origin:** T38 review (2026-12-16). Stencil dev warning "The state/prop 'toolbarSnapshot' changed during 'componentDidLoad()'": `componentDidLoad()` calls `mountEditor()`, which calls `refreshToolbarSnapshot()` right after creating the adapter, so the snapshot changes inside that hook when the format module is already loaded (an html editor created after the module is cached); whatsapp and text do not trigger it (checked 2026-12-17: their tools read no rendered DOM). Present at HEAD before T38.
**Acceptance criteria:** the warning no longer appears in the dev console for the playground editors; the first toolbar paint still shows the right pressed and disabled states; no change to the tab stop or keyboard behaviour. Manual test: load the playground, no Stencil warning about `toolbarSnapshot`.
**Tests and docs (added 2026-12-17):** unit tests: a spec that mounts an `html` and a `whatsapp` editor and checks the first toolbar paint keeps the right pressed and disabled states; docs: none.

---

### Task 40: Background colour glyph clip (follow-up)

**Status:** done (2026-12-16; validated manually by the user)
**Executor:** @frontend-subagent
**Origin:** T13 review (2026-12-16). The background colour button reuses `bds-icon-text` and hides its built-in underline with `clip-path: inset(0 0 18% 0)` plus a 1px shift (`$colour-glyph-clip`, `$colour-glyph-shift` in `bds-text-editor.scss`). The gap between the A's feet and the underline is only 1 to 2 device pixels, so a percentage cannot track every zoom exactly: 13% left a remnant at DPR 1 and 125% zoom, and 18% was the cleanest value in Chromium, Firefox and Playwright WebKit at device ratios 1 to 2, but CSS zoom runs showed a few remnant cells in Firefox. Safari.app was not tested.
**Acceptance criteria:** check the clip in Safari.app and with real browser zoom (100 to 200%) on macOS and Windows; if the icon font gains a glyph without the underline (or a highlight glyph), switch to it and delete the clip variables.

---

### Task 41: Chip drag and drop, and dropped HTML (follow-up)

**Status:** done (2026-12-17, `7459ae4e`; real-browser check by QA on the playground scenario s41-1; the docs line for HTML format > Cleaning waits for the single docs commit after T46, T48 and T49; new follow-ups T51, T52)
**Executor:** @frontend-subagent
**Origin:** T15 review (2026-12-16). In the `html` format, dragging a chip inside the editor turns it into literal `{{1}}` text until reload: ProseMirror's `dragstart` runs `serializeForClipboard`, which applies `transformCopied`, and the drop reuses that transformed slice. Separately, there is no `handleDrop` or `transformPastedHTML`, so external HTML dropped into the editor skips the dompurify layer and the value checks. Both belong to `helpers/plugins/html-paste.ts`.
**Acceptance criteria:** an internal drag keeps the chip (for example a clipboard serializer that writes the token as text only in the clipboard HTML); HTML dropped from outside goes through the same cleaning, field matching and limit checks as paste; the three-layer cleaning rule holds for drop. Manual test: drag a chip within the editor (stays a chip; `value` changes only by the move), drop external HTML with a script and a table (script gone, table text), drop over the limit (refused and announced).
**Tests and docs (added 2026-12-17):** unit tests: `helpers/plugins/` specs for the internal drag keeping the chip, external drop going through cleaning and field matching, and a drop over the limit refused and announced; docs: in `bds-text-editor.mdx` HTML format > Cleaning, add drop to the list of paths that clean (value set, paste, Source) and update the paste sentence. Docs done in `90b4941a`.

---

### Task 42: Style controls for a chip-only selection (follow-up)

**Status:** done (2026-12-17, `7c63ffa1`; styleValueAt reads field chips; an unmarked chip reads the paragraph defaults)
**Executor:** @frontend-subagent
**Origin:** T15 review (2026-12-16). `styleValueAt` in `tools/styles/style-commands.ts` skips non-text nodes, so with a chip-only selection the text colour, background colour, font and size controls show the default even when the chip carries the style. The data and `value` are right.
**Acceptance criteria:** the controls read the marks of a selected chip. Manual test: select only a coloured chip, then the colour bar and the font and size triggers show its style.
**Tests and docs (added 2026-12-17):** unit tests: `tools/styles/` spec for `styleValueAt` with a chip-only selection (colour, background, font, size); docs: none.

---

### Task 43: Toolbar icon contrast (follow-up)

**Status:** done (decided 2026-12-17 (user): the colors comply with the Figma designs; leave as-is, no change, no docs note)
**Executor:** @frontend-subagent
**Origin:** T16 reference pass (2026-12-16). The toolbar's group icons and glyphs use `icon-default-dark`; measured contrast against white is 2.30:1 in connect, 3.29:1 in engage, 2.65:1 in protect and 2.31:1 in proximus, so three themes are under the 3:1 non-text minimum (WCAG 1.4.11). Group separators (`ui-default-lighter`) are about 1.1:1.
**Acceptance criteria:** ask the design owner whether a darker icon token should be used for toolbar icons; if so, every theme reaches 3:1 for icons and the pressed state; the same check on `bds-button` plain icons used elsewhere is logged, not fixed here. Manual test: measure the icon contrast in the four themes.
**Tests and docs (added 2026-12-17):** unit tests: none (token and contrast measurement); docs: if the design owner keeps the current tokens, record the contrast limit under Accessibility in `bds-text-editor.mdx`; if the token changes, no docs change.

---

### Task 44: Toolbar 1px overflow at 300px (follow-up)

**Status:** done (2026-12-17, `8e87346b`; cause: a fully used wrapped row left its hidden row-edge divider laid out 1px past the toolbar's border box, introduced on this branch in `3612e321`; fix: margin-inline on `[data-row-edge]` dividers with the same total footprint; toolbar and container overflow 0 at 300, 320 and 360px in Chromium, Firefox and WebKit; playground scenario s44-1, validated by the user)
**Executor:** @frontend-subagent
**Origin:** T16 QA (2026-12-16). At `--bds-text-editor-width: 300px` the toolbar is 298px wide and `scrollWidth - clientWidth` is 1: the right edge of the last vertical divider is 450px against 449px for the toolbar. No button is clipped; the toolbar wraps to five rows. Same in Chromium, WebKit and Firefox. Not checked whether it predates T16.
**Acceptance criteria:** no horizontal overflow at 300px (divider sizing in the toolbar layout). Manual test: set the width to 300px and read `scrollWidth - clientWidth` (0).
**Tests and docs (added 2026-12-17):** unit tests: none (layout, covered by the manual measurement); docs: none.

---

### Task 45: Select the horizontal line with the arrow keys (follow-up, to confirm)

**Status:** done (2026-12-17, closed by the user as not reproduced). Diagnosis by a real-key matrix in Chromium, WebKit and Firefox, fresh editor each time, 4 repetitions: ArrowDown and ArrowRight from the end of the paragraph before the line, and ArrowUp and ArrowLeft from the start of the paragraph after it, select the line in all three engines and Delete or Backspace removes it; the other arrows move the caret. No keymap or plugin handles the line, so ProseMirror's native handling does it. Not explained: a timing probe (click, Home, ArrowLeft) selected the line 0 of 12 times in WebKit and Firefox while ArrowUp worked 12 of 12; QA's original one-off failure in Chromium did not reproduce. A narrower task can be opened if either shows up again
**Executor:** @frontend-subagent
**Origin:** T16 QA (2026-12-16). Clicking the line selects it and shows the focus ring, but in one attempt ArrowDown from the end of the paragraph before it did not select it. Not diagnosed and not checked against earlier phases; QA retried (Chromium): ArrowRight from the end of the paragraph before the line selects it in every run; ArrowDown selected it only in the SCSS-only run; Shift+ArrowDown, Shift+ArrowRight and ArrowUp from the paragraph after it never did. The behaviour depends on page state, so it needs diagnosing.
**Acceptance criteria:** confirm first; if confirmed, the line is reachable and selectable with the keyboard and the ring shows. Manual test: from the paragraph before the line press ArrowDown, then Delete: the line is removed.
**Tests and docs (added 2026-12-17):** unit tests: a keymap or plugin spec for the confirmed behaviour; docs: add or amend the row in `bds-text-editor.mdx` Accessibility > Keyboard (Formatting shortcuts or Toolbar and editing area) for how the horizontal line is reached and removed.

---

### Task 46: Decide the pending failure-mode rows (follow-up)

**Status:** done (2026-12-17, docs in `90b4941a`; 2026-12-17: catalog rows FM-TE-88, 89, 90 and 97 ruled and recorded; FM-TE-97 checked in a real browser in Chromium, Firefox and WebKit, 11 chords typed in the source field left `value` unchanged, so accepted with no guard; structure spec committed in `3f13f967`; the FM-TE-88 and FM-TE-89 docs lines wait for the single docs commit) (decided 2026-12-17 (user): FM-TE-88 accept and document (same as T48); FM-TE-89 accept and document; FM-TE-90 accept; FM-TE-97 check first, fix with a small guard if shortcuts act on the hidden view, otherwise accept)
**Executor:** main thread, with the user
**Origin:** T18 (2026-12-16). Catalog rows with no test because the expected behaviour is undecided: FM-TE-88 (a failed html load is not retried by the same editor), FM-TE-89 (a format switch reinterprets the value string; only the toolbar, schema and focus swaps are tested), FM-TE-90 (part: the value is not rewritten when a tool is removed; the rebuild rows are covered), FM-TE-97 (shortcut handlers on a non-editable view, such as the Source view).
**Acceptance criteria:** each row gets a decision (fix, document or accept), a test where behaviour changes, and its "Covered by" entry in `ai-work/testing/failure-modes/bds-text-editor.md`.
**Tests and docs (added 2026-12-17):** unit tests: one spec per row whose behaviour is fixed, plus its Covered by entry; docs: for each row decided as documented, update `bds-text-editor.mdx` (FM-TE-88 under HTML format > Loading, FM-TE-89 under Formats, FM-TE-90 under HTML format, FM-TE-97 under Accessibility > Keyboard).

---

### Task 47: Toolbar stays enabled after a failed html load (follow-up)

**Status:** done (2026-12-17, `de834a0c`; root cause: the core tools took their disabled state from `toolsDisabled`, which ignored the failed, pending and read-only states; the Format-items menu from the report was not reproduced)
**Executor:** @frontend-subagent
**Origin:** T22 parts 1 and 2 (2026-12-17; confirmed in the React and Vue wrappers; the failed state shows Insert field only when `fields` is set). After a failed sanitizer load the editor is read-only, but the toolbar stays enabled: the Insert field button has no `disabled` or `aria-disabled` and opens a menu; picking an item leaves the value unchanged. The menu that opened listed the Format items, so the trigger overlap needs a closer look. Repro: block `/purify\.es/`, open `#s6-3`, click Insert field.
**Acceptance criteria:** with the editor read-only because of a failed load, every toolbar tool is disabled and exposes `aria-disabled`; confirm first which menu opens and why. Manual test: repro above, no menu opens.
**Tests and docs (added 2026-12-17):** unit tests: a spec for the toolbar snapshot when the format failed to load; docs: add the read-only state to HTML format > Loading in `bds-text-editor.mdx` only if the behavior is documented there.

---

### Task 48: Decide the retry after a failed html load (follow-up)

**Status:** done (2026-12-17, docs in `90b4941a`, T6 criterion reworded; decided 2026-12-17 (user): reword the T6 criterion to a reload recovers, and say so under HTML format > Loading in `bds-text-editor.mdx`; no retry by URL)
**Executor:** main thread, with the user
**Origin:** T22 part 1 (2026-12-17), all three engines (case C04). After a failed sanitizer load, changing `format` to `text` and back to `html` does not retry: the editor stays read-only because the browser keeps the failed dynamic import; only a reload recovers (C04 retry half fails, C04b passes). Related to FM-TE-88 (T46).
**Acceptance criteria:** decide: reword the T6 criterion to "a reload recovers", or add a retry by URL. Record it with FM-TE-88 in the catalog.
**Tests and docs (added 2026-12-17):** unit tests: only if a retry is added; docs: HTML format > Loading in `bds-text-editor.mdx` states which recovery applies.

---

### Task 49: `hsva` required on `BdsColorFormat` (follow-up)

**Status:** done (2026-12-17, docs in `90b4941a`; decided 2026-12-17 (user): keep `hsva` required and document it in `bds-color-picker.mdx` Building blocks)
**Executor:** main thread, with the user
**Origin:** T22 part 2 (2026-12-17). In the React and Vue wrapper types `BdsColorFormat` requires `hsva` (web component prop `hsva!`, no default), so `<BdsColorFormat hideAlpha />` does not compile; the playground omits `hsva`.
**Acceptance criteria:** decide: keep it required (document it in `bds-color-picker.mdx` Building blocks) or give `hsva` a default so it is optional. Manual test: a consumer compiles `hideAlpha` alone, or the docs example shows `hsva`.
**Tests and docs (added 2026-12-17):** unit tests: only if a default is added; docs: the Building blocks section of `bds-color-picker.mdx` states the decision.

---

### Task 50: Published wrapper types fail with `skipLibCheck: false` (follow-up)

**Status:** re-scoped (2026-12-17, user): own ticket and pull request, draft `ai-work/tickets/TBD-boreal-wrappers-skiplibcheck-types.md`, not in Jira
**Executor:** main thread, with the user
**Origin:** T22 part 2 (2026-12-17). The packed types of `boreal-react` and `boreal-vue` fail a compile with `skipLibCheck: false`: an unresolved `@/` alias and `vue-router` in the Vue types. Packaging issue outside phase 2.
**Acceptance criteria:** decide whether this is a separate ticket and pull request; if so, record its ID here and in T25.
**Tests and docs (added 2026-12-17):** unit tests: none here; docs: none.

---

### Task 51: External drop in the text and whatsapp formats (follow-up)

**Status:** re-scoped (2026-12-17, user): gap accepted and documented in the Formats section of `bds-text-editor.mdx`; the fix has its own draft ticket `ai-work/tickets/TBD-bds-text-editor-external-drop-text-whatsapp.md`, not in Jira
**Executor:** @frontend-subagent, after the user decides
**Origin:** T41 (2026-12-17). `plain-paste.ts` has no drop handler, so an external drop is parsed by ProseMirror's own parser: dropped `{{1}}` text is not matched to fields, and the limit plugin refuses an over-limit drop whole (announced) instead of cutting it as paste does. Internal drag is fine.
**Acceptance criteria:** decide: fix with a drop handler that reuses the paste path of those formats, or accept and document. If fixed: dropped text is matched to fields and cut to the limit like paste.
**Tests and docs (added 2026-12-17):** unit tests: a drop spec per format if fixed; docs: the Formats section of `bds-text-editor.mdx` only if the gap is accepted.

---

### Task 52: Table cells run together on drop or paste (follow-up, to confirm)

**Status:** done (2026-12-17, fix and specs `973370da`, docs `93861ba0`; option A chosen by the user; the drop spec now runs the flattener; known gaps below stay open)
**Executor:** @frontend-subagent
**Origin:** T41 real-browser check (2026-12-17). An external drop of a table with two cells wrote `cell Acell B` (no separator); whether paste does the same was not checked.
**Acceptance criteria:** confirm for paste and drop first; if confirmed, decide whether cells or rows should be separated (a space or a paragraph) and apply it in the shared cleaning path. Manual test: paste and drop a two-cell table, the cell texts are separated.
**Confirmed 2026-12-17 (Chromium, built playground, synthetic paste and drop events with `text/html` and `text/plain`):** a table of two rows and two cells gives `<p>cell Acell Brow2 Arow2 B</p>` on both paste and drop, so cells and rows both run together and the path is shared. The cleaner allows no `table`, `tr`, `td` or `th`, so only their text survives. Real clipboard and real drag not run. Waiting for the user's choice of separator.

**Implemented (2026-12-17):** `formats/html/tables.ts` (new: `TABLE_TAGS`, `flattenTables`) and three lines in `formats/html/clean.ts` (allow the table tags through the sanitizer, then flatten right after `sanitizeSync`). Specs: `tables.spec.ts` (59), `clean-config.spec.ts` (+3, allow-list derived from `TABLE_TAGS`), `clean-cleaner.spec.ts` (+2 end to end), `bds-text-editor.html-paste.spec.ts` (+1). Whole editor suite: 69 suites, 5,879 tests pass; eslint and prettier clean on the six touched files. Negative check: without the `flattenTables` call the three end-to-end tests fail; the 59 unit tests call `flattenTables` directly, so that check cannot fail them and I did not mutate `tables.ts` to prove them.
**Real browser (Chromium, isolated production build with real DOMPurify, synthetic paste and drop events, not a real clipboard or drag):** the sample gives `<p>cell A cell B</p><p>row2 A row2 B</p>` on paste and drop; th row `Name Price`; empty cell leaves no double space; bold kept; a list in a cell becomes separate paragraphs; the image and script payloads leave only `safe text`; five table-based attack payloads (svg/style, math/mglyph nesting, noscript, javascript: href and style url, iframe srcdoc) left no executed handler (`window.__atk` unset) and no table, img, script, iframe, svg or math element in the editor. Playground scenario `#s52-1` added to `src/index.html` (user commits it).
**Known gaps, not fixed:** (1) `<tr><td>` without a `<table>` ancestor is dropped by the browser's fragment parser before the sanitizer, so its cells run together (`no tablecells`); (2) `blocksOfRow` unwraps every `p,div` inside a cell, also inside a nested `blockquote` or `li`, which may leave padded spaces there (reported by the testing agent, not run); (3) `bds-text-editor.html-drop.spec.ts` "a table is only its text" uses a regex sanitizer that strips the table tags before the flattener, so it does not exercise it; (4) real Office and spreadsheet clipboards not tried; (5) Firefox and WebKit not run.
**Docs done in `93861ba0`:** the "Image, table" row of HTML format > Not included (and the Cleaning wording) must say the table's text is kept, one paragraph per row, cells separated by a space.

**Tests and docs (added 2026-12-17):** unit tests: a clean spec for the separator; docs: the table row of HTML format > Not included, if its wording changes.

### Task 53: Lazy html tools (follow-up, low priority)

**Status:** dropped (2026-12-17, user): not planned; reopen only if a bundle problem is measured
**Executor:** @frontend-subagent
**Origin:** T23 (2026-12-17). The html tools (Format, Font and Size lists, alignment, colors, Source view, shortcuts) and the shared `formats/html` helpers they use sit in the main chunk because the tool registry is static for every format. Text and whatsapp users download about 6 to 8 KB gzip (estimate) they never show.
**Acceptance criteria:** the html-only tools load with the `formats/html` chunk; the main chunk shrinks by the measured amount; the toolbar first render and the loading state keep working; a per-module attribution (source-map build) is taken first to confirm the saving is worth the change.
**Tests and docs:** unit tests for the lazy registration and the loading state; docs: none unless a consumer-visible behavior changes.

---
