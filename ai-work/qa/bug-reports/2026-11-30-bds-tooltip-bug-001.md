# BUG: every `bds-tooltip` uses the same `id="tooltip-content"`, so multiple tooltips on a page produce duplicate ids

**Severity:** Low
**Priority:** P3
**Type:** Accessibility
**Status:** Fixed
**Fixed in:** commit "fix(web-components): EOA-22368 give each bds-tooltip a unique content id" (2026-12-09)
**Component(s):** `bds-tooltip` (consumed by `bds-typography` info tooltips and other components)
**Found during:** EOA-21149 manual QA of `bds-textarea` (TC-ACC-002)
**Introduced by:** Pre-existing in `bds-tooltip`; not introduced by the `bds-textarea` PR

---

## Environment

- **Framework:** Stencil Web Components (`@telesign/boreal-web-components`)
- **Browsers:** Chromium and Playwright WebKit (both reproduce)
- **OS:** macOS
- **URL:** `http://localhost:3333/` (`pnpm dev:components`)
- **Affected file:** `packages/boreal-web-components/src/components/overlays/bds-tooltip/bds-tooltip.tsx` (`subscribe()` sets `aria-describedby="tooltip-content"`; `render()` sets `id="tooltip-content"`)

---

## Description

`bds-tooltip` hardcodes the id of its popover content (`tooltip-content`) and points the trigger's `aria-describedby` at it. Any page with more than one tooltip therefore contains duplicate ids, and every trigger's `aria-describedby` resolves to the first matching element. IDs must be unique in a document, so a screen reader can announce the wrong tooltip text for a trigger.

---

## Steps to Reproduce

Preconditions: run `pnpm dev:components` and open `http://localhost:3333/`. The playground has only one textarea with an `info` prop, so add a second one.

1. In the console:
   ```js
   document.querySelector('bds-textarea[info]').insertAdjacentHTML('afterend',
     '<bds-textarea label="Second" info="Another tooltip"></bds-textarea>');
   ```
2. Hover each info icon so the tooltips render.
3. In the console:
   ```js
   document.querySelectorAll('#tooltip-content').length;
   [...document.querySelectorAll('bds-textarea[info] .bds-typography__info bds-tooltip')]
     .map(t => t.parentElement.getAttribute('aria-describedby'));
   ```

**Reproduction Rate:** Always (100%) when two or more tooltips are mounted.

---

## Expected Behavior

Each tooltip has a unique content id, and each trigger's `aria-describedby` references its own tooltip.

---

## Actual Behavior

All tooltip contents share `tooltip-content`, and all triggers reference that same id.

---

## Impact

- **User Impact:** Screen-reader users may hear the wrong tooltip for a trigger on pages with several tooltips.
- **Frequency:** Always, for pages with multiple tooltips.
- **Workaround:** None for consumers.

---

## Suggested Fix

Generate one id per instance with the existing `createId` util and use it for both the content and the trigger:

```tsx
private readonly _contentId = createId('bds-tooltip-content');
// subscribe(): trigger.setAttribute('aria-describedby', this._contentId);
// render():    <div id={this._contentId} part="tooltip-content" …>
```

Verified on a local, uncommitted change: ids are unique (for example `bds-tooltip-content-adtr6ddmi`), each trigger describes its own tooltip, tooltips still open on hover, in Chromium and WebKit. SCSS and the other specs select by class or `part`, not by id. One spec (`bds-tooltip-keyboard.spec.ts`, "should set aria-describedby on trigger…") asserted the literal `'tooltip-content'` and needs to compare to the rendered id.

Tests still needed: mount two tooltips and assert their ids differ and each trigger references its own.

---

## Additional Context

- Related: `2026-11-30-bds-typography-bug-001.md` also removes a bogus `aria-describedby` from the typography info span.
- Related older report: `EOA-10062-bds-tooltip-bug-001.md` (tooltip anchoring).
- Regression: No (pre-existing).
- Found again on 2026-12-09 during manual QA of the `bds-text-editor` mark tools: each editor adds four tooltip-bearing buttons, so every `aria-describedby` resolved to the first tooltip on the page.

---

## Resolution

Applied the suggested fix in `bds-tooltip.tsx`: a readonly per-instance `_contentId = createId('bds-tooltip-content')`, used as the content element `id` and in the trigger's `aria-describedby`. The id is created once per instance, so it is stable across re-renders. Nothing in the component or the anchored mixin removes `aria-describedby`, so no teardown change was needed.

Tests in `bds-tooltip-keyboard.spec.ts`: the existing assertion now compares the trigger reference with the rendered id; two new specs mount two tooltips (ids differ, each trigger references its own) and re-render one (id and reference unchanged). The uniqueness spec was confirmed to fail with the id hardcoded back.

Verification: `bds-tooltip` folder 5 suites / 59 tests; consumers (`bds-typography`, `bds-textarea`, `bds-text-editor` with emoji-picker, `bds-table`, `bds-button` and their sub-components) 70 suites / 2,332 tests, no assertion changes. No other reference to the literal id exists in `packages/` or `apps/` (the remaining `tooltip-content` hits are the `part` name and CSS classes). Not yet re-verified in a browser; check Chromium and WebKit with the reproduction steps above.
