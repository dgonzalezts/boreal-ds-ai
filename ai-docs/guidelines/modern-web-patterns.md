# Modern Web Patterns Digest

Curated, project-approved results from the `modern-web-guidance` skill. Every entry is already filtered against the documented Browser Support floor in `apps/boreal-docs/src/stories/welcome.mdx` (Chrome/Edge ≥ 79, Firefox ≥ 67, Safari ≥ 14), so an entry can be applied without re-running the CLI.

## How this file is used

- **`writing-plans`** runs the Modern Web Guidance Gate, then appends or refreshes an entry here for every guide it retrieves.
- **`@frontend-subagent`** reads this file first on ad-hoc work outside a plan, and runs the CLI only when the topic is missing (see its "Modern Web Guidance" section).

## Entry format

```markdown
### <topic, 2–5 words — the search query used>

- **Guide ID(s):** `<id>[, <id>]`
- **Retrieved:** YYYY-MM-DD (skill version `<--skill-version value>`)
- **Pattern:** one or two sentences — what to use.
- **Floor status:** Baseline widely available | needs fallback | exceeds floor
- **Fallback / decision:** the fallback to ship, or "surface to human — exceeds Browser Support floor".
- **Boreal notes:** token, mixin, `bds-*` or no-`any` adaptations; omit when none.
```

## Rules for entries

- Never store a pattern whose floor status is "exceeds floor" without a recorded human decision.
- Re-retrieve an entry older than 6 months, or whenever the skill is reinstalled with a newer version, before reusing it.
- Entries describe the platform pattern only. Component-specific wiring belongs in the plan.

## Entries

### forced colors mode styles

- **Guide ID(s):** `color`
- **Retrieved:** 2026-12-10 (skill version `2026_12_03-43a3eefc`)
- **Pattern:** Define system-colour fallbacks under `@media (forced-colors: active)` using keywords (`ButtonText`, `Highlight`, `CanvasText`). Never convey a border, separator or state through `background`, `box-shadow` or `border-image` alone, because forced colours removes or overrides them; use `outline` or `border`. Use `forced-color-adjust: none` only where colour is essential information, never for aesthetics. Non-text UI states need 3:1 contrast (WCAG 1.4.11).
- **Floor status:** unconfirmed — the guide gives no support data for `forced-colors`. Record the verified support here once the first task that uses it confirms it.
- **Fallback / decision:** accepted as progressive enhancement (decided 2026-12-10): a browser that does not match the query ignores the block, so no fallback is needed. The state must still be distinguishable without the `forced-colors` rules (border or outline cue). Verify with Windows high-contrast emulation.
- **Boreal notes:** colours come from `$boreal-*` tokens; system keywords are the only literal colour values allowed, and only inside the `forced-colors: active` block.

### toggle button pressed state

- **Guide ID(s):** `toolbar`
- **Retrieved:** 2026-12-10 (skill version `2026_12_03-43a3eefc`)
- **Pattern:** Toggle buttons use `aria-pressed="true|false"`, and the label does not change when toggled. Style the toggled state from the ARIA attribute (`[aria-pressed="true"]`), never a separate class. Show it by changing the background; if background contrast with the adjacent colour is below 3:1 in every supported scheme, add an outline or inset cue that meets 3:1. Keep a clear `:focus-visible` outline with an offset. Buttons are at least 24×24 CSS px. Draw separators with a border, not `background` alone.
- **Floor status:** Baseline widely available for the above. Not adopted (exceeds floor): `focusgroup` (Chrome/Edge 150 only), `interestfor` and `popover="hint"` (no Safari), and anchor-positioned tooltips.
- **Fallback / decision:** native roving tabindex stays as built; existing `bds-tooltip` stays. The guide's `aria-disabled` instead of `disabled` is not adopted, because it conflicts with `bds-button`'s established disabled behaviour; tracked as a deferred follow-up (EOA-22368 plan, T25) to be moved to its own ticket.
- **Boreal notes:** hover styling inside `@media (hover: hover)` and transitions inside `@media (prefers-reduced-motion: no-preference)` are optional here, because `bds-button` already owns those rules.

### focus visible ring

- **Guide ID(s):** `natural-interactions`
- **Retrieved:** 2026-12-10 (skill version `2026_12_03-43a3eefc`)
- **Pattern:** Use `:focus-visible`; never remove an outline without an equally visible replacement of at least 3:1 contrast. `CanvasText` is a safe ring colour in forced colours. Make every interaction state and combination look different (hover, press, press while hovering, keyboard focus).
- **Floor status:** Baseline widely available for `:focus-visible`; the guide's popover, anchor-positioning and `linear()` sections are outside this entry and not adopted.
- **Fallback / decision:** none needed.
- **Boreal notes:** pair `outline: none` with `:focus-visible { @include bds-focus-ring; }` on the same rule (see `frontend-subagent` Cross-Browser Safety), not the guide's raw outline.

### paste plain text clipboard

- **Guide ID(s):** none
- **Retrieved:** 2026-12-10 (skill version `2026_12_03-43a3eefc`)
- **Pattern:** No guide covers reading a paste event's plain-text flavour. Searches `paste plain text clipboard` and `paste event clipboard data` returned only `copy-button` (writing to the clipboard), `toolbar`, form and autofill guides.
- **Floor status:** not applicable.
- **Fallback / decision:** no platform guidance applies; the paste work is ProseMirror transactions plus the format parser. Do not search again for this topic.
- **Boreal notes:** none.

### sanitize untrusted html

- **Guide ID(s):** `sanitize-untrusted-html`
- **Retrieved:** 2026-12-11 (skill version `2026_12_03-43a3eefc`)
- **Pattern:** Clean untrusted HTML with an allow-list (elements and attributes) before it reaches the DOM, and clean it again on the server when the content is rendered elsewhere. Move parsed nodes into place instead of serialising and re-parsing with `innerHTML` (mutation XSS). With DOMPurify, set `ALLOW_ARIA_ATTR: false` and `ALLOW_DATA_ATTR: false`, which it otherwise keeps even with `ALLOWED_ATTR`.
- **Floor status:** exceeds floor for the native Sanitizer API (`setHTML`, `Document.parseHTML`): Chrome and Edge 146, Firefox 148, no Safari.
- **Fallback / decision:** DOMPurify only, already a dependency and loaded with `import()` (decided 2026-12-11, `bds-text-editor` HTML format). No native-first path: two sanitisers would clean differently (the native default also strips `style`), and the floor needs DOMPurify everywhere anyway.
- **Boreal notes:** reuse `src/utils/dom/sanitizer/html/` (`getHtmlSanitizer`); its shared `SANITIZER_CONFIG` is for `bds-toast` and must not be widened for other callers.
