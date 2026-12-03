# PR Title

feat(web-components): EOA-21589 add emoji picker, short URL and keyboard support to bds-text-editor

---

# PR Body

## Description

Completes `bds-text-editor` after its first release (EOA-18739):

- **`bds-emoji-picker`**: a new, reusable panel with category tabs, search (English and Spanish, with or without accents) and a keyboard-navigable grid. It loads its data on first use and hides emoji the device cannot draw.
- **Emoji tool** in the editor: opens the picker in a popover, inserts at the caret, respects the character limit.
- **Short URL**: an optional `linkTransform` function lets the consumer shorten a link before it is inserted, with a loading state and an "Insert as is" fallback.
- **Accessibility**: `Alt+F10` and `Esc` move focus between the text and the toolbar, a live region announces the remaining characters and the limit, and chips keep a visible border in forced-colours mode.
- Smaller additions: `emoji-locale`, the `--bds-text-editor-max-height` custom property, and the Fields button variants checked against the design.

The editor and the picker now live together under `forms/bds-text-editor/`, as `bds-date-picker` does with its calendar grid.

## Implementation Details

- **Picker:** `bds-search-bar`, `bds-tab-group` and a `role="grid"` table driven by `KeyboardController` (one tab stop). The emoji data is generated from `emojibase-data` by a script (`helpers/emojiManifest.ts`) and committed; the two locale files load through dynamic `import()`.
- **Device support:** per emoji version, a canvas check hides emoji the device cannot draw, and the Flags group is dropped when regional flags render as letters. No user-agent sniffing.
- **Editor:** the Emoji tool reuses the shared insert path. `linkTransform` runs after the URL is sanitised and the result is checked against the limit. `emojiLocale` and all new texts are `labels` keys (ADR 0014; ADR 0025 for strings with numbers).
- **Wrapper builds:** the picker's focus code no longer relies on `componentOnReady`, which does not exist in the custom-elements build the React and Vue wrappers use. A bounded `hydrated` wait replaces it.
- **Fixes in shared components found while building this** (each has specs):
  - `bds-toolbar`: the roving tabindex was never set inside Stencil hosts that had not hydrated yet (`bds-text-editor`, `bds-card-header`, `bds-collapse-header`, `bds-dialog`), so every tool was its own Tab stop. It now re-syncs when items change, skips disabled buttons, and only clicks its own items on `Enter` (a dropdown inside a toolbar inserted twice in Firefox).
  - `bds-search-bar`: `Esc` passes on when the bar has nothing to clear, so an enclosing popover closes.
  - `bds-tab-content`: the first panel shows when tabs are set by property.

## Impact Analysis

- **New API:** `bds-emoji-picker` (`locale`, `labels`, `bdsEmojiSelect`, `setFocus()`); `bds-text-editor` gains `emojiLocale`, `linkTransform` and the label keys `insertEmoji`, `insertLinkAsIs`, `linkTransformError`, `limitReached`, `remainingCharactersSingular` and `remainingCharactersPlural`. `toolbar` already listed `emoji`; its default (`emoji,link`) now renders it.
- **Behaviour changes in shared components:** the toolbar is one Tab stop (arrow keys move between tools) in every component that uses `bds-toolbar`; `bds-search-bar` no longer swallows `Esc` when idle.
- **Moved files:** the editor's sources moved into `forms/bds-text-editor/bds-text-editor/`, so its deep `dist/types` path changed. No tag name or public API changed.
- **Bundle size** (gzipped, compared with `release/current`): the editor chunk +2.5 kB; the picker 6.3 kB; the lazy emoji data 47.3 kB (English) and 40.3 kB (Spanish), loaded only when a picker mounts. ProseMirror appears only in the editor chunk, and all other chunks together changed by -0.2 kB.
- **Wrappers:** `boreal-react` and `boreal-vue` regenerate automatically.

## Testing Conducted

**Automated:**

- [x] Full unit suite passes (407 suites, 6,638 tests at the last full run). `bds-text-editor.tsx` is at 99.7% statements, `bds-toolbar.tsx` at 100%, and the picker files at 99% or more.
- [x] Failure-modes catalogs for the editor, the picker and `bds-toolbar` (`ai-work/testing/failure-modes/`, private scaffold remote only).
- [x] Accessibility cases in the specs: roles, labels, keyboard, live-region rules, focus return.
- [ ] Mutation testing: deferred (see Additional Remarks).

**Manual:**

- [x] Chromium, WebKit and Firefox with real key presses: the Emoji tool, the link flow, the Fields menu, chips, the picker grid, focus return, composition at the limit (Chromium).
- [x] React and Vue through the pack apps: `value` and `v-model`, form submit and reset, the Emoji tool, `linkTransform` as a property, events once per action.
- [x] VoiceOver for the limit announcements; the rest of the screen-reader, Safari and device checklist was run by the author.
- [x] All four brand themes by hand: text contrast 10.5 to 14.4:1, tokens only.
- [x] Firefox keyboard checks re-run after the last fixes (the Fields menu `Enter`, the picker grid): one chip per `Enter`, and the grid reachable from the keyboard.

## Related Changes

- **boreal-docs:** the editor page and stories were rewritten (usage guidance, Short URL, keyboard map, announcements, React and Vue snippets, an "Emoji picker" section, plus a "Call methods from a ref" note for Vue). The usage section follows the "When to use it" pattern.
- **No changes to** `boreal-style-guidelines`; tokens only.
- ADRs 0020 to 0023 and 0025 are still marked Proposed until reviewed.

## Additional Remarks

- **Not in this PR:** the Chromatic snapshots (they cannot run locally) and mutation testing (deferred; the unit coverage is high).
- **Known limits (documented):** no remaining-characters announcement when the editor loads at 20 or fewer left; no `limitReached` for a truncated paste or a rejected emoji; Asian input methods at the limit are not tested (accent dead keys and mobile keyboards were); `Esc` in the text arrives with `defaultPrevented` true (ProseMirror).
- **Known behaviour:** on the first mouse open the picker's search field takes focus once the lazy chunks and the data have loaded (about 50 to 300 ms locally); focus is never lost.
- **Retry:** after a failed emoji download, Retry does not recover within the same page in any browser (the browser keeps the failed request); a reload does, and the docs say so. A fetch-based loader would fix it (follow-up).
- **Follow-ups kept out of scope** (shared components, listed in `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md`): forced-colours focus ring library-wide, `bds-search-bar` `Esc` edge cases, `bds-button-group` disabled selector, `bds-text-field` input colour, the dropdown focus ring in Firefox, the border and focus-ring contrast in two themes (about 1.8:1 and 2.0:1 for the ring), and the Retry loader.
- **Review aid:** the plan is `ai-work/plans/EOA-21589-bds-text-editor-v2.md` and the manual test plan is `ai-work/qa/test-plans/EOA-21589-bds-text-editor-v2-test-plan.md` (30 cases for the web component, each linked to the playground page); the emoji data files are generated, so review the generator, not the JSON.
- **Target:** `develop`. The branch was cut from `release/current` (tip `2eeb04c7`); `develop` has three newer commits (EOA-18870 format baseline, `bds-voice-player`, textarea). A trial merge into `develop` has no conflicts and the diff is the same against both branches. The bundle sizes above were measured against `release/current`; the three extra commits do not touch the editor, the picker or `bds-toolbar`.
- **Merge message:** use "Squash and merge" and keep the title above. Nothing is breaking.

## References

Refs EOA-21589

## Checklist

### General

- [x] Follows conventional commit format: `feat(scope): TICKET-ID description`
- [x] Ticket reference included (`Refs` EOA-21589)
- [x] Code adheres to TypeScript strict mode — no `any` or implicit types
- [x] Self-reviewed code for quality, readability, and correctness
- [x] All tests pass locally (`.agents/scripts/with-node.sh pnpm test`)

### Boreal DS — Component Standards

- [x] Design tokens used exclusively — no hard-coded colors, spacing, or radii
- [x] Component tag uses `bds-` prefix
- [x] All props have explicit TypeScript types
- [x] Events use bare `@Event()` (no `bubbles`/`composed` unless required)
- [x] SCSS follows `@use` pattern (no `@import`)
- [x] Light DOM patterns documented if used

### Boreal DS — Form Components

- [x] Uses formAssociatedMixin for FACE boilerplate
- [x] Implements IFormControl<T> interface
- [x] Includes @Method() wrappers for checkValidity() and reportValidity()
- [x] Focus delegation configured correctly
- [x] Validation tested with built-in and custom validators

### Testing

- [x] Unit test coverage ≥ 80% statements
- [x] Tests cover happy path, error cases, and edge cases
- [x] Accessibility verified (keyboard navigation, screen readers)
- [ ] Manual testing completed in all supported browsers (Safari.app run by the author; Firefox re-check pending)

### Documentation

- [x] JSDoc added to all public APIs (props, events, methods)
- [x] Storybook story created with usage examples
- [x] Storybook MDX documentation added (usage, API, examples)
- [ ] README updated if component API changed (not needed; no README covers the editor)

### Performance & Compatibility

- [x] No new console warnings or errors (the 19 "No accessible name" toolbar warnings already existed)
- [x] Bundle size impact assessed (acceptable increase)
- [ ] Compatible across supported browsers (Chrome, Firefox, Safari, Edge) — Edge not tested
- [x] No regression in existing functionality
