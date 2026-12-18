---
ticket: EOA-22368
component: bds-text-editor
status: done
created: 2026-12-04
---

# bds-text-editor v3 phase 1 (add-on tools, output formats, WhatsApp) Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use executing-plans to implement this plan task-by-task.

**Goal:** Keep Emoji, Link and Fields in the component as core tools and add the new features on top as internal add-on modules: the `format` prop with a `whatsapp` output (Bold, Italic, Strikethrough, inline Code), toggle state exposed through `aria-pressed` forwarded by `bds-button`, and mutation testing of the helper and new units.

**Jira:** [EOA-22368](https://telesign.atlassian.net/browse/EOA-22368) · **Ticket brief:** [`ai-work/tickets/EOA-22368-bds-text-editor-v3-phase-1.md`](../tickets/EOA-22368-bds-text-editor-v3-phase-1.md) · Previous version: [`EOA-21589-bds-text-editor-v2.md`](./EOA-21589-bds-text-editor-v2.md)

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
| `helpers/plugins/plain-paste.ts` (also T29), `types/types.ts` (also T29) | Modify — copy and cut write the format's text through an optional `serialize` plugin option (T29) |
| `__test__/bds-text-editor.copy-whatsapp.spec.ts` | New — copy and cut specs (T29) |
| `__test__/bds-text-editor.toolbar-unavailable.spec.ts`, `actions/bds-button/__test__/bds-button-aria-disabled.spec.ts`, `actions/bds-button/bds-button.tsx`, `bds-button.scss` | New and modify — keyboard-reachable unavailable tools and the `aria-disabled` opt-in (T24) |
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
| T13 WhatsApp paste | done |
| T14 Pressed look and mark styles | done |
| T15 Editor unit tests for phase 1 | done |
| T16 Pure specs per tool and format | done |
| T17 JSDoc audit | done |
| T18 Stories and MDX | done |
| T19 QA: browsers, screen readers, React and Vue, WhatsApp rendering | done |
| T20 Bundle check | done (measured; editor-chunk reading of the criterion accepted by the user; no commit) |
| T21 Mutation testing (helper and new units) | done (`bac63950`) |
| T22 Unique `aria-describedby` ids in `bds-tooltip` | done (committed) |
| T23 Limit refusals: re-announce repeats and announce refused field picks | done |
| T24 Keep unavailable toolbar buttons keyboard-reachable | done (`412b8c91`, docs `21714359`) |
| T25 Mark-toggle edge cases found by T15 | done |
| T26 Whatsapp serializer round-trip findings from T16 | done |
| T27 Failure-modes catalog and plan wrap-up | done (no commit: the touched paths are git-ignored) |
| T28 Review `trimRun` edge peeling in `whatsapp.ts` for dead code | done (commit 8b0858cb) |
| T29 Copy and cut write the WhatsApp text | done (commit 171abc51) |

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

- [x] Where it runs: the snapshot is computed in the component's transaction path (`handleDocChange` and selection-only updates) for add-on tools only; core tools are not part of it.
- [x] Render count: commit `d8ee8a83` reduced re-renders on focus, emoji pick and blur. The snapshot must not add a render per transaction: the component re-renders only when an active or enabled flag changes.
- [x] Group keys and DOM: the toolbar keeps its `group-${index}-${tools}` keys (follow-up §6) and renders the same DOM for every existing `toolbar` value.

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- `toolbar-state` computes, per transaction, the active and enabled flags of the rendered add-on tools and exposes one snapshot; the component re-renders only when the snapshot changes (no add-on exists yet, so no extra render happens in this task).
- Existing specs pass with no assertion change.

**Manual test _(required — not waiveable)_:**

Playground scenarios in `packages/boreal-web-components/src/index.html`:

- Scenario 1: editors with `toolbar` set to `'emoji,link'`, `'emoji,link,|,fields'`, `''` and `'link,unknown'`, with fields.

Run `pnpm dev:components` and validate:

- [x] Given each scenario, when the page loads and text is typed and selected, then the toolbar matches the same scenario on `develop`. Pass: same buttons, order and dividers; one warning for `unknown`; no extra renders visible in the Stencil dev tools or console. Amended 2026-12-11 (user): checked against `develop`'s parser source and by the T3 manual test, not side by side on `develop` and not with a direct render count in the dev tools; the render claims are covered by the T3 scratch spec and the T15 specs.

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

- [x] Call sites: `bds-button` is used across the library; the change must be inert when the host has no `aria-pressed` (no attribute rendered on the inner button, no observer work beyond the filtered callback).
- [x] Boundary: values other than `true`, `false` and `mixed` are passed through as given (ARIA allows `true`, `false`, `mixed`, `undefined`); removing the host attribute after its first read is not supported (amended 2026-12-09, user option 1: no mutation record is raised for an already-stripped host; marks always render `true` or `false`).
- [x] Host cleanup: the attribute is removed from the host after it is read, so it is never on an element with no role. The observer must not loop on its own removal.
- [x] Existing members: `componentWillLoad`, `componentDidLoad` and `disconnectedCallback` already exist (lines 108, 115, 209); extend them, do not duplicate.
- [x] No new `@Prop`, no new visual state, no style change.

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- Setting, changing and removing `aria-pressed` on the host at any time is reflected on the inner `<button>` within the same render cycle.

**Manual test _(required — not waiveable)_:**

- Scenario: three icon `bds-button`s with `label` set; a playground script toggles `aria-pressed` on the second every second; the third never has it.
- [x] Given the page, when the attribute toggles, then the inner `<button>` of the second follows and its host has no `aria-pressed`. Pass: DevTools shows the attribute only on the inner button.
- [x] Given VoiceOver on the second button, then it is announced as a toggle button with its state. Pass: "selected"/"not selected" (or the platform equivalent) follows the toggle.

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

- [x] Call sites of `parse(..., textEditorSchema)`, `serialize` and `countCharacters` in the component: lines 315 (`onFieldsChange`), 361–362 (`onValueChange`), 457 and 464 (`handleDocChange`), 871–872 (`measure`), 884 (`mountEditor`). All go through the active format module.
- [x] `textEditorSchema` stays exported and identical: the serializer, counter, insertion and plugin specs import it directly.
- [x] Limit plugin: `createLimitPlugin` already accepts a `count` strategy; pass the active format's `count` instead of changing `limit.ts`.
- [x] Default/empty state: `format` defaults to `'text'`; an unknown value warns once through `Logger` and behaves as `'text'`.
- [x] Reactivity: `format` is meant to be set once; a runtime change rebuilds the schema, plugins and tools and re-parses the current `value` (ADR 0026 §1), without firing `bdsChange`, `bdsInput` or `valueChange` when the serialised value is unchanged.
- [x] Default toolbar: when the `toolbar` attribute is not set, `'text'` keeps `'emoji,link'` and `'whatsapp'` uses `'emoji,link,|,bold,italic,strikethrough,code'`. Decide how "not set" is detected (for example, a `toolbar` default of `undefined` resolved per format) and confirm it does not change the documented `'emoji,link'` default for existing consumers or the generated React and Vue types.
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
- [x] Given scenario 1, then all three behave as v2 and `nope` logs one warning. Pass: identical behaviour.
- [x] Given scenario 2, when the format switches, then the value is kept and no change event fires. Pass: event log empty; value identical.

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

- [x] Rendering: `renderTool` keeps its three core branches; any other id renders through the registry's add-on `render`. Group keys and dividers unchanged.
- [x] Core tools inside formatted text: Emoji, Link and Fields insert through the same path as `insertText()`/`insertField()`, so they insert unformatted (ADR 0026 §7); confirm and record.
- [x] Keymaps: the mark tools' shortcuts are added after the history keymap and before `baseKeymap`; they must not shadow `Alt+F10` (toolbar), `Esc` or the history shortcuts. `Mod-B`, `Mod-I`, `Mod-Shift-X`, `Mod-E`.
- [x] Limit: toggling a mark adds markers, so the limit plugin can refuse it; a refused toggle triggers the existing `onLimitBlocked` announcement and leaves the selection unchanged.
- [x] Stored marks: toggling with an empty selection sets stored marks for the next typed text; `insertText()` and `insertField()` stay unformatted (ADR 0026 §7) — confirm `helpers/insertion.ts` builds nodes without marks.
- [x] Readonly and disabled: mark buttons follow the existing toolbar rules (hidden when readonly, disabled when disabled).
- [x] Pressed value: mark buttons always render `aria-pressed` as `'true'` or `'false'`, never `undefined`. `bds-button` cannot see the host attribute being removed after its first read (T8 decision), so a mark button must never rely on removal to clear its state.
- [x] Render count: the toolbar-state snapshot from T3 now changes when the cursor enters or leaves formatted text; confirm one render per change and none otherwise.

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
- [x] Given a selected word, when Bold is clicked, then it renders bold, the readout shows `*word*` and the button reads pressed. Pass: all three.
- [x] Given the cursor inside bold text, then Bold is pressed; outside, it is not. Pass: state follows the cursor.
- [x] Given `Mod+B`, `Mod+I`, `Mod+Shift+X`, `Mod+E` on a selection, then each mark toggles. Pass: readout matches.
- [x] Given 1 character left and a selected word, when Bold is clicked, then nothing changes and the limit announcement fires. Pass: value unchanged.
- [x] Given `toolbar="emoji,link,bold"` with `format="text"`, then `bold` is ignored with one warning. Pass: no Bold button.

**Results (2026-12-09):**

- Implementation: `tools/marks/marks.ts` and `tools/marks/mark-tool.tsx` (one factory, four tools, formats `['whatsapp']`); registry, `tools/types.ts` (render context with `active` and `enabled`), `helpers/plugins/index.ts` (add-on keymaps after history, before `baseKeymap`; keys bound only when the tool is in the resolved toolbar), labels, icons (`bold-font`, `italics-font`, `code`, verified against the live icon stylesheet; no strikethrough glyph, so a struck "S" text button), the per-format default toolbar (option B: the format default applies only while `toolbar` was never assigned), docs lines (story `defaultValue`, MDX default sentence). `limit.ts` needed no change: mark-only transactions are already filtered because the count includes markers.
- Bug found and fixed: `buildFieldInsertion` used `replaceSelectionWith(node)`, which inherits marks, so fields inserted inside bold became bold (ADR 0026 §7). Fixed with `replaceSelectionWith(node, false)` in `helpers/insertion.ts`.
- Existing specs changed (user approved 2026-12-09): `basics.spec.ts` `defaults toolbar to emoji and link` now asserts the resolved toolbar; `ignores unknown tool ids and warns for each one` now uses `underline,link,strike` (the old ids became known tools); `labels.spec.ts` gained five Spanish strings. Editor and picker folders: 24 suites, 1,615 tests passing; `tsc --noEmit` back to the 21 unrelated errors.
- Chromium manual test (playground section `mark-tools-t12`): default toolbar and "Formatting" group name; toggles keep focus and selection (mouse, Space, Enter); `aria-pressed` on the inner button only; state follows the cursor; stored marks; four shortcuts, undo/redo, `Alt+F10` and `Escape` intact; `text` ignores `bold` with one warning; `toolbar="emoji,link"` leaves `Mod-b` free; `toolbar=""` renders no toolbar; readonly hides, disabled disables; limit refusal keeps value and selection; Emoji, Link and Fields insert outside the bold. Tooltips: `Bold (⌘B)` style text, above the button, closes on mouse-out and `Escape`, does not intercept the click. WebKit: toggle, Space and cursor state pass.
- Findings: (1) `toolbarSnapshot` changed during `componentDidLoad` triggers a Stencil dev warning x5 once add-ons exist: fix in T12 by setting the initial snapshot before first render; (2) `bds-tooltip` repeats `id="tooltip-content"` across instances, so `aria-describedby` on the mark buttons resolves to the first tooltip on the page: see T22; (3) repeated limit refusals do not re-announce: see T23; (4) Strikethrough button is 31px wide against 34px icon buttons: folded into T14; (5) WebKit hover on tooltips unconfirmed: folded into T19.
- Not verified: render count (needs source instrumentation; covered by T15 specs), VoiceOver (user), Firefox, native `Mod+E` and `Mod+Shift+X` conflicts (T19).

**Follow-up fixes after QA and the user's VoiceOver pass (2026-12-09):**

- `toolbarSnapshot` dev warning fixed: the initial snapshot is computed in `componentWillLoad` from a headless state; one render on load for both formats.
- Duplicate speech ("Italic Italic (⌘I)") diagnosed: the name was already the label only; the tooltip's auto `aria-describedby` added the description. The mark tooltips are now `<bds-tooltip manual>` driven by host hover and focus events, so no `aria-describedby`; the shortcut is exposed through `aria-keyshortcuts` on the inner button. `bds-button` now forwards `aria-keyshortcuts` (read once at load, host attribute removed; user accepted) with its own spec. Disabled mark buttons still show the tooltip on hover: tracked in T14.
- Toggle announcements: a mark toggle announces "Bold on" or "Bold off" through the existing live region (new labels `formatOn`, `formatOff`; cleared then set next frame so identical messages re-announce; refused toggles announce only the limit message; cursor moves announce nothing). New spec `bds-text-editor.marks.spec.ts` (16 tests); T15/T16 extend it.
- VoiceOver (macOS, user): "Bold, selected, toggle button, Formatting, group"; shortcuts read as "Meta+B"; after Space the editor is announced and "Bold off" follows. Pass.
- Final checks: editor and emoji-picker folders 25 suites, 1,631 tests; `bds-toolbar` 114; `bds-button` 159; `bds-tooltip` 59; ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors.
- Open items moved: Strikethrough size/colour and disabled tooltip to T14; `bds-tooltip` ids to T22 (done, own commit); limit re-announcement to T23; WebKit tooltip hover, Firefox and native `Mod+E`/`Mod+Shift+X` conflicts to T19.

**Commit:** `feat(web-components): EOA-22368 add whatsapp formatting tools to bds-text-editor`

### Task 13: WhatsApp paste

**Status:** done (2026-12-10)
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `helpers/plugins/plain-paste.ts`, `helpers/plugins/index.ts` (modify)

**Integration research pass:**

- [x] `buildPasteTransaction` is exported and covered by `bds-text-editor.plugins.spec.ts`; the text format's paste must stay byte-for-byte the same.
- [x] Truncation: today a paste is cut to the space left at whole graphemes. In `whatsapp` the pasted text is cut to the space left first (markers included), then parsed; a marker whose pair was cut off stays literal. No other rule.
- [x] HTML on the clipboard: only the plain-text flavour is read, as today.

**Modern web guidance:**

- Pattern: paste plain text — no guide found (searched twice, 2026-12-10; digest entry: "paste plain text clipboard")
- Floor decision: not applicable; no platform guidance to apply

**Acceptance criteria:**

- Every row above is reflected here or noted "no gap found".
- In `whatsapp`, pasting `Hi *there*` inserts "Hi " and bold "there"; pasting `5 * 3` inserts literal text.
- In `text`, paste behaviour and its specs are unchanged.

**Manual test _(required — not waiveable)_:**

- [x] Given `format="whatsapp"` and a clipboard of `*a* _b_ ~c~`, when pasted, then three formatted words appear and the readout equals the clipboard. Pass: identical.
- [x] Given 4 characters left and a clipboard of `*abc*`, then `*abc` is inserted as literal text. Pass: no bold; 0 left.

**Results (2026-12-10):**

- `helpers/plugins/plain-paste.ts`: in `whatsapp` (schema with marks) the raw pasted string is cut to the space left (markers count one each, whole graphemes, same field weights), then parsed with the format's `parse` (optional `parse` plugin option wired from the component); a marker whose partner was cut stays literal. The `text` path is the old code moved into `plainParagraphs` unchanged; a spec compares its output with and without the option. Only `text/plain` is read.
- Decision (user, 2026-12-10): pasted plain text inherits the marks the caret would type with, computed before the deletion (`storedMarks`, else caret marks, else `marksAcross` for a selection), so `x` pasted inside `*he|llo*` gives `*hexllo*` and select-all-then-paste gives `*x*`, equal to typing. Field chips stay unmarked.
- Accepted trade-offs (user, 2026-12-10; for the T27 catalog): (1) a paste whose markers nest in a different order than the serializer writes can re-serialise longer than its cut and is refused whole by the limit plugin (23 of 30,000 fuzz cases; the limit is never exceeded); (2) multi-line pastes inside a marked range add a marker pair per line that the cut does not charge, so they can be refused near the limit; (3) a selection that starts at the start of a marked range and runs past it can be refused where the post-deletion formula accepted it (same as typing); (4) pasted `*x*` inside italic serialises as `_he_*_x_*_llo_`.
- Verified: new `bds-text-editor.paste-whatsapp.spec.ts` (232 tests, includes a limit table and typing-equality specs); editor and emoji-picker folders 26 suites, 1,863 tests; ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors; fuzz (200,000 docs per population in the first round, 30,000 in the parity round): 0 limit violations.
- Chromium manual test (playground `paste-t13`): `*a* _b_ ~c~` gives three words and the readout equals the clipboard; `Hi *there*`, backtick code, and literal `5 * 3`, `a*b*c`, `my_file_name_v2`; 4 left + `*abc*` gives literal `*abc` (4/4); `text` stays literal; multi-line gives two formatted paragraphs; selection replaced; one Cmd+Z undoes the paste; inside-bold `x` accepted as bold (`*helxlo*`); select-all paste, caret-at-end and stored-mark pastes equal typing; `*x*` inside code stays code-only; real Cmd+V matches the synthetic event; no errors. Not verified: WebKit and Firefox (T19).
- Observations that are not T13 defects: paste fires `bdsInput` and `valueChange`, and `bdsChange` fires on blur (existing commit semantics, so the plan's "bdsChange once per paste" wording does not apply); a cut paste is silent, the limit message appears only for a refused insertion; the counter shows used/max and settles about 800 ms after a paste.
- Select-all then type or paste in a document that is entirely bold gives plain text in both cases: the selection is anchored at the paragraph level, so there are no marks to inherit (verified with real mouse and keyboard input in Chromium; double-click, triple-click, drag and Shift+arrow selections all keep bold). Known case for the T27 catalog.

**Commit:** `feat(web-components): EOA-22368 parse whatsapp markers on paste in bds-text-editor`

### Task 14: Pressed look and mark styles

**Status:** done (2026-12-10) Pressed look approved by the user in Storybook (2026-12-10).
**Executor:** @frontend-subagent (implementation), @qa-subagent (manual test)
**Files:** `bds-text-editor.scss` (modify)

**Reference pass (no Figma; complete before writing any SCSS):**

- [x] Selected state of `bds-list-menu-item` (`actions/bds-list-menu/bds-list-menu-item/*.scss`): background, text and border tokens, default and hover.
- [x] Selected state of the `bds-date-picker` presets (`$boreal-ui-primary-base`, `$boreal-text-inverse`; hover `$boreal-ui-primary-dark`).
- [x] `bds-button` plain variant: default, hover, focus-visible, active and disabled rules, so the pressed rules override every pseudo-class the base declares (`.agents/memory` rule on modifiers).
- [x] Combinations: pressed + hover, pressed + focus-visible, pressed + disabled.
- [x] Forced-colours mode: the pressed state stays visible (v2 used a visible border for chips).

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
- [x] Given a pressed and a non-pressed button, then the pressed one is distinguishable in every theme and in forced colours. Pass: visible difference, focus ring intact.
- [x] Given each mark in the text, then it renders as expected (bold, italic, struck, monospace). Pass: all four themes.

**Results (2026-12-10):**

- Reference pass: list-menu selected is `$boreal-ui-primary-lighter` with no hover change; date-picker preset selected is `$boreal-ui-primary-base` with `$boreal-text-inverse`; `bds-button` plain variant rules read, inner `<button>` carries `aria-pressed` and `aria-keyshortcuts` (host carries neither). Chosen: pressed tint `$boreal-ui-primary-lighter`, 1px border `$boreal-stroke-primary-base` (replaces the transparent border, so no layout shift), glyph `$boreal-icon-primary-dark`, pressed hover and active `$boreal-ui-primary-light`, disabled pressed border `$boreal-stroke-primary-light`.
- Contrast (WCAG 1.4.11): the tint alone is 1.05 to 1.15 against the toolbar in all four themes (fails), so the border is required: 4.70 to 10.89 against the toolbar. Pressed glyph on tint 7.36 to 13.92.
- Only `bds-text-editor.scss` changed. Pressed rules use `:focus` (not `:focus-visible` in grouped rules); forced colours: pressed is a filled `ButtonText` button with `forced-color-adjust: none` (Chromium paints a Canvas backplate behind glyphs otherwise), focus outline `CanvasText` on toolbar buttons, `GrayText` outline for disabled pressed. Strikethrough button now 34x34 (was 31.11) with the icons' glyph colour; marks styled with tokens (`code`: secondary font family, `$boreal-ui-base-light` chip, `$boreal-radius-xs`, `box-decoration-break: clone`); tooltip hidden on disabled mark buttons with CSS only (`mark-tool.tsx` untouched).
- Manual test (Chromium, Firefox, WebKit; all four themes): pressed is distinguishable in every theme and browser; identical computed values across the three browsers; no layout shift; focus rings intact; marks render, long code span wraps with per-line chips; no tooltip on a disabled button; forced colours (emulated): pressed filled and distinguishable in all three (WebKit's emulation does not remap unpressed icons and does not support `forced-color-adjust`: partial coverage, T19).
- QA finding A (`:focus-visible` in the forced-colours block, claimed to violate the floor) examined and not a defect: `forced-colors` ships in Chrome/Edge 89, Firefox 89 and Safari 16.4, all after `:focus-visible` (Chrome 86, Firefox 85, Safari 15.4), so the block is inert in every browser that lacks `:focus-visible`. Finding C (`:has()` in the forced block) is pre-existing (HEAD `$editing`) and only drops a forced-mode container outline in Chrome 89 to 104 and Firefox 89 to 120: recorded for T27.
- Not verified: Chrome 79, Firefox 67 and Safari 14 (the floor), real Windows high-contrast mode, real Safari; the user's Storybook approval of the pressed look is T18.

**Commit:** `style(web-components): EOA-22368 style pressed tools and whatsapp marks in bds-text-editor`

---

## Block D — Tests, docs and verification

### Task 15: Editor unit tests for phase 1

**Status:** done (2026-12-10)
**Executor:** @testing-subagent
**Files:**

- `__test__/bds-text-editor.format.spec.ts` (create only if the audit finds `format` gaps not already covered in `basics.spec.ts`, `toolbar.spec.ts` or `paste-whatsapp.spec.ts`)
- `__test__/bds-text-editor.marks.spec.ts` (extend: created in T12 with 16 tests; gaps only, found by the audit below)
- `__test__/bds-text-editor.emoji-limit.spec.ts` (create)

**Audit first (added 2026-12-10):** before writing any spec, map each bullet below to existing coverage in `__test__/*.spec.ts` (T10 to T14 added specs in `basics`, `labels`, `marks`, `paste-whatsapp`) and write only the gaps; report the mapping table.

**Unit tests to cover:**

- `format` — default `'text'`; unknown value warns and behaves as text; runtime switch keeps the value and fires no change event; default toolbar per format with and without the `toolbar` attribute; ids not allowed in the format are ignored with a warning.
- `marks` — each tool toggles its mark and updates `value`; `aria-pressed` on the inner button follows the cursor; shortcuts; a toggle that does not fit is refused and announced; readonly hides and disabled disables the mark buttons; `insertText` and `insertField` insert unformatted.
- `emoji-limit` — FM-TE-25: when room runs out while the picker is open, the picker stays open; a pick that does not fit is rejected, closes the picker and returns focus to the editor (`ai-work/testing/failure-modes/bds-text-editor.md`).
- Coverage-phase only (≥80%); mutation testing deferred to T21. No ticket IDs in `describe`/`it` names.

**Manual test:** N/A — validated via `pnpm test` (`--max-workers=2`) and the coverage report.

**Results (2026-12-10):**

- Audit: format items (default, unknown value, runtime switch, whatsapp default toolbar) and mark items (pressed value, cursor following, readonly/disabled, insertion unformatted, render counts, tooltip handlers) were gaps; the `text` default toolbar was already covered. Mapping table is in the subagent report summary above; only gaps were written.
- Specs: new `bds-text-editor.format.spec.ts` (39 tests), `bds-text-editor.marks.spec.ts` extended from 16 to 80 tests (T12 tests kept), new `bds-text-editor.emoji-limit.spec.ts` (22 tests, FM-TE-25). Editor and emoji-picker folders: 28 suites, 1,988 tests (baseline 26 and 1,863); ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors. No existing spec changed, no production code touched.
- Coverage (editor + picker folders): 98.34% statements, 90.99% branches, 99.04% lines. No file under 80% statements or lines. Branches under 80%: `tools/` 79.54 and `toolbar-state.ts` 79.16 (default-argument and optional-chaining branches reached only by pure specs: T16).
- The T11 pin is in place: `insertText("*hi*")` and typed `*hi*` stay literal while editing; setting the value again reads it back as bold.
- Not pinned: inner-button `aria-pressed` end to end (mock-doc has no `MutationObserver`; live forwarding stays in `bds-button-aria-pressed.spec.ts`, manual QA covered the browser).
- Findings with no test written, tracked as T25 (decisions) and in T27 (catalog): bold over a code range is a silent no-op that announces "Bold off"; `isActive` is true when any part of a selection carries the mark (only the fully marked case is pinned); `format` cleared to `undefined` or `""` warns `Unknown format "undefined"`; mid-word unformatted insertion (`Hello *br*XY*ave* world`) re-parses as one bold span after a reload (ADR 0026 trade-off, also applies to `insertField`); `applyFormat` branch for an unchanged schema (lines 747-748) is unreachable until two formats share a schema; `buildToolContext().fitsLimit` is not called by any tool.

**Commit:** `test(web-components): EOA-22368 cover text editor formats and whatsapp tools`

### Task 16: Pure specs per tool and format

**Status:** done (2026-12-10)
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

**Results (2026-12-10):**

- Six new pure spec files, 1,410 tests (`tools/__test__/registry`, `toolbar-state`, `marks`; `formats/__test__/text`, `index`, `whatsapp`; `it.each` throughout, no DOM). Editor and emoji-picker folders: 34 suites, 3,460 tests; ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors; no source, plan or existing spec changed.
- Coverage (statements / branches / lines): `tools/` 100/100/100 (was 79.54 branches), `toolbar-state.ts` 100/100/100, `mark-tool.tsx` 100/100/100, `whatsapp.ts` 100/94.94/100 (remaining four branches are defensive fallbacks no input reaches), editor and picker aggregate 99.86/95.25/100.
- Whatsapp format: every ADR 0026 rule per marker, the T11 and T13 cases, canonical round trips, and two seeded populations of 2,500 strings each (no throws; a fixed point after at most two passes; `count` equals the serialised graphemes with field weights; no mark stacked on code).
- Findings in the format code (no spec asserts the desired behaviour; each is tracked in T26): (1) the serializer can write an opener followed by a space, for example `serialize(parse('~_a_ b~'))` is `_~a~_~ b~`, which reads back with the strike on " b" lost (against ADR 0026's rule that edge whitespace moves outside the markers); (2) marks directly adjacent to a field chip do not survive a reload: `[bold a][chip]` serialises to `*a*{{1}}`, which parses as literal text (a chip is a word character at boundaries), and `*a*{{1}}*b*` reloads as one bold span with literal asterisks; (3) `serialize(parse(x))` is not a fixed point after one pass for about 0.01% of marker-dense strings (31 of 335,923 in an exhaustive run up to length 7, all settle on the second pass).
- Pinned as accepted behaviour: `_he_*_x_*_llo_`; `*a `b` c*` normalises to `*a* `b` *c*`; `*a**b*` shortens to `*ab*`; `*a*b*` is bold `a*b`; `see ~user and ~tilde~ done` strikes `user and ~tilde`. Surprises left unpinned: `€` is a word character while `$`, `£`, `¥` are boundaries; any astral character counts as a boundary.
- Not done: mutation probes against the sources (denied by the sandbox classifier; Stryker is T21).

**Commit:** `test(web-components): EOA-22368 add pure specs for text editor tools and formats`

### Task 17: JSDoc audit

**Status:** done (2026-12-10)
**Executor:** @frontend-subagent
**Files:** `bds-text-editor.tsx`, `bds-button.tsx` (modify only if needed)

**Acceptance criteria:**

- Every `@Prop`, `@Event` and `@Method` of `bds-text-editor` is re-read; the new `format` prop and any member whose behaviour changed (`toolbar` default per format, `value`) are 1–2 consumer-facing sentences, with no version labels.
- `bds-button` gained no member; its class-level JSDoc mentions that `aria-pressed` set on the host reaches the button, in one sentence.
- No JSDoc in `tools/types.ts`, `types/*.ts` or other type files.

**Manual test:** N/A — validated with `pnpm lint` and the generated `custom-elements.json`.

**Commit:** `docs(web-components): EOA-22368 audit text editor jsdoc for formats`

**Results (2026-12-10):**

- Changed two members, JSDoc only: `bds-text-editor` `value` now says "a string in the active `format`" instead of "plain text" (21 to 24 words); the `bds-button` class JSDoc gained one sentence saying `aria-pressed` and `aria-keyshortcuts` set on the host are forwarded to the inner button, with a parenthetical that `aria-keyshortcuts` is read once on load.
- Checked and left unchanged: `format`, `toolbar` (defaults per format already documented), `charCount`, `labels`, `disabled`, `readOnly`, `defaultValue`, all events and methods.
- ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors; the build regenerates `custom-elements.json` with the new text (generated files are gitignored).
- Left to T18 (MDX, not JSDoc): `insertText`/`insertField` insert without formatting (`insertText("*hi*")` stays literal while editing but reads back as bold after a reload); in `whatsapp` a formatting toggle can be refused because its markers count toward `charCount`; a `toolbar` assigned and later set back to `undefined` shows an empty toolbar, not the format default.
- Follow-up pass: the six longest prop docs (`toolbar`, `linkTransform`, `fieldsButton`, `format`, `charCount`, `labels`) were shortened; the `fieldsButton` accessible-name rule and `format` re-reading `value` on change are no longer in the JSDoc and are candidates for the T18 MDX.

### Task 18: Stories and MDX

**Status:** done (2026-12-10); pressed look approved by the user in Storybook
**Executor:** @documentation-subagent
**Files:** `apps/boreal-docs/src/stories/forms/bds-text-editor/bds-text-editor.stories.ts`, `.mdx`; `apps/boreal-docs/src/stories/actions/bds-button/bds-button.mdx` (modify)

**Acceptance criteria:**

- A "WhatsApp formatting" story: `format="whatsapp"`, default toolbar, fields, a counter, and a live readout of `value`.
- MDX: what `format` does; the WhatsApp markers and their rules in plain language (markers count towards the limit; formatting inside a word may not render in WhatsApp; markers typed by hand stay as text); the default toolbar per format; shortcuts; that `format` is meant to be set once. No version labels, no ticket IDs.
- `bds-button` MDX accessibility section: set `aria-pressed` on the host for toggle buttons; it reaches the inner button. One example.
- The pressed look (T14) is shown in the story and approved by the user here; record the approval in T14's status line.

**Manual test _(required — not waiveable)_:**

Run `pnpm dev:docs` and validate:

- [x] Given the new story, then the toolbar, pressed state and readout work as in T12. Pass: same behaviour as the playground.
- [x] Given the Source panel, then the snippet shows `format="whatsapp"`. Pass: shown.

**Commit:** `docs(docs): EOA-22368 document the whatsapp format of bds-text-editor`

**Results (2026-12-10):**

- Three files, +148/-9: `bds-text-editor.stories.ts` (`format` added to args and argTypes, `toolbar` may be unset, `WhatsappFormatting` story with a source override and a live `value` readout), `bds-text-editor.mdx` (new Formats section with WhatsApp markers, preview canvas, toolbar id table, labels table, accessibility and counter bullets, intro reworded so the value is no longer described as always plain text), `bds-button.mdx` (one Toggle buttons bullet and one example).
- Chromium, Storybook dev: default whatsapp toolbar shows Emoji, Link, Bold, Italic, Strikethrough, Code; clicking inside bold sets `aria-pressed="true"` on Bold only; Italic over `it` gives `...*on _it_s way*.` with readout and pressed state updated; counter 63/80; Properties table has a `format` row; Source panel shows `format="whatsapp"`. Only console errors: the external icon stylesheet (CORS) and a favicon.
- Not verified: speech output, Firefox and WebKit, `Ctrl+E` and `Ctrl+Shift+X` browser conflicts (T19); the "Bold on" text and the unknown-tool warning were not click-verified here.
- Side effect to accept or fix: the `Default` story's Source now shows `format="text"`. The story has no Fields menu because the brief said to keep the default toolbar.
- Memory candidate: `bds-button` removes `aria-pressed` from the host after reading it, so a toggle must keep its own state; the shipped example does.
- Added after review: one MDX paragraph on when a tool reads as pressed (whole selection carries the mark; a click on a mixed selection applies to all; no effect inside code), and the story helper text now says to select part of the bold text and press Bold.

### Task 19: QA: browsers, screen readers, React and Vue, WhatsApp rendering

**Status:** done (2026-12-10), run as five parts, one at a time, each confirmed by the user
**Executor:** @qa-subagent (the WhatsApp check and screen readers by the user)
**Files:** none (verification only; regressions become new tasks)

**Acceptance criteria:**

- Re-runs the manual tests of T3, T8, T10, T12, T13 and T14, plus a regression pass on the core tools with the v2 scenarios (Fields menu and limit, Link transform success, failure and invalid URL, Emoji insertion, `Esc` and limit).
- Chromium, WebKit and Firefox; React and Vue through `dev:pack:react` and `dev:pack:vue` (never a live dev server against the wrappers).
- VoiceOver (and NVDA if available) announce the mark buttons as toggle buttons with their state.
- IME: composing text inside a bold range keeps the mark and respects the limit (Chromium via CDP as in v2; others approximated and recorded).
- WhatsApp rendering (user): three values produced by the editor (marks, nesting, a field inside bold, a line break inside bold) pasted into WhatsApp Web render as formatted. Results recorded here.

**Manual test (required):**

- [x] Given each referenced scenario in the three browsers, then the behaviour matches. Pass: no divergence.
- [x] Given the same scenarios through the React and Vue wrappers (including Vue `v-model` with `format="whatsapp"`), then the behaviour matches the raw component. Pass: no divergence.
- [x] Given the WhatsApp values, then WhatsApp renders the formatting. Pass: all render; any that do not are logged as a decision for the user.

**Commit:** N/A — verification task.

**Parts (added 2026-12-10):**

- **19a Raw component, Chromium** (@qa-subagent): re-run the playground scenarios of T3, T8, T10, T12, T13, T14 and T26, plus the v2 regression pass (Fields menu and limit, Link transform success, failure and invalid URL, Emoji insertion, `Esc` and limit). Includes IME in Chromium via CDP. Record results here.
- **19b Raw component, Firefox and WebKit** (@qa-subagent): the same scenarios, including tooltip hover in WebKit, forced-colours emulation where available, and the native `Mod+E` and `Mod+Shift+X` conflicts in each browser. Approximated IME recorded as such.
- **19c React and Vue** (@qa-subagent): the same scenarios through `dev:pack:react` and `dev:pack:vue` (never a live dev server), including Vue `v-model` with `format="whatsapp"`.
- **19d Screen readers** (user): VoiceOver on mixed selections and the toggle announcements; NVDA if available; Windows and Linux tooltip text.
- **19e WhatsApp rendering** (user): three values produced by the editor (marks, nesting, a field inside bold, a line break inside bold) pasted into WhatsApp Web; I prepare the values and a playground section. Also stored-value samples from the CKEditor 4 WhatsApp screens and real Safari forced colours.

**19a Results (2026-12-10, Chromium, raw component):**

- Passed: every playground scenario of T3, T8, T10, T11, T12 (mk-a, b, d, f, g, h), T13 (a to j), T26 (values and reloads); v2 regression for field insertion and length counting, Link valid, transform failure, long URL and `javascript:` rejection, emoji grapheme counting, `Esc` at the limit, popover `Esc` and focus return, `Alt+F10`, read-only and disabled states, form reset, submit and FACE value, no events on load, mixed selection (one click applies to all); IME through CDP (`Input.imeSetComposition` and `Input.insertText`, not a real OS IME): composing inside bold keeps the mark, a composition at the limit is announced and its commit refused, nothing stays stuck. Console at load shows only the five known playground warnings.
- Incomplete, to rerun: bold over a real code mark (the setup did not create one), the Mod+B / Mod+E / Mod+Shift+X steps of mk-c and mk-e (the run used Control, which is not Mod on macOS), Fields menu `Esc` with focus return, Link transform success (the stub returned the URL unchanged).
- Findings, no fix made: (1) a refused Fields insertion at the limit is silent to assistive technology, while a refused typed character announces "Character limit reached"; (2) the first click on a button after picking a field was swallowed once (repro: t27-4, insert "First name", then click the reload button; an unrelated button worked) and is not isolated; (3) the Fields menu was once hidden with size 0 in a session with many interacted editors and did not reproduce; (4) `not a url` is inserted as plain text without `invalidUrl` because the sanitiser only blocks unsafe schemes; (5) the T26 Pass wording asks for no marker next to the space and a plain space, which cannot hold where two differently marked runs meet; (6) wa-5: typing at the end of a bold run at the limit extends the bold (`*abcxxxxxxx*`), unlike the playground's example `*abc*xxxxxxx`.
- Incident: while stopping its dev server on port 3334 the subagent killed every process listening there, including a Brave Browser network-service helper (pid 2649) that it had not started. Brave normally respawns it; open Brave tabs may need a reload. Nothing else was touched.

**19b Results (2026-12-10, Firefox and WebKit, Playwright; Chromium only for comparisons):**

- Same outcome as Chromium for every playground scenario of T3, T8, T10, T11, T12 (except mk-h, not run), T13 (a to j, real clipboard plus real Meta+V; Firefox drops `clipboardData` on a synthetic `ClipboardEvent`), T26, and the v2 regression pass; events once per edit and none on load. Console: the five known warnings only, plus about 90 Firefox-only `glyf: Glyph bbox was incorrect` notices from the icon font (not app code).
- Reruns: bold over a real code mark is a silent no-op in both browsers (code-only: value unchanged, no event, no new live text; plain+code+plain: bold applied to the plain parts only); Meta+B, Meta+I, Meta+Shift+X and Meta+E apply the marks with `preventDefault` in all three browsers (browser-level stealing cannot be observed through Playwright and needs a real Mac); Link transform success inserts `https://example.com/a?x=1`; Fields menu `Esc` returns focus to the Fields trigger, not the editing area.
- Pressed Bold computed style is identical in the three browsers: background rgb(158, 197, 255), border 1px rgb(10, 91, 252), button colour rgb(39, 42, 47), icon colour rgb(2, 48, 117). Forced colours (emulated): the pressed button stays distinguishable in all three; WebKit emulation is partial and the icon's computed colour differs from Chromium (white) without a known reason; real Windows High Contrast and real Safari untested.
- Tooltips: hover and focus show "Bold (⌘B)" and the other shortcuts in all three, and no `aria-describedby` on mark buttons; `Esc` closes a focus-opened tooltip but not a hover-opened one; id uniqueness not re-checked (T22 specs cover it).
- IME (Firefox and WebKit): synthetic composition events only, an approximation that shows the mark kept and the limit enforced on composed text; it is not a real-IME result.
- New findings, nothing fixed: (D1, high) mark buttons are not reachable by keyboard: from the editor Tab goes to Insert emoji, Tab again returns to the editor, ArrowRight cycles Emoji and Link only, in all three browsers including Chromium; to be diagnosed before 19c (T12 step 4 expects Tab to Bold); (D3) `Esc` does not dismiss a hover-opened mark tooltip (WCAG 1.4.13); (D2) Fields menu `Esc` focus target to be decided; (T23) the silent Fields refusal is confirmed in all three browsers; T26 step 4 wording in the playground is unsatisfiable.
- Processes: all started PIDs were recorded and stopped by PID; nothing was killed by port; port 3333 untouched.

**D1 diagnosis (2026-12-10): not a defect.** QA's focus had left `mk-a` and entered the toolbar of the next playground editor (`mk-b`, `format="text"`, where `bold` is ignored), so only Emoji and Link cycled; the dump did not name the owning editor. In `mk-a` real Chromium keypresses reach all six buttons with arrows (entered by Shift+Tab or `Alt+F10` from the editor; Home and End go to Emoji and Code), and the toolbar is a single Tab stop by design, which is the expected toolbar pattern. The T12 playground step now reads "Alt+F10 or Shift+Tab to enter the toolbar, ArrowRight to Bold, Space" and the T26 Pass wording says the space sits outside the markers of every range. The only real keyboard gap is a disabled mark button leaving the roving set (T24). A spec asserting that the default whatsapp editor has six toolbar buttons with one `tabindex="0"` and that ArrowRight reaches Bold does not exist; it is optional and not added. No process was killed by port; the user's server on 3333 was untouched.

**19c Results (2026-12-10, React and Vue, Chromium only, through `dev:pack:react` and `dev:pack:vue`):**

- No divergence from the raw component in any scenario run. Toolbar per format, `toolbar=""` and a `toolbar` set then removed (empty toolbar, as raw); marks by Meta+B (pressed state follows the caret, mixed selection applies to all, "Bold off", bold over code leaves the value unchanged); tooltips on hover and keyboard focus; value flow (typing gives one `bdsInput` and one `valueChange` per edit and none on mount, bound state equals `el.value`, `~_a_ b~` plus an edit gives `_~a~_ ~bx~`, a runtime `format` switch re-reads the value without `bdsInput` or `valueChange`); real clipboard paste of `*a* _b_ ~c~` (three runs, one `bdsInput` and one `valueChange`); `fields` prop and the Fields menu, `charCount` 12 with the counter, typing stops at 12/12 with "Character limit reached" in a polite live region; form submit carries the value and reset restores `defaultValue`. Console: 0 warnings and 0 errors in both (only the icon-only-button INFO lines the raw page also logs).
- Observations, no fix: a programmatic value set emits `valueChange` once in raw, React and Vue, and no `bdsInput` or `bdsChange`; `bdsChange` fires on blur after a value change (commit semantics, see T13); with the selection inside code, Bold, Italic and Strikethrough look greyed in both wrappers although `aria-disabled` is false (T25 decided they stay enabled), the raw look was not compared in a screenshot.
- Not run: Firefox and WebKit through the wrappers, IME through the wrappers, markers counted at the limit through the wrappers, FormData parity for the fields value, `Esc` on a hover tooltip through the wrappers.
- Cleanup: the temporary playground pages and the pipeline-modified `package.json` and lockfile changes were reverted by hand (the pipeline's own cleanup did not run after the subagent stopped it); git status shows only the local playground and the new keyboard spec. Each started PID was stopped by PID; port 3333 and the browsers were untouched.

**19d and 19e Results (2026-12-10, reported by the user):** passed (screen readers and the WhatsApp Web rendering of the three values). Exact notes were not provided; recorded as passed on the user's word.

**Greyed look inside code (checked 2026-12-10, Chromium, raw component):** not a defect. Inside a code range Bold, Italic and Strikethrough compute to the same values as in a plain word (not disabled, `aria-disabled` absent, opacity 1, icon rgb(138, 142, 150)); only a `disabled` editor greys them (icon rgb(182, 184, 190), `cursor: not-allowed`). The grey seen in the wrappers is most likely the normal unpressed icon colour next to the blue pressed Code button; the wrappers were not measured. No code path or style keys the buttons to a code selection (`mark-tool.tsx` enables from `editable` only). A visible disabled look inside code stays the "disable inside code" polish item for T27. The run's Shift+Tab from the editor did not reach the toolbar, unlike the D1 diagnosis where it did; focus was set programmatically instead, so the keyboard entry was not re-confirmed there.

### Task 20: Bundle check

**Status:** done (2026-12-11); the user accepted the editor-chunk reading of the criterion, `bds-button` growth recorded as a known cost; no commit
**Executor:** main thread
**Files:** none

**Acceptance criteria:**

- Production `stencil build` (`--max-workers=2`): the `bds-text-editor` entry chunk gzipped size recorded against T1; growth comes only from the format mechanism, the add-on contract and the four mark tools (no new dependency); no ProseMirror code in other components' chunks.
- Result recorded in this plan and in the research doc's F10.

**Manual test:** N/A — measurement task.

**Commit:** N/A.

**Results (2026-12-11):** production `stencil build --prod --max-workers=2`, Node 22.23.3, Stencil 4.45.2, HEAD `21714359`. T1 made no commit, so the baseline is the branch base `1b88ed36`, rebuilt in a throwaway worktree and byte-identical to T1 (622,475 raw, 147,114 gzipped; lazy chunk 246,619 and 73,359).

| File | T1 raw | HEAD raw | Delta | T1 gz | HEAD gz | Delta |
|---|---|---|---|---|---|---|
| `dist/esm/bds-text-editor.entry.js` | 622,475 | 664,269 | +41,794 (+6.71%) | 147,114 | 156,006 | +8,892 (+6.04%) |
| `www/build` lazy editor chunk | 246,619 | 268,157 | +21,538 (+8.73%) | 73,359 | 78,968 | +5,609 (+7.65%) |

- Editor chunk growth by source (esm raw / gz): add-on contract +3,037 / +707; format mechanism (prop, serializer, paste parsing) +17,100 / +4,438; mark tools (tools, CSS, edge cases, serializer fix) +21,416 / +3,685; the T23 and T24 accessibility commits +241 / +62. So 99.4% of the growth comes from the three named sources.
- Other chunks: `bds-button.entry.js` +9,909 raw / +967 gz (T8 `aria-pressed` and T24 `aria-disabled` forwarding and styles; the button SCSS mixin is included 12 times, which repeats each new rule per variant); `bds-tooltip_2` +117 / +45; shared `Icons` +96 / +32 (three icon names); loader and `boreal-web-components.js` +119 raw each. Every other `dist/esm` file is byte-identical.
- No new dependency (`package.json` and `pnpm-lock.yaml` unchanged since the base). ProseMirror code appears only in the text-editor chunk (`bds-emoji-picker` has none).
- Not measured: each of the four mark tools alone, tree-shaking effects. A 4-byte gzip jitter between two base builds is unexplained.

### Task 21: Mutation testing (helper and new units)

**Status:** done (2026-12-11), commit `bac63950`
**Executor:** @testing-subagent
**Files:** spec files of the units below (extended only to kill survivors); Stryker configs stay on the local-only branch

**Acceptance criteria:**

- Units: `helpers/serializer.ts`, `helpers/counter.ts` (86.96% at T1), `helpers/plugins/limit.ts`, `helpers/plugins/plain-paste.ts`, `bds-emoji-picker/helpers/emojiSearch.ts`, `formats/text.ts`, `formats/whatsapp.ts`, `tools/registry.ts`, `tools/toolbar-state.ts`, `tools/marks/*`, and the forwarding lines of `bds-button.tsx` (Stryker `mutate` line range).
- Out of scope (2026-12-09, user): `bds-text-editor.tsx`, `bds-emoji-picker.tsx` and `bds-toolbar.tsx`. Their suites make a run take hours (see T1 and `.agents/memory/mutation-testing-workflow-decisions.md`).
- Each unit reaches a mutation score of at least 90%; survivors are killed by extending the existing spec of the behaviour, or documented as equivalent mutants with a reason.
- Run per unit, one at a time, `concurrency: 2`, on `local/mutation-testing-EOA-22368` (configs in `stash@{0}`); no Stryker file is committed. Scores recorded here and in the follow-ups draft §18.

**Manual test:** N/A — validated by the Stryker reports.

**Commit:** `test(web-components): EOA-22368 close mutation survivors in text editor units`

**Results (2026-12-11):** Stryker 10.1.1 (`core` and `jest-runner`, registry latest) installed in the scratchpad only, no repo file changed; one local line added to `.git/info/exclude`; each unit runs only its own specs (`concurrency: 2`, `maxWorkers: 1`, 30 s timeout), so runs took seconds to minutes. Score is (killed + timeout) / total; crash mutants are excluded.

| Unit | Mutants | Before | After |
|---|---|---|---|
| `helpers/counter.ts` | 69 | 86.96% | 91.30% |
| `formats/text.ts` | 2 | 100% | 100% |
| `helpers/serializer.ts` | 78 | 96.15% | 98.72% |
| `helpers/plugins/limit.ts` | 30 | 100% | 100% |
| `helpers/plugins/plain-paste.ts` | 213 | 87.32% | 95.31% |
| `bds-emoji-picker/helpers/emojiSearch.ts` | 26 | 96.15% | 100% |
| `formats/whatsapp.ts` | 486 | 85.80% | 92.80% (31 min run, 51 timeouts from mutants that loop `settleEdgeSpace`) |
| `tools/registry.ts` | 56 | 100% | 100% |
| `tools/toolbar-state.ts` | 36 | 97.22% | 100% (the survivor's line re-run) |
| `tools/marks/marks.ts` | 56 | 96.43% | 100% |
| `tools/marks/mark-tool.tsx` | 128 | 92.13% | 95.28% |
| `bds-button.tsx` forwarding lines (10-16, 123-136, 167, 179-209, 255-259, 276-288, 307-310) | 87 | 98.78% | 100% |

- Spec changes only: nine existing spec files extended (+386, -1 which is an import extended in `marks.spec.ts`); no assertion weakened or deleted, no new spec file, no production code touched, no real bug found. Jest on the nine specs: 1,751 tests pass; ESLint and Prettier clean.
- Survivors left, all documented: `counter.ts` 6, `serializer.ts` 1, `plain-paste.ts` 9 plus 1 unreachable, `mark-tool.tsx` 6, `whatsapp.ts` 34 plus 1 unreachable (mostly proven equivalent, or equivalent because the next `settleEdgeSpace` pass reaches the same result). String-literal mutants inside a comparison differ only for Stryker's sentinel input.
- Unproven: eight `trimRun` edge-peeling mutants in `whatsapp.ts` (88:10, 95:7, 102:7 and their blocks). A differential search (exhaustive up to length 3 over 54 item types, length 4 over 20, 40,000 random documents up to length 7, comparing `serialize` and `count`) found no difference. They may be dead code. See T28.
- Rerun: `cd /private/tmp/claude-502/s/900554811635/scratchpad/stryker && ./run.sh <name> "<mutate globs>" "<spec paths>"` (the scratchpad may be cleared by a reboot).
- Interruption: the user stopped the subagent during a full `whatsapp.ts` run that had stalled at 138 of 486; only that run was stopped (by PID) and redone.

### Task 22: Unique `aria-describedby` ids in `bds-tooltip`

**Status:** done (2026-12-09, option a, user approved), commit `46180b58`
**Executor:** @frontend-subagent
**Files:** `packages/boreal-web-components/src/components/overlays/bds-tooltip/bds-tooltip.tsx` (modify), its specs

Every `bds-tooltip` renders `id="tooltip-content"`, so with many tooltips on a page each button's `aria-describedby="tooltip-content"` resolves to the first one. The four mark buttons per editor add more exposure. Options: (a) fix `bds-tooltip` with per-instance ids (affects every consumer, so a wider regression pass); (b) take the tooltip off the mark buttons and carry the shortcut through `aria-keyshortcuts` and the label; (c) ship as is and log. Decide with the user.

**Results (2026-12-09):** Same defect as `ai-work/qa/bug-reports/2026-11-30-bds-tooltip-bug-001.md`. Fixed per its suggested fix (`createId` per instance for the content id and `aria-describedby`); two specs added and one updated in `bds-tooltip-keyboard.spec.ts`; `bds-tooltip` folder 59 tests and consumer folders 2,332 tests pass; bug report updated. Suggested commit: `fix(web-components): EOA-22368 give each bds-tooltip a unique content id`.

### Task 23: Limit refusals: re-announce repeats and announce refused field picks

**Status:** done (2026-12-10); VoiceOver recheck by the user is optional follow-up (found 2026-12-09 in T12 QA)
**Executor:** @frontend-subagent

A second refusal at the limit does not change the live-region text, so assistive technology is not told again, and the "limit reached" text can remain after the limit is no longer reached. Existing behaviour of the limit announcement path (not introduced by T12). Check against ADR 0022 and decide whether it belongs in this phase or in a bug ticket.

**Scope addition (2026-12-10, from 19a, user confirmed):** a Fields pick refused at the limit announces nothing, while a refused typed character announces "Character limit reached". Announce refused field insertions through the same live-region path, decided together with the repeated-refusal re-announcement above.

**Design decided (user, 2026-12-10):** one shared announce helper (clear the live region, then set the message on the next animation frame, as the mark-toggle announcement already does) used by the limit, "N characters left" and mark-toggle announcements, so identical messages are re-announced; a refused Fields-menu pick announces "Character limit reached" like a refused typed character; the public `insertText` and `insertField` methods stay silent and return `false` (ADR 0022 contract; application code may call them without user action); nothing is announced when `charCount` is 0. Specs: second identical refusal re-announces, refused Fields pick announces, public methods silent. Manual test: Chromium on the Fields menu and on repeated typing at the limit, then a VoiceOver recheck by the user. One MDX sentence on the behaviour. The amendment is already in the local ADR 0026 (decision item 4); its Confluence copy is carried by T27.

**Results (2026-12-10):**

- `bds-text-editor.tsx` (+37/-15): one private `announce(message)` helper (clear, then set on the next animation frame, cancelling a pending frame) used by the limit, "N characters left" and mark-toggle announcements, so identical messages are re-announced; `clearAnnouncement` and `cancelAnnouncementFrame` back it and `disconnectedCallback` uses the cancel; a refused Fields-menu pick announces `limitReached` through an optional `announceRefusal` flag on `insert` and `insertFieldToken` that only `handleFieldSelect` sets; public `insertText` and `insertField`, the emoji path and the link path stay silent and return `false`.
- Extra mechanism: a mark toggle on a range calls `announceMarkToggle` inside `appendTransaction`, before `handleDocChange` runs for the same transaction, so cancelling the pending frame in the doc-change reset swallowed "Bold on". A private flag `announcementSurvivesDocChange` protects it; the alternative is a non-cancelling reset, which leaves a stale-message window of at most one frame. Decision pending.
- Specs: new `bds-text-editor.announcement.spec.ts` (21 tests); `a11y`, `labels` and `marks` specs adapted to flush a frame (four limit assertions in `marks` now await the frame; the spec "does not render the message again when the next inputs are rejected too" was replaced by "keeps the message while the next inputs are rejected too", since its premise no longer holds). With the production file at HEAD, 9 of the 21 new tests fail; 10 marks specs fail with the flag bypassed. Text-editor plus emoji-picker folders 36 suites, 3,542 tests; ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors.
- Chromium (port 3335): a refused Fields pick reads "Character limit reached" and the value is unchanged; a second refusal clears and sets again (`['', msg]`); two typed refusals give `['', msg, '', msg]`; `insertText('x')` and `insertField('token')` return `false` with no live-region change; the "20 characters left" message announces once on entering the threshold and again after leaving and re-entering; a ranged Bold toggle still announces "Bold on". Finding: the Fields menu disables an option that does not fit, so a real refusal through the menu is reachable only when an option is stale-enabled; the 19a observation came from a scripted pick, so the practical gain of the Fields announcement is small and the repeated-refusal fix is the main effect.
- Left: one MDX sentence and the Confluence copy of ADR 0026 (T27); VoiceOver recheck by the user.
- Decision (user, 2026-12-10): the doc-change flag was dropped; `handleDocChange` clears the text without cancelling the pending frame, so a ranged "Bold on" is not swallowed and a stale message can appear for at most one frame. The two pending-frame-after-accepted-edit specs were deleted (announcement spec now 19 tests), and the replaced "keeps the message while the next inputs are rejected too" spec is approved. Final: 4 tracked files +35/-24 plus the new spec; announcement, marks, a11y and labels specs 291 tests; text-editor plus emoji-picker folders 36 suites, 3,540 tests; ESLint, Prettier clean; `tsc --noEmit` 21 unrelated. Chromium: select all then Meta+B logs `['Bold on']`, again logs `['Bold on', '', 'Bold off']`.

### Task 24: Keep unavailable toolbar buttons keyboard-reachable

**Status:** done (2026-12-11), commits `412b8c91` (code and specs) and `21714359` (docs)
**Executor:** @frontend-subagent

The `toolbar` guide recommends `aria-disabled="true"` instead of the native `disabled` attribute, so a disabled control stays focusable and reachable by arrow keys and users can discover it. `bds-button` uses native `disabled`, so a disabled mark tool drops out of keyboard reach. Not changed in this phase: it alters `bds-button` for every consumer and needs its own wrapper-parity and regression pass. Decide whether to change `bds-button` or only the editor toolbar's tools, and record the decision in the new ticket. Source: digest entry "toggle button pressed state" in `ai-docs/guidelines/modern-web-patterns.md`. The earlier ticket draft was folded into this task and deleted on 2026-12-11.

**Decisions (user, 2026-12-10):** (1) opt-in on `bds-button`, not a global change: the host `aria-disabled` is forwarded to the inner button like `aria-pressed` and `aria-keyshortcuts`, activation is ignored while it is `"true"`, and the `disabled` prop keeps its current behaviour for every consumer; the disabled look gets a hook for the `aria-disabled` state. (2) Scope: only a tool that is temporarily unavailable (for example the emoji button when no space is left) stays reachable; a disabled or read-only editor keeps the native `disabled` and its current behaviour. (3) The unavailable tool is explained with the existing `limitReached` label (no new label key).

**Acceptance criteria:**

- `bds-button`: a host `aria-disabled` reaches the inner button (kept in sync after load, like `aria-pressed`), the inner button stays focusable and in the roving set, clicks and Enter or Space do nothing and emit no `bdsClick` while it is `"true"`, the disabled style applies, and the `disabled` prop, loading state and every existing spec are unchanged.
- `bds-text-editor`: a tool that is unavailable for lack of space sets `aria-disabled` and not `disabled`; a disabled editor keeps `disabled`; the unavailable tool is described with `labels.limitReached`; the roving set and `Alt+F10` include it.
- Specs: focus, arrow-key movement and ignored activation on an `aria-disabled` button; no `bdsClick`; editor specs for the no-space case and for the disabled editor; the existing keyboard spec updated where it pins the disabled behaviour.
- Docs: the `bds-button` MDX accessibility section and the text editor MDX; JSDoc kept to one sentence.
- Manual test: Chromium keyboard check (arrow keys reach the unavailable emoji button, Space does nothing, screen-reader text), then React and Vue through the pack pipelines; the T27 catalog gets its rows.
- Playground (local file `packages/boreal-web-components/src/index.html`, never committed): two new sections appended in the existing layout (h3 title, steps, Pass line, then the editor or button with a readout and an event log), authored in the QA step before the manual test: `button-aria-disabled-t24` (a toolbar of plain `bds-button` elements with a host `aria-disabled="true"` next to a `disabled` one and a normal one: arrow keys reach the `aria-disabled` button and skip the `disabled` one, click, Enter and Space emit no `bdsClick` and do not submit a surrounding form, the disabled look with no hover change, `aria-disabled` removed from the host, set to `true` and `false` at runtime (removing the attribute after load is not seen, same limit as `aria-pressed`), and `disabled` plus `aria-disabled` together) and `editor-unavailable-tool-t24` (a whatsapp editor with `charCount` at the limit so the emoji button is unavailable: it stays in the arrow-key set and the `Alt+F10` path, has `aria-disabled="true"` and not `disabled`, activation does nothing, the `limitReached` description, focus is kept when a focused tool becomes unavailable; the same editor with `disabled` and with `readonly` for the unchanged behaviour). The QA subagent runs them in Chromium and in the React and Vue pack runs where applicable.
- The Jira ticket draft for this change was superseded by this task and deleted on 2026-12-11 (user decision); the opt-in, the per-tool scope and the explanation through the accessible name are the decisions it asked for.

**Results (2026-12-10, implementation and specs):**

- `bds-button` (tsx and scss): host `aria-disabled` forwarded like `aria-pressed` (read at load, synced by the existing observer now watching `aria-disabled` and `aria-pressed`, removed from the host, normalised to `'true'`/`'false'`); a `softDisabled` getter (`aria-disabled` true and neither `disabled` nor `loading`); while soft-disabled the inner button stays focusable and not natively disabled, Enter and Space emit no `bdsClick`, a native click gets `preventDefault` and `stopPropagation` (a `type="submit"` form is not submitted), classes `bds-button--is-disabled` and `bds-button--is-aria-disabled` apply, hover, active and state-active are overridden, the focus ring is kept; `disabled` and `loading` win and behave as before.
- `bds-text-editor.tsx`: a `noSpaceLeft` getter; the emoji button has `disabled={isDisabled}` and `aria-disabled` always `'true'` or `'false'`; `handleEmojiToggle` also returns early when unavailable. The emoji tool is the only space-dependent tool (link and Fields trigger depend on `isDisabled`, Fields options are menu items, mark tools refuse through the limit plugin with an announcement). The roving selector `button:not([disabled])` already includes an `aria-disabled` button.
- Description text, shipped for decision: a focus handler on the emoji button calls the shared `announce()` with `labels.limitReached`. `aria-describedby` through a slotted `bds-tooltip` or forwarded from `bds-button` does not hold: the editor's managed emoji `bds-popover` auto-discovers the same inner button and its `setAnchorElement(host)` unsubscribes and removes `aria-describedby`, `aria-haspopup`, `aria-expanded` and `part`. Alternative: append the label to the accessible name while unavailable.
- Specs: new `bds-button-aria-disabled.spec.ts` (34), `bds-text-editor.toolbar-unavailable.spec.ts` (30), 2 added to `bds-toolbar.roving-tabindex.spec.ts`; `FakeMutationObserver` moved to `bds-button.test-utils.ts`. Existing assertions changed because they pinned native `disabled` at the limit: `aria-pressed` spec (observer filter), `a11y` spec (3 tests), `emoji` and `emoji-limit` specs (12 assertions became `isEmojiToolUnavailable`). Revert-proof: 20 of 34, 11 of 30, 1, 6, 6 and 3 failing. Actions folder 552 tests; `bds-toolbar` 116; text-editor with emoji picker 37 suites, 3,570 tests; ESLint, Prettier clean; `tsc --noEmit` 21 unrelated.
- Observation for T27: the managed popover writes `aria-describedby`, `aria-haspopup` and `aria-expanded` onto the `bds-button` host, where they do nothing for assistive technology, so the emoji and link buttons probably never expose `aria-expanded` (existing behaviour, candidate ticket). Other `bds-button` consumers that could adopt the opt-in: `bds-pagination` prev/next, `bds-date-picker` header buttons.

**Decision and docs (2026-12-10):** the unavailable emoji tool is explained by its accessible name (option B, chosen by the user): while there is no space and the editor is not disabled, the name is `${labels.insertEmoji}. ${labels.limitReached}` with `aria-disabled="true"`; the focus handler and the extra announcement were removed; the existing-spec edits were approved (aria-pressed observer filter, three a11y tests, twelve emoji and emoji-limit assertions). Final numbers: `bds-button` aria-disabled spec 34 tests (20 fail with production reverted), editor `toolbar-unavailable` spec 30 (11 fail), actions folder 552 tests, `bds-toolbar` 116, text-editor with emoji picker 37 suites and 3,570 tests, ESLint and Prettier clean, `tsc --noEmit` 21 unrelated. Docs: `bds-button.mdx` one bullet and one example for the opt-in (existing disabled sentence verified unchanged), `bds-text-editor.mdx` the limit announcement merged into the Screen reader announcements list, an Emoji-tool-at-the-limit accessibility bullet, and two stale lines corrected ("disabled" became "does nothing"/"stays focusable"); Storybook's MDX `compile` accepts both files, not rendered in a browser.

**QA, Chromium (2026-12-10):** every scenario passes (arrow reach, no `bdsClick`, no form submit, disabled look, focus ring `0 0 0 1px #fff, 0 0 0 3px rgb(158,197,255)` identical to a normal button, `disabled` and `loading` win, Emoji at the limit reachable and inert with the name suffix, focus kept both ways, live region untouched on focus, disabled and read-only unchanged, T8 and mark-tool roving unchanged) except one criterion: `removeAttribute('aria-disabled')` after load does not re-enable, because the host attribute is consumed at load and after every set. Decision: amend the criterion (only `"true"` and `"false"` are observed), the same limit as `aria-pressed`; the MDX bullet and example now use `setAttribute('aria-disabled', 'false')`. Observations for T27: Escape from the emoji popover returns focus to the editor body, not the Emoji button (pre-existing, also in `t3-emoji-link`); the unavailable Emoji has a white background where the native-disabled one is transparent (visible only on a non-white editor background). 

**QA, React and Vue (2026-12-11, Chromium via the pack pipelines):** both pass with no behavioural divergence from raw: arrow reach and skip of the native disabled button, no `bdsClick` and no form submit on click, Enter and Space, a bound `aria-disabled` toggling between `"true"` and `"false"` enables and disables correctly, the Emoji tool at the limit has the suffixed name, `aria-disabled="true"`, is reachable by Alt+F10 and arrows, opens no popover, and returns to normal when space returns. Console: 0 errors in Vue, 1 favicon 404 in React; five load-time "No accessible name found" warnings and five "Icon-only button" infos for `bds-button` elements that do have slot text (raw not compared in that session). Temporary test-app edits and pipeline changes were reverted; `git status` matches the start. Observations for T27 (candidate tasks): the load-time bds-button warnings in the wrappers (check against raw first); `scripts-boreal` publish.js leaves modified package files, tarballs and the `pnpm dev` child behind after SIGINT. Not run: Firefox and WebKit through the wrappers.

### Task 25: Mark-toggle edge cases found by T15

**Status:** done (2026-12-10)
**Executor:** @frontend-subagent

Three behaviours were found while writing T15 and are unspecified, so no spec pins them yet:

- Bold applied over a code range is a silent no-op (the `code` mark excludes the others) and the live region still announces "Bold off". Options: do not announce when the document did not change; and/or disable the Bold, Italic and Strikethrough buttons while the selection is inside code.
- `isActive` is true when any part of a selection carries the mark. Decide whether a partially marked selection reads as pressed, as mixed, or as not pressed, then pin it.
- `format` set to `undefined` or `""` (cleared attribute) warns `Unknown format "undefined"`. Decide whether a cleared value falls back to `text` silently.

Decide each with the user before implementing; add specs to `bds-text-editor.marks.spec.ts` and `bds-text-editor.format.spec.ts`.

**Decisions (user accepted the recommendations, 2026-12-10):** (1) a toggle that changes neither the document nor the stored marks is a silent no-op and is not dispatched; buttons stay enabled inside code; "disable inside code" is a possible polish item for T27. (2) pressed only when the whole selection carries the mark; a click or shortcut on a mixed selection applies the mark to all of it (`toggleMark(type, undefined, { removeWhenPresent: false })`, available since prosemirror-commands 1.6.0, installed 1.7.2). (3) `format` set to `undefined`, `null` or `""` falls back to `text` silently; other unknown strings still warn once per distinct value.

**Results (2026-12-10):**

- `tools/marks/mark-tool.tsx`: range pressed state requires every non-whitespace text node to carry the mark; nodes whose marks exclude the mark type (text in code, for Bold, Italic and Strikethrough) and whitespace-only edge text are skipped, as `toggleMark` does, so a selection mixing bold text and code reads pressed and removes; chips are ignored in the check (a chip-only selection falls back to `rangeHasMark` and is markable). The pressed branch uses the default `toggleMark` (removes), the not-pressed branch uses `removeWhenPresent: false`. A no-op is detected before dispatch (a no-op `addMark` still yields a new document object, which the adapter would have treated as an edit and emitted `bdsInput`/`valueChange`); the shortcut still returns handled. `formats/index.ts` gains `isFormatUnset`; `bds-text-editor.tsx` skips the unknown-format warning for unset values.
- Specs: `marks.spec.ts` +40 and `format.spec.ts` +22 tests; with the production changes reverted 26 and 7 of them fail. Editor and emoji-picker folders 28 suites, 2,050 tests; `bds-toolbar` 114; `bds-button` 162; ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors.
- Chromium (`mk-a`): mixed selection reads not pressed, click gives `Hello *brave world*` and "Bold on", click again removes with "Bold off"; Bold, Italic and Ctrl+B over a code word leave the value and the live region unchanged; Bold over plain plus code applies to the plain part only and reads pressed. No errors.
- Note: Stencil ignores an `undefined` format set before the first load and keeps the default; the "left as set" case at mount covers `null` and `""`.


### Task 26: Whatsapp serializer round-trip findings from T16

**Status:** done (2026-12-10) (decisions taken 2026-12-10, user: fix finding 1 here; document finding 2 and accept finding 3 in ADR 0026 and the MDX)
**Executor:** @frontend-subagent

1. Edge whitespace inside a split range: the serializer can emit an opener or closer next to whitespace (`~_a_ b~` serialises to `_~a~_~ b~`), which the parser reads as literal text and so loses the strike on " b". ADR 0026 says markers sit against the text and edge whitespace moves outside. Fix in the whatsapp `serialize` so whitespace at the edges of every emitted range, including ranges split by a nested mark, is written outside the markers; then pin the exact strings in `formats/__test__/whatsapp.spec.ts`.
2. Marks adjacent to a field chip: `[bold a][chip]` serialises to `*a*{{1}}`, which reads back as literal text because a chip counts as a word character at boundaries (the same reason real WhatsApp does not format `*a*Bob`). The value cannot represent it, so the options are to document the limitation (a mark next to a chip needs a space or punctuation between them) or to prevent it in the editor. Recommendation: document.
3. `serialize(parse(x))` needs a second pass to settle for about 0.01% of marker-dense strings (adjacent same-marker pairs merge into a range containing literal marker characters). No limit violation. Recommendation: accept and document with the literal-marker note in ADR 0026.

**Results (2026-12-10):**

- Cause confirmed: `writeParagraph` pre-trims edge whitespace per mark run, but emission in the fixed nesting order can close and reopen a mark, creating a range that starts or ends with whitespace (`~_a_ b~` emitted `_~a~_~ b~`). Fix in `formats/whatsapp.ts` (+57/-3): the pre-trim stays (replacing it with one emission-level pass changed 95 of 20,000 already-clean docs), and a settle pass (`moveEdgeSpace`, repeated by `settleEdgeSpace` until stable) moves edge whitespace of every emitted range outside the markers, keeping only the marks it shares with its neighbours; field chips are never touched. `count` follows automatically.
- Before and after: `~_a_ b~` now serialises to `_~a~_ ~b~` (same length, 9) and reads back as italic+strike on `a`, a plain space, strike on `b`; `[a bold+italic][ italic][c bold+italic]` went from 13 to 11 characters.
- Specs: `formats/__test__/whatsapp.spec.ts` +38 tests (exact strings for two- and three-level nesting, trailing and leading mirrors, tabs, whitespace-only ranges, fields, read-back, and a 4,000-document seeded property check: no marker next to whitespace, stable after one parse where no marker touches a letter or chip, `count` equals the serialised length); one T16 assertion changed (`toHaveLength(9)` became `toBe('_~a~_ ~b~')`). With the old serializer 24 of the new specs fail. Editor and emoji-picker folders 34 suites, 3,498 tests; ESLint and Prettier clean; `tsc --noEmit` 21 unrelated errors.
- Numbers: exhaustive 335,923 strings up to length 7: 120 whitespace-next-to-marker violations before, 0 after; 31 two-pass cases before and after (finding 3, accepted); no string changed length. 200,000 random documents: 44,476 violated before, 0 now; none got longer, 7,785 got shorter, 0 clean documents changed. The paste fuzz was not re-run: the fix never lengthens, so the limit plugin only gets more permissive.
- ADR 0026 (local file) got the two paragraphs for findings 2 and 3 under Decision item 3; no other ADR text changed.
- Chromium manual test (playground `serializer-t27`): `~_a_ b~` loads with italic+strike on `a` and strike on ` b`, and after an edit the value is `_~a~_ ~b!~` (no marker next to a space); the split range built by hand gives `_~a~_ ~b~` (counter 9/12 equals the value length) and reloads into a second editor with the same value; a three-level case gives `*x ~y~ _~z~_*` with identical reload value; a bold `a` next to a chip gives `*a*first_name`, which reloads as literal text (the documented limitation, expected). No console errors, no events on load.
- Known consequence, accepted: in the live editor a struck range can include the space between two words (`<s> b</s>`), while the serialised value writes that space outside the markers, so after a reload the space is no longer struck. The value is what is stored; only the strike on whitespace differs. Same rule as ADR 0026 (edge whitespace moves outside the markers).

### Task 27: Failure-modes catalog and plan wrap-up

**Status:** done (2026-12-11, user: close phase 1 as done pending the pull request)
**Executor:** main thread
**Files:** `ai-work/testing/failure-modes/bds-text-editor.md`, this plan, `ai-work/plans/INDEX.md`, the v3 ticket draft

**Acceptance criteria:**

- New catalog rows for the WhatsApp format (marker edge cases, limit refusal of a toggle, paste truncation, runtime format switch), each pointing to its spec; FM-TE-25 marked covered by `bds-text-editor.emoji-limit.spec.ts`.
- Confluence ADR sync. The local ADRs and their Confluence pages are compared and the differences listed; every Confluence edit is shown to the user as exact text and applied only after approval (shared pages). Expected items:
  - ADR 0026 (Confluence page "ADR-0021"): the two paragraphs already in the local file (a mark directly against a field chip cannot be represented; a small share of marker-dense values need a second pass to settle), the serializer rule that edge whitespace of every emitted range, including ranges split by nesting, moves outside the markers, and the notes still waiting for wording approval (literal markers read back as formatting, the `insertText()` ambiguity, the boundary rule, the list and quote limitation; the "inferred from screenshots" note is dropped by the user, 2026-12-11).
  - ADR 0026 also carries the refusal announcement rule decided in T23 (a refused Fields pick announces the limit, a repeated refusal is re-announced, the public `insertText` and `insertField` methods stay silent and return `false`) as an amendment of ADR 0022, written in the local file on 2026-12-10 (user decision: amend ADR 0026, not ADR 0022); ADR 0022 itself is not edited.
  - ADR 0023 (toolbar model): add-on tools, the per-format default toolbar and `toolbar=""`, only if not already amended.
  - A final drift check of each touched local ADR against its Confluence page.
- Every accepted trade-off and observation recorded during this plan (the T11, T13, T15, T16, T19, T25 and T26 Results, and the catalog additions below) gets a row with one of three outcomes: covered by a named spec, accepted with the reason, or uncovered with the follow-up task. T27 records and maps; it does not write new tests, so a gap with no spec becomes a task, not a silent row.
- Catalog and notes from T21 to T29, each as its own row with an outcome:
  - T24: `Esc` from the emoji popover returns focus to the editing area (pre-existing); the unavailable Emoji tool has a white background where the native-disabled one is transparent; five load-time `bds-button` "No accessible name found" warnings through the wrappers (raw not compared); `scripts-boreal` `publish.js` leaves modified package files, tarballs and a `pnpm dev` child after SIGINT; the popover writes `aria-describedby`, `aria-haspopup` and `aria-expanded` onto the host where they do nothing; other `bds-button` users (`bds-pagination`, the `bds-date-picker` header) could adopt `aria-disabled`; the `bds-button` SCSS mixin is included 12 times.
  - T21 and T28: the T21 harness used 6 of the 9 valid mark sets, and an equivalence argument over `settle` depends on mark lists being sorted subsets of the markers.
  - T29: 32 of 324 scanned selections do not round-trip (30 selected edge whitespace inside a range, 2 literal marker text); a mark inside a word or next to a chip pastes back as literal text; triple-click copy of an HTML paragraph carries different trailing newlines per browser.
  - The disabled `color="primary"` `bds-button` is white text on light blue (low contrast, library style).
- ADR 0026 follow-ups: the accessible-name sentence for the unavailable Emoji tool (approved by the user 2026-12-11) is added to the local ADR and to the Confluence page; the "inferred from screenshots" note is dropped (user, 2026-12-11); still to do: the Confluence ADR-0019 and ADR-0020 notes and the drift check. The T29 copy and cut sentence is already in the local ADR and on Confluence.
- Memory promotions through `knowledge-keeper` (the candidates listed in the T21 to T29 results), the final full test run (pre-push hook) and the `ai-work/plans/INDEX.md` update.
- Every task of this plan is `done` or explicitly re-scoped with the user; every follow-up found during execution is its own task here, not a note.
- The v3 ticket's phase 1 items are ticked; the design doc's phase 1 section points to this plan's results.
- Internal checks, not tasks, confirmed before this plan is marked done:
  - The local playground and the manual test plan (`ai-work/qa/test-plans/EOA-22368-bds-text-editor-v3-phase-1-test-plan.md`, with its `INDEX.md` row) were run step by step by QA and match the implementation (Chromium for every case, Firefox and WebKit for the P1 cases that depend on real keys, focus, the clipboard or rendering); every mismatch is fixed, and an implementation defect becomes its own task. The test plan header lists the final task range. Done 2026-12-11 for Chromium: QA ran all 36 cases (the user-only TC-32, TC-33, TC-36 and TC-08 step 6 skipped), 9 wording or script mismatches were fixed in the playground and the test plan, and the suspected TC-13, TC-21 and TC-31 defects were not reproduced (harness errors or the documented gap). Firefox and WebKit were not run (user decision, 2026-12-11) and are listed as not verified.
  - The PR description (`.claude/pr-description.md`, git-excluded) matches the commits on the branch, including T28 and T29, the current test and bundle numbers and the real state of the unchecked boxes; the target branch is `develop` (confirmed by the user, 2026-12-11).
  - Jira EOA-22529 ("08-Manual QA") has its final content: the user pasted the full test plan into the ticket (2026-12-11); QA results are still to be recorded there after the alignment run, and Jira status changes only after the user confirms.
- Before this plan is marked done, the _Starting the next phase_ checklist in `ai-work/tickets/TBD-bds-text-editor-v3-phases-2-3.md` is run for phase 2, with the user (Jira only after confirmation).

**Manual test:** N/A — documentation task.

**Commit:** `docs(ai): EOA-22368 record text editor v3 phase 1 results`

**Catalog additions from T19 (2026-12-10, logged by the user's decision):**

- `Esc` does not close a mark tooltip that was opened by hover (it closes one opened by keyboard focus), in Chromium, Firefox and WebKit; WCAG 1.4.13 dismissible-on-hover gap, medium, belongs to `bds-tooltip` behaviour.
- Fields menu `Esc` returns focus to the Fields trigger, not the editing area (accepted, the usual menu pattern).
- The first click after picking a field was swallowed once (t27-4, not isolated); the Fields menu was once hidden with size 0 after many editors had been used (not reproduced).
- `not a url` is inserted as plain text without `invalidUrl` because the link sanitiser only blocks unsafe schemes (accepted, v2 contract).
- Typing at the end of a bold run at the limit extends the bold (`*abcxxxxxxx*`).
- Browser-level stealing of Mod+E and Mod+Shift+X cannot be observed through Playwright and needs a real Mac; forced colours on real Windows High Contrast and real Safari untested; the pressed icon's computed colour in forced colours differs between Chromium (white) and Firefox and WebKit (navy) without a known reason.
- IME was verified only through CDP in Chromium and by synthetic composition events in Firefox and WebKit, not with a real OS IME.
- Firefox-only `glyf: Glyph bbox was incorrect` notices come from the icon font, not the editor.

**Confluence ADR sync, progress (2026-12-10):** the page "ADR-0021: Output Formats for the Text Editor and the WhatsApp Value" (id 2575728752, space SENG; Confluence numbers ADR-0018 value contract, ADR-0019 counting, ADR-0020 toolbar) was updated to version 3 with the user's approved text: edge whitespace of every written range including ranges split by a nested mark, the boundary rule, the chip limitation, the two-pass note, lists and quotes as plain text, the refusal announcements (amends ADR-0019), and the `insertText('*hi*')` reload note; the flattened bullet lists in items 3 and 5 were restored as nested lists. The local ADR 0026 has the same text. Done 2026-12-11: the toolbar bullet for `aria-disabled` (Confluence version 4 and the local ADR). Done 2026-12-11: the accessible-name sentence for the unavailable Emoji tool. Dropped by the user: the "inferred from screenshots" note. Remaining: the final drift check.

**T27 progress (2026-12-11):** catalog rows FM-TE-65 to FM-TE-86 written in `ai-work/testing/failure-modes/bds-text-editor.md`; Confluence ADR-0019 (page 2523594932) and ADR-0020 (page 2522317141) each got their "Amended by" paragraph from the local ADR 0022 and 0023 headers (version 4, diffs verified, nothing else changed); ADR-0021 stays at version 7; v3 ticket phase 1 items ticked except existing specs unchanged, wrappers and browsers, and the Storybook review; design doc points here; PR description refreshed; memory note `bds-button-aria-host-attributes-consumed.md` added and the dev-server note corrected; full spec run 440 suites, 9,098 tests pass. TC-26 recheck: the on-load readout is stale by design, wording fixed. Open: phase 2 checklist with the user, EOA-22529 QA results, status flips, INDEX move.

**Closing decision (user, 2026-12-11):** phase 1 is closed as done pending the pull request. Re-scoped with the user, not done here: (1) the _Starting the next phase_ checklist runs when phase 2 starts; (2) EOA-22529 gets the QA results and any Jira status change only after the user confirms; (3) follow-up candidates left as pending decisions in the catalog (FM-TE-74, 82, 84, 85: disable-inside-code polish, `Esc` on a hover tooltip in `bds-tooltip`, popover attributes on the `bds-button` host, wrapper warnings and pack-script leftovers); (4) not verified, listed for the user: Firefox and WebKit in the final QA pass and through the wrappers, VoiceOver and NVDA on the T23 and T24 names, Cmd+E and Cmd+Shift+X on a real Mac, real Safari forced colours, the browser floor and a real-OS IME; (5) ticket criteria left unticked: existing specs unchanged, the browsers and wrappers criterion, and the Storybook review.

**Phase 2 dependency rule (user decision, 2026-12-11):** the HTML format is built on the current ProseMirror implementation. First-party ProseMirror packages (same project and maintainers as the engine already shipped, lazy-loaded) are allowed; no other new dependency. `dompurify` is already a dependency and can be reused for sanitising. The phase 2 spike lists the HTML features the screens need and marks which ones need a package (lists, tables). Record this in the v3 ticket and design doc during the T27 phase-2 checklist. Recorded on 2026-12-11 in `ai-work/tickets/TBD-bds-text-editor-v3-phases-2-3.md` (Dependencies) when the v3 ticket was split into the phase 1 ticket and that draft; the design doc is not updated yet.

### Task 28: Review `trimRun` edge peeling in `whatsapp.ts` for dead code

**Status:** done (2026-12-11, commit `8b0858cb`)
**Executor:** @frontend-subagent
**Files:** `formats/whatsapp.ts`, `formats/__test__/whatsapp.spec.ts`

**Acceptance criteria:**

- Eight mutants in the inner edge peeling of `trimRun` (lines 88, 95 and 102 at the T21 run) survive, and a differential search found no input where `serialize` or `count` differs. Decide whether the peeling is dead code: prove it with an argument, or find an input that needs it and add that case to the spec.
- If dead, remove it and re-run the `whatsapp.ts` Stryker unit (about 30 minutes, see T21 Results); the score does not drop below 92.80%.

**Manual test:** N/A.

**Commit:** `refactor(web-components): EOA-22368 drop unreachable edge peeling in whatsapp serializer`, done as `8b0858cb`.

**Result:** Done, commit `8b0858cb`. The inner edge peeling of `trimRun` (tail blanks, leading and trailing whitespace of the first and last core segments) was dead code and is removed from `formats/whatsapp.ts` (+2/-23). The head-blank peel stays: without it 4,041 of 1,000,000 random documents differ.

- Evidence: old and new `serialize` and `count` compared over about 21 million documents (exhaustive to length 5, random to length 9, all nine valid mark sets, fields and chips), no differences. This is a written argument plus bounded testing, not a formal proof.
- Tests: 7 suites, 1,739 pass; ESLint and Prettier clean; no spec changed.
- Stryker: 92.80% to 93.38% (453 mutants, 373 killed, 50 timeout, 29 survived, 1 no coverage); no new survivors, the five on the removed lines are gone.
- Note for the catalog: the T21 harness used 6 of the 9 valid mark sets; an equivalence argument over `settle` depends on mark lists being sorted subsets of the markers.

### Task 29: Copy and cut write the WhatsApp text

**Status:** done (user decision D-1, option B, 2026-12-11; commit `171abc51`)
**Executor:** @frontend-subagent
**Files:** `helpers/plugins/plain-paste.ts` (the `clipboardTextSerializer`), `formats/index.ts` or `formats/whatsapp.ts` only if a serializer entry point for a slice is needed, `bds-text-editor.tsx` only to pass the format to the plugin, specs next to them (`bds-text-editor.paste-whatsapp.spec.ts`, `formats/__test__/whatsapp.spec.ts`, and the plain-paste spec); `apps/boreal-docs/src/stories/forms/bds-text-editor/bds-text-editor.mdx` (one sentence); `ai-docs/decisions/0026-text-editor-output-formats-and-whatsapp-value.md` and its Confluence page (one sentence, user approval first)

**Context:** in `format="whatsapp"` the copied and cut `text/plain` has no markers today (`clipboardTextSerializer` joins the text), so a copy inside the editor or into WhatsApp Web loses all formatting, while paste already parses markers from `text/plain`. ProseMirror's default `text/html` flavour stays as it is. Option C (reading `text/html` on paste) is phase 2 and out of scope.

**Acceptance criteria:**

- In `format="whatsapp"`, copy and cut put the selection on the clipboard as `text/plain` in the same string the format serializer would write for that content (markers, whitespace outside the markers, field chips as their tokens, line breaks as `\n`). In `format="text"` the output is unchanged.
- Copy then paste inside the editor reproduces the selected formatting: bold, italic, strikethrough, code, nested marks, a chip inside a mark, a selection that starts or ends inside a range (the markers close and open on the selection edges, never dangle), and a multi-paragraph selection.
- The paste path is unchanged. A copied selection that does not fit at the limit follows the existing paste cut rules (markers count one character each); no partial marker pair is left behind.
- Unit specs cover every case above plus empty and collapsed selections, and the existing specs pass without a weakened assertion.
- No new dependency; no inline comments; no `any`; JSDoc stays brief.
- MDX: one sentence in the Formats section that copy and cut write the WhatsApp text. ADR: one sentence under item 3 (Writing) once the user approves its wording.

**Manual test:** playground `tc-18` (copy and paste inside the editor, a selection edge inside a range, paste into a plain `<textarea>` shows the markers, paste into the `text` editor shows the markers as literal text); the test plan's TC-18 expected results change from "record" to the markers. Run in Chromium, then Firefox and WebKit.

**Commit:** `feat(web-components): EOA-22368 write the whatsapp text on copy and cut in bds-text-editor`

**Result (2026-12-11, commit `171abc51`):**

- Change: `clipboardTextSerializer` in `helpers/plugins/plain-paste.ts` wraps the copied slice in a doc and calls the active format's `serialize` (new optional `serialize` plugin option, passed from `bds-text-editor.tsx`, typed in `types/types.ts`). A slice without marks, or a plugin without `serialize`, keeps the old `textBetween`, so `format="text"` and the `text/html` flavour are unchanged. ProseMirror uses the same serializer for copy and cut. Paste is untouched. `whatsapp.ts` is unchanged. MDX: one bullet under "WhatsApp markers".
- Specs: new `bds-text-editor.copy-whatsapp.spec.ts` (46 tests; 36 fail with the serializer call disabled, the other 10 are fallback, empty and text-format cases). Editor suite 38 suites, 3,668 tests pass; copy, paste and plugins specs re-run by the lead: 400 pass. ESLint and Prettier clean on the four code files; `tsc --noEmit` has no `bds-text-editor` errors. Not run: Stryker.
- Manual test (`tc-18` plus extra scenarios, Chromium, Firefox and WebKit, QA subagent, real keyboard and clipboard): all pass. Select all copies `*Copy me*`; a selection edge inside bold copies `*Copy*` with no dangling marker; a selected leading space copies ` *me*`; nested marks, strikethrough, code and two paragraphs copy as `A *bold _nested_* tail ~gone~ \`code\`\nsecond` and paste back with identical marks; a chip inside bold copies as `*Hel*first_name*lo world*`; cut puts `*bold*` on the clipboard and one Cmd+Z restores it; a `text` editor receives the markers as literal text; a collapsed selection leaves the clipboard unchanged. Console: 0 errors (Firefox shows icon-font notices, not triaged).
- Accepted limits (for the T27 catalog): 32 of 324 scanned single-paragraph selections do not round-trip. 30 are a selected leading or trailing space inside a range, which loses its mark on paste because the serializer settles whitespace outside the markers (same as reloading `value`); 2 are literal marker text that pastes back as formatting. A mark inside a word and a mark next to a field chip copy correctly but paste back as literal text (the documented "Next to a field" limit). No case produced a dangling or mismatched marker.
- Observation, not T29: triple-click copy of an HTML paragraph carries different trailing newlines per browser (Chromium `\n\n`, WebKit `\n`, Firefox none); no baseline to compare.
- ADR 0026 item 3 (Writing): one sentence added locally (approved by the user); the Confluence page ADR-0021 sentence is a separate step.
