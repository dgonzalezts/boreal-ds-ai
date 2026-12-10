---
ticket: EOA-22368
component: bds-text-editor
status: in progress
created: 2026-12-04
---

# bds-text-editor v3 phase 1 (add-on tools, output formats, WhatsApp) Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use executing-plans to implement this plan task-by-task.

**Goal:** Keep Emoji, Link and Fields in the component as core tools and add the new features on top as internal add-on modules: the `format` prop with a `whatsapp` output (Bold, Italic, Strikethrough, inline Code), toggle state exposed through `aria-pressed` forwarded by `bds-button`, and mutation testing of the helper and new units.

**Jira:** [EOA-22368](https://telesign.atlassian.net/browse/EOA-22368) · **Ticket brief:** [`ai-work/tickets/TBD-bds-text-editor-v3.md`](../tickets/TBD-bds-text-editor-v3.md) (Phase 1 section) · Previous version: [`EOA-21589-bds-text-editor-v2.md`](./EOA-21589-bds-text-editor-v2.md)

**Design:** [`ai-work/sessions/2026-12-04-bds-text-editor-v3-design.md`](../sessions/2026-12-04-bds-text-editor-v3-design.md) · Research: [`ai-work/research/2026-12-04-bds-text-editor-v3-spike.md`](../research/2026-12-04-bds-text-editor-v3-spike.md) · Design page: https://claude.ai/artifact/1DgCn7PhGQZvTyixsViR6p (Part 8)

**Decisions:** ADR 0026 (output formats and the WhatsApp value; accepted 2026-12-04), which amends ADR 0021 (value contract), 0022 (counting) and 0023 (toolbar model); ADR 0020 (engine), 0014 and 0025 (localizable copy) — `ai-docs/decisions/`.

**Architecture:**

- **Core and add-ons.** Emoji, Link and Fields stay in `bds-text-editor.tsx` as core tools, unchanged. New tools are add-ons: each implements one internal contract (`id`, allowed `formats`, `schema` contribution, `plugins`, `isActive`, `isEnabled`, `render`), and the registry resolves `toolbar` ids for the active format (core ids are allowed in every format). The component keeps everything it has today and gains format orchestration and add-on rendering. There is no public plugin API.
- **Formats.** `format: 'text' | 'whatsapp'` (`'html'` arrives in phase 2). Each format is a module with `parse`, `serialize` and `count`; `text` wraps today's serializer and counter unchanged. The schema is built from the active format's tools: `text` keeps today's `textEditorSchema`; `whatsapp` adds four marks.
- **Toggle state.** The editor sets `aria-pressed` on each mark tool's `bds-button`; `bds-button` forwards it live to its inner `<button>`. The pressed look is styled in the editor's stylesheet on the inner button (`.bds-text-editor__toolbar .bds-button[aria-pressed='true']`), since the host no longer carries the attribute. No `pressed` prop, and no styling added to `bds-button`.

**Tech Stack:** As v2. `toggleMark` and the mark APIs come from the installed `prosemirror-commands` and `prosemirror-model`; no new dependency (input rules are out of phase 1). Fetch current API docs with Context7 before writing mark code.

**Branch:** `feat/EOA-22368-bds-text-editor-v3-phase-1`, created from `develop` on 2026-12-07 in the main worktree (v2 merged into `develop` as `f41580a0`, so no rebase is needed). Target: `develop`.

**Working rules:** as v1 and v2: `fnm use` (non-interactive: `eval "$(fnm env --shell bash)" && fnm use`), Context7 before library code, no inline comments, tokens only, `src/index.html` never committed (QA scenarios are appended as visible `.section` blocks and kept), no ticket IDs in tests, no version labels in consumer text, commits only after the user confirms the message, no `Co-Authored-By`. Memory pressure: one heavy command at a time, Jest/Stencil with `--max-workers=2`, Stryker with `concurrency: 2`.

**Spec invariant:** existing specs keep passing with no assertion change; the core tools' code is not moved.

**Re-scope (2026-12-09, user):** the planned refactor (moving Emoji, Link and Fields into tool modules, T4 to T7) and its Stryker before-and-after check are dropped, and the component files are taken out of mutation testing (T21). Reason: a Stryker run on `bds-text-editor.tsx` alone is 1,149 mutants and several hours, and it swapped the 18 GB machine (T1 findings). Moving Link into the contract is reconsidered in phase 3, when it becomes an anchor in `html`.

**JSDoc gate:** every task that declares a `@Prop`, `@Event` or `@Method` keeps JSDoc to 1–2 consumer-facing sentences, per `ai-docs/guidelines/jsdoc-template.md`. No JSDoc in type or interface files.

**Design gate (no Figma):** no Figma designs exist or will be requested for v3. Styling tasks replace the Figma pull with a **reference pass** over existing Boreal selected states and get approved in Storybook (design doc, F8).

**Modern Web Guidance Gate:** applied (2026-12-10, after T12; T14 carries the block, T13 searched and found no guide) — entries in `ai-docs/guidelines/modern-web-patterns.md`. Tasks T2–T12 predate the gate and are not revisited.

**Wrapper parity:** the editor is an established component, so tasks that add consumer-visible behaviour re-check React and Vue in T19 (consolidated, pack pipelines). T19 also re-runs a regression pass on the core tools.

---

## Files to create / modify

Paths are relative to `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/` unless they start with `packages/` or `apps/`.

| File | Notes |
| --- | --- |
| `tools/types.ts` | New — add-on tool contract and context types (no JSDoc) |
| `tools/registry.ts` | New — core ids (allowed in every format), add-on lookup, allowed-format check; `parseToolbar` delegates id validation to it |
| `tools/toolbar-state.ts` | New — per-transaction active/enabled snapshot of add-on tools, compared before re-render |
| `tools/marks/mark-tool.tsx`, `tools/marks/marks.ts` | New — mark-tool factory and the Bold, Italic, Strikethrough, Code definitions |
| `formats/index.ts`, `formats/text.ts`, `formats/whatsapp.ts` | New — format registry; `text` wraps `helpers/serializer.ts` and `helpers/counter.ts`; WhatsApp parse, serialize, count |
| `tools/__test__/*.spec.ts`, `formats/__test__/*.spec.ts` | New — pure specs per add-on tool and per format (T16) |
| `bds-text-editor.tsx` | Modify — `format` prop, add-on rendering in `renderTool`, toolbar-state wiring; core tools unchanged |
| `bds-text-editor.scss` | Modify — pressed look, strikethrough text button, formatted text in the editable area |
| `types/enum.ts`, `types/types.ts`, `types/ITextEditor.ts` | Modify — `TEXT_EDITOR_FORMAT`, new tool ids, `format` on the interface |
| `utils/constants.ts` | Modify — new `labels` keys for the four mark tools |
| `helpers/schema.ts` | Modify — keep `textEditorSchema`; add a schema builder for formats with marks |
| `helpers/plugins/index.ts`, `helpers/plugins/plain-paste.ts` | Modify — per-format paste parsing; add-on keymaps |
| `__test__/bds-text-editor.format.spec.ts`, `__test__/bds-text-editor.marks.spec.ts`, `__test__/bds-text-editor.emoji-limit.spec.ts` | New — orchestration specs (T15) |
| `packages/boreal-web-components/src/components/actions/bds-button/bds-button.tsx` | Modify — live `aria-pressed` forwarding |
| `packages/boreal-web-components/src/components/actions/bds-button/__test__/bds-button-aria-pressed.spec.ts` | New — forwarding specs (T9) |
| `apps/boreal-docs/src/stories/forms/bds-text-editor/bds-text-editor.stories.ts`, `.mdx` | Modify — WhatsApp format stories and docs |
| `apps/boreal-docs/src/stories/actions/bds-button/bds-button.mdx` | Modify — accessibility note on `aria-pressed` |
| `ai-work/testing/failure-modes/bds-text-editor.md` | Modify — rows for the WhatsApp format; FM-TE-25 covered |
| `packages/boreal-web-components/src/index.html` | Local only — QA scenarios, never committed |

---

## Progress

| Task | Status |
| --- | --- |
| T1 Branch and baseline | done (editor Stryker run dropped, see T1b) |
| T1b Editor Stryker baseline | dropped (2026-12-09) |
| T2 Add-on tool contract and registry | done |
| T3 Toolbar state snapshot | done |
| T4 Fields tool module | dropped (2026-12-09) |
| T5 Link tool module and controller | dropped (2026-12-09) |
| T6 Emoji tool module and controller | dropped (2026-12-09) |
| T7 Refactor verification | dropped (2026-12-09) |
| T8 `bds-button` live `aria-pressed` forwarding | done |
| T9 `bds-button` unit tests | done |
| T10 Format mechanism and `format` prop | done |
| T11 WhatsApp format module | done |
| T12 Mark tools and toolbar state | done |
| T13 WhatsApp paste | pending |
| T14 Pressed look and mark styles | pending |
| T15 Editor unit tests for phase 1 | pending |
| T16 Pure specs per tool and format | pending |
| T17 JSDoc audit | pending |
| T18 Stories and MDX | pending |
| T19 QA: browsers, screen readers, React and Vue, WhatsApp rendering | pending |
| T20 Bundle check | pending |
| T21 Mutation testing (helper and new units) | pending |
| T22 Failure-modes catalog and plan wrap-up | pending |
| T23 Unique `aria-describedby` ids in `bds-tooltip` | done (committed) |
| T24 Re-announce repeated limit refusals | pending (follow-up) |
| T25 Keep disabled toolbar buttons keyboard-reachable | deferred (own ticket) |

---

## Block A — Baseline and add-on foundation (core tools unchanged)

### Task 1: Branch and baseline

**Status:** done (2026-12-07). The `bds-text-editor.tsx` Stryker run was first deferred as T1b, then dropped with the refactor (2026-12-09).
**Executor:** main thread
**Files:** none in source (results recorded in this plan)

**Results (2026-12-07):**

- Branch `feat/EOA-22368-bds-text-editor-v3-phase-1` from `develop`; `git log -1`: `1b88ed36 chore(release): * release @pxglobal/boreal-vue v0.18.1`.
- `bds-text-editor.tsx`: 1,369 lines; 14 `@State()`.
- Specs (`src/components/forms/bds-text-editor` and `bds-emoji-picker`, `--max-workers=2`): 24 suites, 1,615 tests, all passing.
- Coverage, whole editor folder: statements 97.6%, branches 91.54%, functions 96.39%, lines 98.01%. Per file (branches hit/total): `bds-text-editor.tsx` 350/370; `helpers/counter.ts` 23/24; `helpers/schema.ts` 7/8; `helpers/serializer.ts` 35/39; `helpers/plugins/plain-paste.ts` 34/35; the other helpers are 100%. Lines are 100% everywhere.
- Size, production `stencil build --prod` (node v22.22.2; `.node-version` asks for 22.23.3, not installed under fnm): `dist/esm/bds-text-editor.entry.js` 622,475 bytes, 147,114 gzipped (`gzip -9`), which matches the EOA-21589 T17 figure. The lazy-build chunk `www/build/p-2a530bcb.entry.js` is 246,619 bytes, 73,359 gzipped. Compare T20 against the same two files.
- Stryker baseline (local-only branch `local/mutation-testing-EOA-22368`, `concurrency: 2`, `coverageAnalysis: 'perTest'`; per-unit table and the resume steps are in `ai-work/qa/mutation-reports/mutation-bds-text-editor-EOA-22368-baseline.md`):
  - `helpers/counter.ts` 86.96% (69 mutants, 8 survived, 1 no coverage)
  - `helpers/plugins/limit.ts` 100% (30 mutants)
  - `helpers/plugins/plain-paste.ts` 91.23% (114 mutants, 9 survived, 1 no coverage)
  - `helpers/serializer.ts` 96.1% (77 mutants, 2 survived, 1 no coverage, 7 timed out)
  - `bds-text-editor.tsx`: not measured (29 of 1,149 mutants were tested before the run was paused; dropped, see T1b).

**Acceptance criteria:**

- Branch created as stated in the header; `git log -1` recorded here.
- Baseline recorded under Results above, measured with the commands T20 reuses:
  - `bds-text-editor.tsx` line count (1,369 on 2026-12-04) and the editor's `@State()` count (14).
  - Full editor and picker spec run: number of suites and tests, all passing.
  - Coverage for `bds-text-editor.tsx` and `helpers/`.
  - Gzipped size of the `bds-text-editor` entry chunk from a production `stencil build` (about 147 kB in EOA-21589 T17).
- Stryker baseline on the editor units only (`bds-text-editor.tsx`, `helpers/serializer.ts`, `helpers/counter.ts`, `helpers/plugins/limit.ts`, `helpers/plugins/plain-paste.ts`), run on the local-only `local/mutation-testing` branch per `.agents/memory/mutation-testing-workflow-decisions.md` (one config per unit, `concurrency: 2`). Scores recorded; survivors are not fixed here (T21 closes them). The `bds-text-editor.tsx` run was dropped (see T1b); the other four units are done.

**Manual test:** N/A — measurement task; the recorded numbers are the output.

**Commit:** N/A — no source change.

### Task 1b: Editor Stryker baseline

**Status:** dropped (2026-12-09, user). It existed only for T7's before-and-after comparison, which went with the refactor. The 29 saved results and the resume steps stay in `ai-work/qa/mutation-reports/mutation-bds-text-editor-EOA-22368-baseline.md` in case the component is mutation-tested later.

### Task 2: Add-on tool contract and registry

**Status:** done (2026-12-09)
**Executor:** @frontend-subagent
**Files:**

- `tools/types.ts` (create)
- `tools/registry.ts` (create)
- `types/enum.ts`, `types/types.ts` (modify)
- `bds-text-editor.tsx` (modify — `parseToolbar` delegates id validation to the registry)

**Utility discovery:** searched `src/utils/`, `src/types/`, `src/mixins/` and the editor folder for an existing registry or plugin contract ("registry", "tool", "plugin", "contract"). Only the editor's own `TEXT_EDITOR_TOOL` enum and `parseToolbar`/`toolSegments` methods exist; no shared abstraction fits.

**Integration research pass:**

- [x] Call sites: `parseToolbar()` runs in `componentWillLoad` and `onToolbarChange`; `toolSegments` feeds `renderToolbar`. Only id validation moves into the registry; both methods stay on the component, and `onToolbarChange` still re-parses and re-renders.
- [x] Warnings: today's unknown-id warning keeps its scope and wording; the new "not allowed in this format" warning follows the same style.
- [x] Default/empty state: `toolbar=''` renders no built-in tools; a toolbar with only dividers renders nothing; keep both.

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- The contract is for add-on tools: `id`, `formats` (the formats the tool is allowed in), optional schema contribution (marks, nodes), optional `plugins(context)`, optional `isActive(state)` and `isEnabled(state, context)`, and `render(context)`. The render context gives a tool merged labels, editability, a way to run a command and return focus to the editor, and the editor's limit check.
- Core ids (`emoji`, `link`, `fields`) are a static list in the registry, allowed in every format; their rendering stays in the component.
- `TEXT_EDITOR_TOOL` gains `BOLD`, `ITALIC`, `STRIKETHROUGH`, `CODE` (`bold`, `italic`, `strikethrough`, `code`); `TEXT_EDITOR_FORMAT` (`text`, `whatsapp`) is added with its `TextEditorFormat` type. `DIVIDER` stays `|`.
- The registry resolves a `toolbar` string for a given format into segments: unknown ids and ids not allowed in the format are dropped with one `Logger` warning each.
- No visible behaviour change: no add-on is registered yet, and every existing spec passes with no assertion change.

**Results (2026-12-09):**

- Call sites: reflected; `parseToolbar` and `toolSegments` stay on the component, `parseToolbar` calls `resolveToolbarTools(toolbar, 'text', warn)` (the `format` prop arrives in T10). Warnings: reflected; the unknown-id text and `LOGGER_SCOPE` are unchanged, and the registry takes an injected `warn`. Empty state: no gap found. No other file consumes `TEXT_EDITOR_TOOL`.
- `ADD_ON_TOOLS` is an empty list that T12 fills; the registry functions take an optional add-on list so T16 can inject add-ons. `bold`, `italic`, `strikethrough` and `code` warn as unknown until then.
- ESLint and Prettier clean on the touched files. `tsc --noEmit` reports 21 errors, all in untouched spec files of `bds-tab-group`, `bds-tab`, `bds-dialog`, `bds-popover` and `bds-tooltip`; none in the editor folder.
- Editor specs (`--max-workers=2`): 24 suites, 1,615 tests passing, no spec changed.

**Manual test:** N/A — types and a pure module; validated with `tsc` and the existing specs (all pass).

**Commit:** `refactor(web-components): EOA-22368 add text editor add-on tool contract and registry`

### Task 3: Toolbar state snapshot

**Status:** done (2026-12-09)
**Executor:** @frontend-subagent
**Files:**

- `tools/toolbar-state.ts` (create)
- `bds-text-editor.tsx` (modify)
- `helpers/editor-adapter.ts`, `types/types.ts` (modify — optional `onStateChange` hook; the adapter only reported doc changes, so selection-only updates were invisible)

**Integration research pass:**

- [ ] Where it runs: the snapshot is computed in the component's transaction path (`handleDocChange` and selection-only updates) for add-on tools only; core tools are not part of it.
- [ ] Render count: commit `d8ee8a83` reduced re-renders on focus, emoji pick and blur. The snapshot must not add a render per transaction: the component re-renders only when an active or enabled flag changes.
- [ ] Group keys and DOM: the toolbar keeps its `group-${index}-${tools}` keys (follow-up §6) and renders the same DOM for every existing `toolbar` value.

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- `toolbar-state` computes, per transaction, the active and enabled flags of the rendered add-on tools and exposes one snapshot; the component re-renders only when the snapshot changes (no add-on exists yet, so no extra render happens in this task).
- Existing specs pass with no assertion change.

**Manual test _(required — not waiveable)_:**

Playground scenarios in `packages/boreal-web-components/src/index.html`:

- Scenario 1: editors with `toolbar` set to `'emoji,link'`, `'emoji,link,|,fields'`, `''` and `'link,unknown'`, with fields.

Run `pnpm dev:components` and validate:

- [ ] Given each scenario, when the page loads and text is typed and selected, then the toolbar matches the same scenario on `develop`. Pass: same buttons, order and dividers; one warning for `unknown`; no extra renders visible in the Stencil dev tools or console.

**Results (2026-12-09):**

- Specs (`--max-workers=2`): 24 suites, 1,615 tests passing, none changed. ESLint and Prettier clean; `tsc --noEmit` shows only the 21 errors in unrelated specs.
- Scratch spec (deleted): with no add-on, selection-only moves cause 0 renders; with a fake add-on, a flipped flag causes exactly 1 render and unchanged flags cause 0.
- Manual test in Chromium: `emoji,link` shows emoji and link; `''` renders no toolbar; `link,unknown` shows link and one `unknown` warning; `emoji,link,|,fields` shows emoji, link, divider, fields; typing, selection and the three popovers behave; no console errors; no toolbar DOM mutations while typing or selecting. The plan's original string `emoji,link|fields` was wrong (`|` is a divider only as its own entry), so it was corrected. Not verified: a side-by-side run on `develop` (compared with its parser source instead), a mouse drag-select, a direct render count, WebKit.
- Playground section `toolbar-state-t3` stays in `src/index.html` (never committed).

**Commit:** `refactor(web-components): EOA-22368 add toolbar state snapshot to bds-text-editor`

### Task 4: Fields tool module

**Status:** dropped (2026-12-09, user): Fields stays a core tool in the component.

### Task 5: Link tool module and controller

**Status:** dropped (2026-12-09, user): Link stays a core tool in the component. Reconsider in phase 3, when Link becomes an anchor in `html`.

### Task 6: Emoji tool module and controller

**Status:** dropped (2026-12-09, user): Emoji stays a core tool in the component. FM-TE-25 is still covered by T15's `emoji-limit` spec.

### Task 7: Refactor verification

**Status:** dropped (2026-12-09, user): there is no refactor to verify. The core-tool regression pass moves into T19.

---

## Block B — `bds-button` toggle state

### Task 8: `bds-button` live `aria-pressed` forwarding

**Status:** done (2026-12-09); VoiceOver passed (user)
**Executor:** @frontend-subagent
**Files:** `packages/boreal-web-components/src/components/actions/bds-button/bds-button.tsx` (modify)

**Utility discovery:** `inheritAttributes` (`src/utils/a11y/attributes.ts`, used by `bds-card`) copies an attribute once in `componentWillLoad` and removes it from the host. Partial fit: it handles the initial value but loses later changes. Gap handling: reuse it for the initial read, and add a host `MutationObserver` for later changes (filtered to `aria-pressed`), disconnected in `disconnectedCallback`. Do not change `inheritAttributes` itself (shared by `bds-card`, which overrides the value from its `selected` prop).

**Integration research pass:**

- [ ] Call sites: `bds-button` is used across the library; the change must be inert when the host has no `aria-pressed` (no attribute rendered on the inner button, no observer work beyond the filtered callback).
- [ ] Boundary: values other than `true`, `false` and `mixed` are passed through as given (ARIA allows `true`, `false`, `mixed`, `undefined`); removing the host attribute removes it from the inner button.
- [ ] Host cleanup: the attribute is removed from the host after it is read, so it is never on an element with no role. The observer must not loop on its own removal.
- [ ] Existing members: `componentWillLoad`, `componentDidLoad` and `disconnectedCallback` already exist (lines 108, 115, 209); extend them, do not duplicate.
- [ ] No new `@Prop`, no new visual state, no style change.

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- Setting, changing and removing `aria-pressed` on the host at any time is reflected on the inner `<button>` within the same render cycle.

**Manual test _(required — not waiveable)_:**

- Scenario: three icon `bds-button`s with `label` set; a playground script toggles `aria-pressed` on the second every second; the third never has it.
- [ ] Given the page, when the attribute toggles, then the inner `<button>` of the second follows and its host has no `aria-pressed`. Pass: DevTools shows the attribute only on the inner button.
- [ ] Given VoiceOver on the second button, then it is announced as a toggle button with its state. Pass: "selected"/"not selected" (or the platform equivalent) follows the toggle.

**Results (2026-12-09):**

- Decision (user, option 1): removal of the attribute after the first read is not supported. `removeAttribute('aria-pressed')` on an already-stripped host raises no mutation record, so the inner button keeps its last value. Set, change, and set-then-remove in the same task are supported. T9 documents this; T12 marks always render `'true'` or `'false'`, never `undefined`.
- Added `connectedCallback` (re-observes on reconnect); `componentWillLoad` and `disconnectedCallback` extended; no new `@Prop`, no style.
- Specs: `bds-button` 16 suites, 133 tests, and the editor 24 suites, 1,615 tests, all passing and unchanged. ESLint and Prettier clean; `tsc --noEmit` shows only the 21 unrelated errors. A scratch spec (9 cases) and a jsdom real-observer check passed.
- Chromium manual test (playground section `button-aria-pressed-task8`): host `aria-pressed` null in all 271 sampled frames; inner button followed `false`, `true`, `mixed` within one frame (13-17 ms); initial value landed; buttons without the attribute never had it; click, Enter and Space still emit `bdsClick`; the cycle survived a DOM move; no console errors.
- VoiceOver: passed (user, 2026-12-09). Not run: WebKit.

**Commit:** `fix(web-components): EOA-22368 forward aria-pressed from bds-button host to its button`

### Task 9: `bds-button` unit tests

**Status:** done (2026-12-09)
**Executor:** @testing-subagent
**Files:** `packages/boreal-web-components/src/components/actions/bds-button/__test__/bds-button-aria-pressed.spec.ts` (create)

**Unit tests to cover:**

- `aria-pressed` set before load is on the inner button and not on the host.
- A later set, change (`true` → `false` → `mixed`) and removal is mirrored.
- A button without the attribute renders no `aria-pressed` and keeps every existing spec green.
- The observer is disconnected on `disconnectedCallback` (no update after removal from the DOM).
- Documented limitation: removing the host attribute after the first read is not mirrored; a spec pins that the inner button keeps its last value.
- Coverage-phase only (≥80%); mutation testing deferred to T21.

**Results (2026-12-09):** `bds-button-aria-pressed.spec.ts` has 26 tests in six groups (before load, without the attribute, observer wiring, after load, removal from the DOM, reconnect), using a fake `MutationObserver` that wraps the host's `setAttribute`/`removeAttribute` and delivers records by microtask. `src/components/actions/bds-button` (this path also matches the group and split suites): 17 suites, 159 tests passing. `bds-button.tsx` coverage: 97% statements, 95.45% branches, 100% functions, 98.85% lines; the only uncovered line is the existing `warnIfNoForm` warning. ESLint and Prettier clean. A break-the-source check was not run (source edits were out of scope); T21 covers it.

**Manual test:** N/A — validated via `pnpm test` and the coverage report.

**Commit:** `test(web-components): EOA-22368 cover bds-button aria-pressed forwarding`

---

## Block C — Formats and the WhatsApp output

### Task 10: Format mechanism and `format` prop

**Status:** done (2026-12-09)
**Executor:** @frontend-subagent
**Files:**

- `formats/index.ts`, `formats/text.ts` (create)
- `helpers/schema.ts`, `helpers/insertion.ts`, `bds-text-editor.tsx`, `types/ITextEditor.ts`, `types/enum.ts`, `types/types.ts` (modify; `schema.ts` and `enum.ts` needed no change, `insertion.ts` takes the format's `count` in `fitsWithinLimit`)

**Integration research pass:**

- [ ] Call sites of `parse(..., textEditorSchema)`, `serialize` and `countCharacters` in the component: lines 315 (`onFieldsChange`), 361–362 (`onValueChange`), 457 and 464 (`handleDocChange`), 871–872 (`measure`), 884 (`mountEditor`). All go through the active format module.
- [ ] `textEditorSchema` stays exported and identical: the serializer, counter, insertion and plugin specs import it directly.
- [ ] Limit plugin: `createLimitPlugin` already accepts a `count` strategy; pass the active format's `count` instead of changing `limit.ts`.
- [ ] Default/empty state: `format` defaults to `'text'`; an unknown value warns once through `Logger` and behaves as `'text'`.
- [ ] Reactivity: `format` is meant to be set once; a runtime change rebuilds the schema, plugins and tools and re-parses the current `value` (ADR 0026 §1), without firing `bdsChange`, `bdsInput` or `valueChange` when the serialised value is unchanged.
- [ ] Default toolbar: when the `toolbar` attribute is not set, `'text'` keeps `'emoji,link'` and `'whatsapp'` uses `'emoji,link,|,bold,italic,strikethrough,code'`. Decide how "not set" is detected (for example, a `toolbar` default of `undefined` resolved per format) and confirm it does not change the documented `'emoji,link'` default for existing consumers or the generated React and Vue types.
- Decision (user, 2026-12-09): option B. `toolbar` has no built-in default and resolves per format (`'text'` → `'emoji,link'`, `'whatsapp'` → `'emoji,link,|,bold,italic,strikethrough,code'`). Done in T12, where the first mark tools land; T10 keeps `'emoji,link'`. T12 changes `basics.spec.ts` `defaults toolbar to emoji and link` (the only assertion change in phase 1), the `@default` JSDoc, the MDX line and the story `defaultValue`.
- Decision (user, 2026-12-09): the unknown-`format` warning stays on `Logger` (once per distinct value, `el.format` unchanged), not `validatePropValue`. `fitsWithinLimit` in `helpers/insertion.ts` takes the format's `count` (extra file, accepted).

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- New prop:

  | Name     | Type                                        | Default  | Reflect | Description                    |
  | -------- | ------------------------------------------- | -------- | ------- | ------------------------------ |
  | `format` | `TextEditorFormat` (`'text' \| 'whatsapp'`) | `'text'` | no      | The output written to `value`. |

- JSDoc on every `@Prop`/`@Event`/`@Method` this task adds is 1–2 sentences, consumer-facing only (what it does / what the consumer sees or receives) — never internal implementation details. Matches `ai-docs/guidelines/jsdoc-template.md`'s own worked examples.
- With `format="text"` (or unset) nothing changes: every existing spec passes with no assertion change.
- `format="whatsapp"` with no WhatsApp module yet falls back to text behaviour behind the registry (T11 plugs in).

**Manual test _(required — not waiveable)_:**

- Scenario 1: an editor without `format`, one with `format="text"`, one with `format="nope"`.
- Scenario 2: a button that switches an editor between `text` and `whatsapp` at runtime.
- [ ] Given scenario 1, then all three behave as v2 and `nope` logs one warning. Pass: identical behaviour.
- [ ] Given scenario 2, when the format switches, then the value is kept and no change event fires. Pass: event log empty; value identical.

**Results (2026-12-09):**

- Added `formats/text.ts` and `formats/index.ts` (`whatsapp` points at the text module until T11), `TextEditorFormatModule`, the `format` prop with a `@Watch`, and routing of every parse, serialize and count call through the active format; the limit plugin and `fitsWithinLimit` take the format's count. Unknown `format` warns once per distinct value through `Logger` and resolves to `text`; `el.format` keeps the consumer's value (decision: not `validatePropValue`). A runtime switch re-parses `value` without firing `bdsChange`, `bdsInput` or `valueChange` unless the serialised string changes; it remounts only when a format has a different schema (T11).
- Specs: editor and picker folders, 24 suites and 1,615 tests passing with no assertion change; ESLint and Prettier clean; `tsc --noEmit` shows only the 21 unrelated errors. A scratch spec (6 cases) was deleted.
- Default toolbar: decided option B (per-format default, `toolbar` loses its built-in default); done in T12, see its acceptance criteria. ADR 0026 and its Confluence page (ADR-0021) amended for the divider syntax.
- Chromium manual test (playground section `format-prop-t10`): the three editors behave the same (typing, emoji, link, fields, counter and limit); `format="nope"` logs one warning and `el.format` still reads `'nope'`; five text/whatsapp switches keep `el.value` identical, log no events, and typing still works. Not verified: caret position across a switch, WebKit.

**Commit:** `feat(web-components): EOA-22368 add format prop to bds-text-editor`

### Task 11: WhatsApp format module

**Status:** done (2026-12-09). Pre-check done: inline code is a single backtick (`` `text` ``); block monospace is three backticks and stays out of scope. The help page (https://faq.whatsapp.com/en/general/26000002) says nothing about whitespace next to markers, line breaks, nesting or an escape for literal markers, so those ADR rules stay as written. Literal-marker decision (2026-12-09, user ran the real-client check on web and iPhone): option 1. `insertText()` and hand-typed markers stay literal while editing and may read back as formatting after a reload; accepted and documented (MDX, ADR 0026 note). No zero-width characters or look-alike swaps (lossy, changes the value). Parser rule: boundary-aware (see Observed WhatsApp behaviour). A T15 spec pins `insertText("*hi*")`.
**Executor:** @frontend-subagent
**Files:** `formats/whatsapp.ts` (create), `formats/index.ts`, `helpers/schema.ts`, `helpers/serializer.ts`, `helpers/counter.ts`, `types/types.ts` (modify; the last three only export helpers and add internal types)

**Pre-check:** confirm the inline-code marker against WhatsApp's help page (https://whatsapp.com/faq/en/general/26000002) and record it in this task's status line before writing the module.

**Observed WhatsApp behaviour (2026-12-09, WhatsApp web and iPhone, same results on both; user screenshot):**

- `a*b*c` and `my_file_name_v2` render literally: a marker inside a word does not format. A URL with underscores stays literal and is auto-linked.
- `see ~user and ~tilde~ done` strikes "user and ~tilde": an opening marker is followed by non-space, a closing marker is preceded by non-space, and a marker that fails that test (the middle `~`, preceded by a space) is skipped as literal inside the pair.
- `* not bold *` renders a bullet, then "not bold *": a line starting with `* `, `- `, `N. ` or `> ` becomes a list item or quote at the recipient. Lists and quotes are a non-goal (ADR 0026), so this is documented, not handled.
- Not tested: Android, markers next to punctuation (`(*a*)`, `*a*,`), nesting, markers across line breaks. The parser keeps the boundary rule below as one table-driven definition so a later finding changes one place.

**Parser rule (all four marks):** an opening marker must be at the start of a paragraph or follow whitespace or punctuation, and be followed by non-whitespace; a closing marker must follow non-whitespace and be followed by the end of the paragraph, whitespace or punctuation. A marker that fails the test stays literal text.

**Utility discovery:** reuse `indexFields`, `normalizeLineBreaks` and the token matcher in `helpers/serializer.ts` for fields and line breaks, and `countGraphemes`/`fieldLength` in `helpers/counter.ts` for counting. If the token matcher is private, export it rather than copying it.

**Acceptance criteria (ADR 0026 §3–4):**

- Schema: the text schema plus marks `bold`, `italic`, `strikethrough`, `code`; `code` excludes the other marks; field chips can carry marks.
- `serialize`:
  - writes `*`, `_`, `~` and the confirmed inline-code marker directly against the text;
  - moves whitespace at the edge of a formatted range outside its markers;
  - closes formatting before each paragraph break and reopens it after;
  - nests in a fixed order, outermost first: bold, italic, strikethrough; code alone;
  - writes a field token inside formatting (`*{{1}}*`).
- `parse` (`value`):
  - a pair of the same marker that touches text at both ends becomes the mark; nested pairs become stacked marks;
  - an unpaired or detached marker stays literal text;
  - field tokens are matched as in the text format, inside or outside formatting.
- `count`: graphemes of the serialised value plus field weights (markers count as one character each).
- Round trip: `serialize(parse(x)) === x` for every canonical value (one already written by `serialize`); non-canonical input is normalised on load without firing change events (same rule as the text format's line breaks).
- Literal markers (gap in ADR 0026, found 2026-12-09): text inserted by `insertText()` or typed by hand stays literal (§4, §7), but it serializes to the same characters, so `insertText("*hi*")` becomes bold the next time the value is loaded. WhatsApp has no escape character. Decide with the user before writing the module whether this is accepted and documented (MDX and ADR 0026 note) or handled another way, and record the decision in this task's status line. A T15 spec pins the chosen behaviour.

**Manual test:** N/A — pure module; validated in T16 with table-driven specs. A smoke check in the playground: `format="whatsapp"` with `value="Hi *there* _you_ ~old~"` renders the three marks.

**Results (2026-12-09):**

- `formats/whatsapp.ts` (302 lines) with one marker table and one boundary definition; `whatsappSchema` (marks `bold`, `italic`, `strikethrough`, `code`; `code` excludes the others); `FORMAT_MODULES.whatsapp` points at it. Parsing pairs an opener with the nearest eligible closer (nesting by recursion); backtick spans resolve first and are raw; a field chip counts as a word character at boundaries.
- ESLint and Prettier clean; `tsc --noEmit` shows only the 21 unrelated errors; the editor and picker folders pass (24 suites, 1,615 tests, no assertion change). A 95-case scratch table and a 20,000-string fuzz run passed and were deleted; the cases are the seed for T16. `insertion.ts` still builds nodes without marks.
- Smoke check in Chromium (playground section `whatsapp-t11`, six scenarios): marks render for `Hi *there* _you_ ~old~`; `a*b*c`, `my_file_name_v2` and the URL stay literal; `see ~user and ~tilde~ done` strikes `user and ~tilde`; a field chip inside bold and literal `*x*` inside code work; the counter reads 5/12 and typing stops at 12 serialised characters; the `text` control stays literal; no events on load, no errors. Field tokens are the bare token (`first_name`), not `{{first_name}}`; the braces seen in scenario 4 were a playground authoring slip. Not verified: WebKit.
- Out of scope, carried to later tasks: paste plugin and `truncateToSpace` drop marks (T13); caret and toolbar are T12; styling is T14.

**Commit:** `feat(web-components): EOA-22368 add whatsapp output format to bds-text-editor`

### Task 12: Mark tools and toolbar state

**Status:** done (2026-12-09)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:**

- `tools/marks/mark-tool.tsx`, `tools/marks/marks.ts` (create)
- `tools/registry.ts`, `tools/toolbar-state.ts`, `helpers/plugins/index.ts`, `utils/constants.ts`, `types/types.ts`, `bds-text-editor.tsx` (modify)

**Integration research pass:**

- [ ] Rendering: `renderTool` keeps its three core branches; any other id renders through the registry's add-on `render`. Group keys and dividers unchanged.
- [ ] Core tools inside formatted text: Emoji, Link and Fields insert through the same path as `insertText()`/`insertField()`, so they insert unformatted (ADR 0026 §7); confirm and record.
- [ ] Keymaps: the mark tools' shortcuts are added after the history keymap and before `baseKeymap`; they must not shadow `Alt+F10` (toolbar), `Esc` or the history shortcuts. `Mod-B`, `Mod-I`, `Mod-Shift-X`, `Mod-E`.
- [ ] Limit: toggling a mark adds markers, so the limit plugin can refuse it; a refused toggle triggers the existing `onLimitBlocked` announcement and leaves the selection unchanged.
- [ ] Stored marks: toggling with an empty selection sets stored marks for the next typed text; `insertText()` and `insertField()` stay unformatted (ADR 0026 §7) — confirm `helpers/insertion.ts` builds nodes without marks.
- [ ] Readonly and disabled: mark buttons follow the existing toolbar rules (hidden when readonly, disabled when disabled).
- [ ] Pressed value: mark buttons always render `aria-pressed` as `'true'` or `'false'`, never `undefined`. `bds-button` cannot see the host attribute being removed after its first read (T8 decision), so a mark button must never rely on removal to clear its state.
- [ ] Render count: the toolbar-state snapshot from T3 now changes when the cursor enters or leaves formatted text; confirm one render per change and none otherwise.

**Acceptance criteria:**

- Default toolbar (T10 decision, option B): `toolbar` loses its built-in default and resolves per format (`'text'` → `'emoji,link'`, `'whatsapp'` → `'emoji,link,|,bold,italic,strikethrough,code'`); `toolbar=""` still hides the built-in tools. The `basics.spec.ts` assertion `defaults toolbar to emoji and link` changes to match; the `@default` JSDoc, the MDX line and the story `defaultValue` state the per-format defaults; `ITextEditor.toolbar` becomes optional.

- Every row above is reflected here or noted "no gap found".
- One factory builds the four tools; each is allowed only in `whatsapp` (phase 2 adds `html`).
- Each button is an icon `bds-button` named by its `labels` key and showing its shortcut in its tooltip; Bold `bold-font`, Italic `italics-font`, Code `code`; Strikethrough is a text button with a struck-through "S" until the glyph exists (icon decision, design doc Part 3). The new icon names are added to `ICONS` in `src/utils/constants/common/Icons.ts`.
- New `TextEditorLabels` keys with English defaults: `bold` ("Bold"), `italic` ("Italic"), `strikethrough` ("Strikethrough"), `code` ("Code"), and `formatting` ("Formatting") for the group name. No version labels in the text.
- `isActive` is true when the selection (or the stored marks at a collapsed cursor) carries the mark; the editor sets `aria-pressed="true"`/`"false"` on the tool's `bds-button` (forwarded by T8).
- Clicking a button applies or removes the mark on the selection and returns focus to the editor with the selection kept.

**Manual test _(required — not waiveable)_:**

- Scenario: `format="whatsapp"`, no `toolbar` attribute, `charCount` 40, a live readout of `value` under the editor.
- [ ] Given a selected word, when Bold is clicked, then it renders bold, the readout shows `*word*` and the button reads pressed. Pass: all three.
- [ ] Given the cursor inside bold text, then Bold is pressed; outside, it is not. Pass: state follows the cursor.
- [ ] Given `Mod+B`, `Mod+I`, `Mod+Shift+X`, `Mod+E` on a selection, then each mark toggles. Pass: readout matches.
- [ ] Given 1 character left and a selected word, when Bold is clicked, then nothing changes and the limit announcement fires. Pass: value unchanged.
- [ ] Given `toolbar="emoji,link,bold"` with `format="text"`, then `bold` is ignored with one warning. Pass: no Bold button.

**Results (2026-12-09):**

- Implementation: `tools/marks/marks.ts` and `tools/marks/mark-tool.tsx` (one factory, four tools, formats `['whatsapp']`); registry, `tools/types.ts` (render context with `active` and `enabled`), `helpers/plugins/index.ts` (add-on keymaps after history, before `baseKeymap`; keys bound only when the tool is in the resolved toolbar), labels, icons (`bold-font`, `italics-font`, `code`, verified against the live icon stylesheet; no strikethrough glyph, so a struck "S" text button), the per-format default toolbar (option B: the format default applies only while `toolbar` was never assigned), docs lines (story `defaultValue`, MDX default sentence). `limit.ts` needed no change: mark-only transactions are already filtered because the count includes markers.
- Bug found and fixed: `buildFieldInsertion` used `replaceSelectionWith(node)`, which inherits marks, so fields inserted inside bold became bold (ADR 0026 §7). Fixed with `replaceSelectionWith(node, false)` in `helpers/insertion.ts`.
- Existing specs changed (user approved 2026-12-09): `basics.spec.ts` `defaults toolbar to emoji and link` now asserts the resolved toolbar; `ignores unknown tool ids and warns for each one` now uses `underline,link,strike` (the old ids became known tools); `labels.spec.ts` gained five Spanish strings. Editor and picker folders: 24 suites, 1,615 tests passing; `tsc --noEmit` back to the 21 unrelated errors.
- Chromium manual test (playground section `mark-tools-t12`): default toolbar and "Formatting" group name; toggles keep focus and selection (mouse, Space, Enter); `aria-pressed` on the inner button only; state follows the cursor; stored marks; four shortcuts, undo/redo, `Alt+F10` and `Escape` intact; `text` ignores `bold` with one warning; `toolbar="emoji,link"` leaves `Mod-b` free; `toolbar=""` renders no toolbar; readonly hides, disabled disables; limit refusal keeps value and selection; Emoji, Link and Fields insert outside the bold. Tooltips: `Bold (⌘B)` style text, above the button, closes on mouse-out and `Escape`, does not intercept the click. WebKit: toggle, Space and cursor state pass.
- Findings: (1) `toolbarSnapshot` changed during `componentDidLoad` triggers a Stencil dev warning x5 once add-ons exist: fix in T12 by setting the initial snapshot before first render; (2) `bds-tooltip` repeats `id="tooltip-content"` across instances, so `aria-describedby` on the mark buttons resolves to the first tooltip on the page: see T23; (3) repeated limit refusals do not re-announce: see T24; (4) Strikethrough button is 31px wide against 34px icon buttons: folded into T14; (5) WebKit hover on tooltips unconfirmed: folded into T19.
- Not verified: render count (needs source instrumentation; covered by T15 specs), VoiceOver (user), Firefox, native `Mod+E` and `Mod+Shift+X` conflicts (T19).

**Follow-up fixes after QA and the user's VoiceOver pass (2026-12-09):**

- `toolbarSnapshot` dev warning fixed: the initial snapshot is computed in `componentWillLoad` from a headless state; one render on load for both formats.
- Duplicate speech ("Italic Italic (⌘I)") diagnosed: the name was already the label only; the tooltip's auto `aria-describedby` added the description. The mark tooltips are now `<bds-tooltip manual>` driven by host hover and focus events, so no `aria-describedby`; the shortcut is exposed through `aria-keyshortcuts` on the inner button. `bds-button` now forwards `aria-keyshortcuts` (read once at load, host attribute removed; user accepted) with its own spec. Disabled mark buttons still show the tooltip on hover: tracked in T14.
- Toggle announcements: a mark toggle announces "Bold on" or "Bold off" through the existing live region (new labels `formatOn`, `formatOff`; cleared then set next frame so identical messages re-announce; refused toggles announce only the limit message; cursor moves announce nothing). New spec `bds-text-editor.marks.spec.ts` (16 tests); T15/T16 extend it.
- VoiceOver (macOS, user): "Bold, selected, toggle button, Formatting, group"; shortcuts read as "Meta+B"; after Space the editor is announced and "Bold off" follows. Pass.
- Final checks: editor and emoji-picker folders 25 suites, 1,631 tests; `bds-toolbar` 114; `bds-button` 159; `bds-tooltip` 59; ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors.
- Open items moved: Strikethrough size/colour and disabled tooltip to T14; `bds-tooltip` ids to T23 (done, own commit); limit re-announcement to T24; WebKit tooltip hover, Firefox and native `Mod+E`/`Mod+Shift+X` conflicts to T19.

**Commit:** `feat(web-components): EOA-22368 add whatsapp formatting tools to bds-text-editor`

### Task 13: WhatsApp paste

**Status:** pending
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `helpers/plugins/plain-paste.ts`, `helpers/plugins/index.ts` (modify)

**Integration research pass:**

- [ ] `buildPasteTransaction` is exported and covered by `bds-text-editor.plugins.spec.ts`; the text format's paste must stay byte-for-byte the same.
- [ ] Truncation: today a paste is cut to the space left at whole graphemes. In `whatsapp` the pasted text is cut to the space left first (markers included), then parsed; a marker whose pair was cut off stays literal. No other rule.
- [ ] HTML on the clipboard: only the plain-text flavour is read, as today.

**Modern web guidance:**

- Pattern: paste plain text — no guide found (searched twice, 2026-12-10; digest entry: "paste plain text clipboard")
- Floor decision: not applicable; no platform guidance to apply

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- In `whatsapp`, pasting `Hi *there*` inserts "Hi " and bold "there"; pasting `5 * 3` inserts literal text.
- In `text`, paste behaviour and its specs are unchanged.

**Manual test _(required — not waiveable)_:**

- [ ] Given `format="whatsapp"` and a clipboard of `*a* _b_ ~c~`, when pasted, then three formatted words appear and the readout equals the clipboard. Pass: identical.
- [ ] Given 4 characters left and a clipboard of `*abc*`, then `*abc` is inserted as literal text. Pass: no bold; 0 left.

**Commit:** `feat(web-components): EOA-22368 parse whatsapp markers on paste in bds-text-editor`

### Task 14: Pressed look and mark styles

**Status:** pending
**Executor:** @frontend-subagent (implementation), @qa-subagent (manual test)
**Files:** `bds-text-editor.scss` (modify)

**Reference pass (no Figma; complete before writing any SCSS):**

- [ ] Selected state of `bds-list-menu-item` (`actions/bds-list-menu/bds-list-menu-item/*.scss`): background, text and border tokens, default and hover.
- [ ] Selected state of the `bds-date-picker` presets (`$boreal-ui-primary-base`, `$boreal-text-inverse`; hover `$boreal-ui-primary-dark`).
- [ ] `bds-button` plain variant: default, hover, focus-visible, active and disabled rules, so the pressed rules override every pseudo-class the base declares (`.agents/memory` rule on modifiers).
- [ ] Combinations: pressed + hover, pressed + focus-visible, pressed + disabled.
- [ ] Forced-colours mode: the pressed state stays visible (v2 used a visible border for chips).

**Modern web guidance:**

- Pattern: toggle button pressed state — guide `toolbar` (digest entry: "toggle button pressed state"); forced-colours styling — guide `color` (digest entry: "forced colors mode styles"); focus ring — guide `natural-interactions` (digest entry: "focus visible ring")
- Floor decision: Baseline widely available for `[aria-pressed='true']` selectors and `:focus-visible`. The pressed state needs a border or outline cue in addition to the tint if its background contrast with the toolbar is below 3:1 (WCAG 1.4.11); verify this for the recommended light tint in all four themes, since a light tint is the likeliest to fall short. The `@media (forced-colors: active)` block (system colours `ButtonText`, `Highlight`) is progressive enhancement; the guide gives no support data, so confirm its floor status before relying on it. Not adopted (exceeds floor or conflicts with existing behaviour): `focusgroup`, `interestfor`/`popover="hint"`, and `aria-disabled` in place of `disabled`.

**Acceptance criteria:**

- Every row of the reference pass is checked off with the chosen token recorded before the first SCSS line.
- Pressed rules target the inner button only, scoped to the toolbar (`.bds-text-editor__toolbar .bds-button[aria-pressed='true']`), because `bds-button` removes `aria-pressed` from its host after forwarding it, so a host selector never matches; recommended: a light selected tint (the list-menu selected pair), approved by the user in Storybook in T18.
- The strikethrough text button and the four marks in the editable area (`strong`, `em`, `s`, `code`) use `$boreal-*` tokens only; inline code uses the monospace token and a subtle background.
- Every interaction × pressed combination has an explicit rule or a note that it does not differ.
- The Strikethrough text button matches the icon buttons: same size (34px wide, now 31px), same glyph colour as Bold, Italic and Code (it renders darker today), same visual weight and baseline; the struck "S" stays a text glyph because no strikethrough icon exists (user request, 2026-12-09, after the T12 VoiceOver pass).
- The mark buttons keep the tooltip visible on a disabled button only if intended; otherwise hide it when disabled (T12 left the host-level hover handlers, which show it on disabled buttons).
- Verified against the compiled CSS: each selector matches DOM the editor renders.

**Manual test _(required — not waiveable)_:**

- Scenario: the T12 scenario in all four brand themes (engage, connect, protect, proximus) and in Windows high-contrast emulation.
- [ ] Given a pressed and a non-pressed button, then the pressed one is distinguishable in every theme and in forced colours. Pass: visible difference, focus ring intact.
- [ ] Given each mark in the text, then it renders as expected (bold, italic, struck, monospace). Pass: all four themes.

**Commit:** `style(web-components): EOA-22368 style pressed tools and whatsapp marks in bds-text-editor`

---

## Block D — Tests, docs and verification

### Task 15: Editor unit tests for phase 1

**Status:** pending
**Executor:** @testing-subagent
**Files:**

- `__test__/bds-text-editor.format.spec.ts` (create)
- `__test__/bds-text-editor.marks.spec.ts` (create)
- `__test__/bds-text-editor.emoji-limit.spec.ts` (create)

**Unit tests to cover:**

- `format` — default `'text'`; unknown value warns and behaves as text; runtime switch keeps the value and fires no change event; default toolbar per format with and without the `toolbar` attribute; ids not allowed in the format are ignored with a warning.
- `marks` — each tool toggles its mark and updates `value`; `aria-pressed` on the inner button follows the cursor; shortcuts; a toggle that does not fit is refused and announced; readonly hides and disabled disables the mark buttons; `insertText` and `insertField` insert unformatted.
- `emoji-limit` — FM-TE-25: when room runs out while the picker is open, the picker stays open; a pick that does not fit is rejected, closes the picker and returns focus to the editor (`ai-work/testing/failure-modes/bds-text-editor.md`).
- Coverage-phase only (≥80%); mutation testing deferred to T21. No ticket IDs in `describe`/`it` names.

**Manual test:** N/A — validated via `pnpm test` (`--max-workers=2`) and the coverage report.

**Commit:** `test(web-components): EOA-22368 cover text editor formats and whatsapp tools`

### Task 16: Pure specs per tool and format

**Status:** pending
**Executor:** @testing-subagent
**Files:** `tools/__test__/registry.spec.ts`, `tools/__test__/toolbar-state.spec.ts`, `tools/__test__/marks.spec.ts`, `formats/__test__/text.spec.ts`, `formats/__test__/whatsapp.spec.ts` (create)

**Unit tests to cover** (table-driven, no DOM):

- `registry` — toolbar parsing per format: order, dividers, empty strings, unknown and disallowed ids; core ids allowed in every format.
- `toolbar-state` — snapshot equality: unchanged flags produce the same snapshot; a changed flag produces a new one.
- `marks` — `isActive` for a range, a collapsed cursor with stored marks, and mixed selections.
- `text` — delegates to the existing serializer and counter (identity with today's functions).
- `whatsapp` — every ADR 0026 rule: boundary whitespace, line breaks, nesting order, code exclusivity, fields inside formatting, unpaired and detached markers, nested pairs, round trip of canonical values, counting with markers and field weights.
- Coverage-phase only; mutation testing deferred to T21.

**Manual test:** N/A — validated via `pnpm test`.

**Commit:** `test(web-components): EOA-22368 add pure specs for text editor tools and formats`

### Task 17: JSDoc audit

**Status:** pending
**Executor:** @frontend-subagent
**Files:** `bds-text-editor.tsx`, `bds-button.tsx` (modify only if needed)

**Acceptance criteria:**

- Every `@Prop`, `@Event` and `@Method` of `bds-text-editor` is re-read; the new `format` prop and any member whose behaviour changed (`toolbar` default per format, `value`) are 1–2 consumer-facing sentences, with no version labels.
- `bds-button` gained no member; its class-level JSDoc mentions that `aria-pressed` set on the host reaches the button, in one sentence.
- No JSDoc in `tools/types.ts`, `types/*.ts` or other type files.

**Manual test:** N/A — validated with `pnpm lint` and the generated `custom-elements.json`.

**Commit:** `docs(web-components): EOA-22368 audit text editor jsdoc for formats`

### Task 18: Stories and MDX

**Status:** pending
**Executor:** @documentation-subagent
**Files:** `apps/boreal-docs/src/stories/forms/bds-text-editor/bds-text-editor.stories.ts`, `.mdx`; `apps/boreal-docs/src/stories/actions/bds-button/bds-button.mdx` (modify)

**Acceptance criteria:**

- A "WhatsApp formatting" story: `format="whatsapp"`, default toolbar, fields, a counter, and a live readout of `value`.
- MDX: what `format` does; the WhatsApp markers and their rules in plain language (markers count towards the limit; formatting inside a word may not render in WhatsApp; markers typed by hand stay as text); the default toolbar per format; shortcuts; that `format` is meant to be set once. No version labels, no ticket IDs.
- `bds-button` MDX accessibility section: set `aria-pressed` on the host for toggle buttons; it reaches the inner button. One example.
- The pressed look (T14) is shown in the story and approved by the user here; record the approval in T14's status line.

**Manual test _(required — not waiveable)_:**

Run `pnpm dev:docs` and validate:

- [ ] Given the new story, then the toolbar, pressed state and readout work as in T12. Pass: same behaviour as the playground.
- [ ] Given the Source panel, then the snippet shows `format="whatsapp"`. Pass: shown.

**Commit:** `docs(docs): EOA-22368 document the whatsapp format of bds-text-editor`

### Task 19: QA: browsers, screen readers, React and Vue, WhatsApp rendering

**Status:** pending
**Executor:** @qa-subagent (the WhatsApp check and screen readers by the user)
**Files:** none (verification only; regressions become new tasks)

**Acceptance criteria:**

- Re-runs the manual tests of T3, T8, T10, T12, T13 and T14, plus a regression pass on the core tools with the v2 scenarios (Fields menu and limit, Link transform success, failure and invalid URL, Emoji insertion, `Esc` and limit).
- Chromium, WebKit and Firefox; React and Vue through `dev:pack:react` and `dev:pack:vue` (never a live dev server against the wrappers).
- VoiceOver (and NVDA if available) announce the mark buttons as toggle buttons with their state.
- IME: composing text inside a bold range keeps the mark and respects the limit (Chromium via CDP as in v2; others approximated and recorded).
- WhatsApp rendering (user): three values produced by the editor (marks, nesting, a field inside bold, a line break inside bold) pasted into WhatsApp Web render as formatted. Results recorded here.

**Manual test (required):**

- [ ] Given each referenced scenario in the three browsers, then the behaviour matches. Pass: no divergence.
- [ ] Given the same scenarios through the React and Vue wrappers (including Vue `v-model` with `format="whatsapp"`), then the behaviour matches the raw component. Pass: no divergence.
- [ ] Given the WhatsApp values, then WhatsApp renders the formatting. Pass: all render; any that do not are logged as a decision for the user.

**Commit:** N/A — verification task.

### Task 20: Bundle check

**Status:** pending
**Executor:** main thread
**Files:** none

**Acceptance criteria:**

- Production `stencil build` (`--max-workers=2`): the `bds-text-editor` entry chunk gzipped size recorded against T1; growth comes only from the format mechanism, the add-on contract and the four mark tools (no new dependency); no ProseMirror code in other components' chunks.
- Result recorded in this plan and in the research doc's F10.

**Manual test:** N/A — measurement task.

**Commit:** N/A.

### Task 21: Mutation testing (helper and new units)

**Status:** pending
**Executor:** @testing-subagent
**Files:** spec files of the units below (extended only to kill survivors); Stryker configs stay on the local-only branch

**Acceptance criteria:**

- Units: `helpers/serializer.ts`, `helpers/counter.ts` (86.96% at T1), `helpers/plugins/limit.ts`, `helpers/plugins/plain-paste.ts`, `bds-emoji-picker/helpers/emojiSearch.ts`, `formats/text.ts`, `formats/whatsapp.ts`, `tools/registry.ts`, `tools/toolbar-state.ts`, `tools/marks/*`, and the forwarding lines of `bds-button.tsx` (Stryker `mutate` line range).
- Out of scope (2026-12-09, user): `bds-text-editor.tsx`, `bds-emoji-picker.tsx` and `bds-toolbar.tsx`. Their suites make a run take hours (see T1 and `.agents/memory/mutation-testing-workflow-decisions.md`).
- Each unit reaches a mutation score of at least 90%; survivors are killed by extending the existing spec of the behaviour, or documented as equivalent mutants with a reason.
- Run per unit, one at a time, `concurrency: 2`, on `local/mutation-testing-EOA-22368` (configs in `stash@{0}`); no Stryker file is committed. Scores recorded here and in the follow-ups draft §18.

**Manual test:** N/A — validated by the Stryker reports.

**Commit:** `test(web-components): EOA-22368 close mutation survivors in text editor units`

### Task 23: Unique `aria-describedby` ids in `bds-tooltip`

**Status:** implemented 2026-12-09 (option a, user approved); browser check and commit pending
**Executor:** @frontend-subagent
**Files:** `packages/boreal-web-components/src/components/overlays/bds-tooltip/bds-tooltip.tsx` (modify), its specs

Every `bds-tooltip` renders `id="tooltip-content"`, so with many tooltips on a page each button's `aria-describedby="tooltip-content"` resolves to the first one. The four mark buttons per editor add more exposure. Options: (a) fix `bds-tooltip` with per-instance ids (affects every consumer, so a wider regression pass); (b) take the tooltip off the mark buttons and carry the shortcut through `aria-keyshortcuts` and the label; (c) ship as is and log. Decide with the user.

**Results (2026-12-09):** Same defect as `ai-work/qa/bug-reports/2026-11-30-bds-tooltip-bug-001.md`. Fixed per its suggested fix (`createId` per instance for the content id and `aria-describedby`); two specs added and one updated in `bds-tooltip-keyboard.spec.ts`; `bds-tooltip` folder 59 tests and consumer folders 2,332 tests pass; bug report updated. Suggested commit: `fix(web-components): EOA-22368 give each bds-tooltip a unique content id`.

### Task 24: Re-announce repeated limit refusals

**Status:** pending (follow-up; found 2026-12-09 in T12 QA)
**Executor:** @frontend-subagent

A second refusal at the limit does not change the live-region text, so assistive technology is not told again, and the "limit reached" text can remain after the limit is no longer reached. Existing behaviour of the limit announcement path (not introduced by T12). Check against ADR 0022 and decide whether it belongs in this phase or in a bug ticket.

### Task 25: Keep disabled toolbar buttons keyboard-reachable

**Status:** deferred (found 2026-12-10 by the Modern Web Guidance Gate on T14; to be re-scoped into its own ticket with the user before T22 marks this plan done)
**Executor:** @frontend-subagent

The `toolbar` guide recommends `aria-disabled="true"` instead of the native `disabled` attribute, so a disabled control stays focusable and reachable by arrow keys and users can discover it. `bds-button` uses native `disabled`, so a disabled mark tool drops out of keyboard reach. Not changed in this phase: it alters `bds-button` for every consumer and needs its own wrapper-parity and regression pass. Decide whether to change `bds-button` or only the editor toolbar's tools, and record the decision in the new ticket. Source: digest entry "toggle button pressed state" in `ai-docs/guidelines/modern-web-patterns.md`. Ticket draft: [`ai-work/tickets/TBD-bds-button-disabled-keyboard-reachable.md`](../tickets/TBD-bds-button-disabled-keyboard-reachable.md) (not in Jira yet; rename with the ID once created).

### Task 22: Failure-modes catalog and plan wrap-up

**Status:** pending
**Executor:** main thread
**Files:** `ai-work/testing/failure-modes/bds-text-editor.md`, this plan, `ai-work/plans/INDEX.md`, the v3 ticket draft

**Acceptance criteria:**

- New catalog rows for the WhatsApp format (marker edge cases, limit refusal of a toggle, paste truncation, runtime format switch), each pointing to its spec; FM-TE-25 marked covered by `bds-text-editor.emoji-limit.spec.ts`.
- Every task of this plan is `done` or explicitly re-scoped with the user; every follow-up found during execution is its own task here, not a note.
- The v3 ticket's phase 1 items are ticked; the design doc's phase 1 section points to this plan's results.
- Before this plan is marked done, the _Starting the next phase_ checklist in `ai-work/tickets/TBD-bds-text-editor-v3.md` is run for phase 2, with the user (Jira only after confirmation).

**Manual test:** N/A — documentation task.

**Commit:** `docs(ai): EOA-22368 record text editor v3 phase 1 results`
