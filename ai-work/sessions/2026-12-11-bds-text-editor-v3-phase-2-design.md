# bds-text-editor v3 phase 2 — HTML format design

**Date:** 2026-12-11
**Status:** Validated in brainstorming (2026-12-11). Feeds the HTML amendment to ADR 0026 and the phase 2 plan.
**Builds on:** `2026-12-04-bds-text-editor-v3-design.md` (Part 8 of the design artifact) and `ai-work/tickets/TBD-bds-text-editor-v3-phases-2-3.md`. Phase 3 is optional and is reviewed after phase 2, based on its progress and scope.

## Decisions taken in this session

| Topic | Decision |
|---|---|
| Colour alpha | The colour tools hide alpha and write opaque hex. Needs an optional prop on `bds-color-controls` (alpha slider) and `bds-color-format` (alpha input); the default keeps today's behaviour. |
| "Suggested colors" | Localised through a new key in the editor's `labels` object (ADR 0014), passed to a new label prop on `bds-color-controls` (hard-coded today). |
| Source view | A `bds-textarea` toggle. No code editor, no new dependency. |
| Inline code | The phase 1 `code` mark is allowed in `html` (the registry's mark-tool formats gain `html`), but left out of the default toolbar because none of the HTML screens has it. |
| HTML evidence | Only screenshots exist (Figma `4837:2528`), so the evidence is a corpus generated with CKEditor 4 (see Testing). A live `getData()` value joins it if one appears. |
| Legacy shapes (after the corpus, 2026-12-11) | `div`, `pre`, `address`, `blockquote` and list items read as paragraphs; keyword font sizes map to the nearest list size; left alignment writes no style; one nested `span` per style; colours read as 3- or 6-digit hex, written lowercase 6-digit; characters written as characters. ADR 0026 amendment §7. |

## 1. Allowed markup and cleaning

Each enabled tool declares what it can produce; nothing else survives.

| Tool | Elements | Inline styles |
|---|---|---|
| Paragraph, Format | `p`, `h1`, `h2`, `h3` | none |
| Bold, Italic, Underline, Strikethrough | `strong`, `em`, `u`, `s` | none |
| Code (allowed, not in the default toolbar) | `code` | none |
| Font, Size | `span` | `font-family`, `font-size` |
| Text colour, Background colour | `span` | `color`, `background-color` (opaque hex) |
| Alignment | the block (`p`, `h1` to `h3`) | `text-align` |
| Horizontal line | `hr` | none |
| Fields | chip, written as its token | none |

Line breaks inside a block are `br`.

**Reading is more tolerant than writing.** `b`, `i`, `strike`, `del` are read as their canonical marks; `h4` to `h6` read as Heading 3; CKEditor 4 `font` tags and `align` attributes are read and written back as inline styles; classes are read for styling and never written.

**Three cleaning layers on every path in** (loading `value`, paste, leaving Source view):

1. `dompurify` with an allow-list built from the enabled tools: removes scripts, event attributes, unsafe URLs and unknown elements. It does not inspect CSS inside `style`.
2. The ProseMirror schema: only nodes and marks of enabled tools exist; anything else is dropped or becomes its text.
3. Value checks in each styling tool: font family from the list, size from the list, colours as hex; anything else is dropped.

A tool missing from `toolbar` means its markup is stripped. The editor is not a security boundary: servers clean values again.

## 2. Value, counting, toolbar, Source view

- **Value:** the cleaned HTML fragment, no `html` or `body`. An empty editor gives `''`. A field is written as its token text (`{{1}}`) and read back with the v1 longest-token-first matching; tokens inside attributes or styles never become chips.
- **Counting (new decision):** `charCount` counts visible text plus field weights, not markup. The limit filter and the refusal announcements work as in phase 1. Leaving Source view with content over the limit is refused with the same announcement.
- **Default `toolbar` for `html`:** `format,font,size,|,textcolor,backgroundcolor,|,bold,italic,underline,strikethrough,|,alignleft,aligncenter,alignright,alignjustify,|,hr,|,fields,source`. Clear formatting is the last item of the Format menu. Undo and Redo buttons are phase 3.
- **Menus and lists:** Format menu is Paragraph, Heading 1 to 3, then Clear formatting. Font and Size lists copy CKEditor 4's defaults, confirmed from the corpus; no prop to change them in phase 2.
- **Colour popover:** `bds-color-controls` and `bds-color-format` without alpha, CKEditor 4's 24 default swatches, and a "Remove colour" button.
- **Source view:** the Source button swaps the editing area for a `bds-textarea` holding the cleaned HTML. Returning re-parses through all three layers, so unsupported markup is gone. While Source view is open the other tools are disabled and `value` keeps the editor's last state.

## 3. Testing

- **Corpus:** a throwaway page in the scratchpad (never committed) loads CKEditor 4 from its CDN with each HTML screen's toolbar (`4838:2542`, `4838:2557`, `4838:2560`); every phase 2 tool is applied and `getData()` is saved as test fixtures. Exact legacy shapes come from that output, not from memory.
- **Cleaning:** attack payloads (scripts, event attributes, `javascript:` and `data:` URLs, CSS `url()` and `expression()`, broken nesting) against each layer, then end to end; each comes out stripped or normalised.
- **Round trip:** load then save is stable for every fixture; Source view out and back keeps the content.
- **Gates:** coverage of at least 80%, then mutation score of at least 90% for the new pure modules (component files excluded, as in phase 1); `text` and `whatsapp` suites unchanged; `html` code only in lazy chunks.
- **Browser QA:** Chromium, Firefox, WebKit, React and Vue wrappers, four brand themes, using FM-TE-65 to FM-TE-86 as the edge-case checklist. Rich-content styles reviewed in Storybook before the pull request.

## Not decided here

- Phase 3 (Image, Table, Lists, Link as anchor, Undo and Redo buttons) stays optional, reviewed after phase 2.
- The unidentified block tool in Figma `4838:2557`.
