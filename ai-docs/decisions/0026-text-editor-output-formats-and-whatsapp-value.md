# ADR 0026 — Output formats for bds-text-editor and the WhatsApp value

**Date:** 2026-12-04
**Status:** Accepted (bds-text-editor v3, 2026-12-04, before phase 1). Amends ADR 0021 (value contract), ADR 0022 (counting) and ADR 0023 (toolbar model).

---

## Context

`bds-text-editor` writes plain text with field tokens (ADR 0021), and its built-in tools only insert content (ADR 0023). The CKEditor 4 screens it is meant to replace need two more outputs (research `ai-work/research/2026-12-04-bds-text-editor-v3-spike.md`, F1):

- **WhatsApp composers** (Figma use cases `4837:2533`, `4838:2545`): plain text with WhatsApp formatting markers, edited with Bold, Italic, Strikethrough and Code buttons.
- **HTML editors** (`4838:2542`, `4838:2557`, `4838:2560`): an HTML string.

The v3 design (`ai-work/sessions/2026-12-04-bds-text-editor-v3-design.md`) keeps one component and adds tools with an on/off state. Phase 1 ships the output-format mechanism and the WhatsApp output, so the contract has to be fixed before phase 1 starts. The HTML contract is decided in an amendment to this ADR before phase 2.

WhatsApp renders formatting only when a marker touches the text it wraps (`*bold*`, not `* bold *`) and does not carry formatting across a line break ([WhatsApp help: how to format your messages](https://whatsapp.com/faq/en/general/26000002)). The template body limit is 1024 characters, variables included; no source says whether markers are excluded.

---

## Non-Goals

- Does not define the HTML value contract (allowed markup, cleaning, styling output). That is an amendment before phase 2; the design already decides "read inline styles and classes, write inline styles" and three cleaning layers.
- Does not change the `text` format: v1 and v2 consumers see no change.
- Does not add WhatsApp lists, quotes or monospace blocks.
- Does not open a public plugin API: tools stay internal (ADR 0023).

---

## Options Considered

### Option A — One `format` prop on the same component (accepted)

**Pros:** one public component and one form, label, counter and toolbar implementation; one enum covers all three outputs; plain text stays the default.

**Cons:** the component carries per-format branches (contained in per-format modules); changing the format at runtime has to rebuild the editor.

### Option B — Separate components (`bds-whatsapp-editor`, `bds-rich-text-editor`) (rejected)

**Pros:** each bundle carries only its own code.

**Cons:** three public APIs, duplicated form and toolbar wiring, and a migration choice for consumers. Lazy loading per format gives the bundle benefit inside one component.

### Option C — Boolean flags (`markers`, `html`) (rejected)

**Pros:** additive to the current API.

**Cons:** invalid combinations (`markers` and `html` together) and one more flag per future output.

### Option D — A structured value (JSON document) for rich formats (rejected)

**Pros:** lossless, no parsing.

**Cons:** form submission needs a string, every consumer stores and sends text or HTML, and it would expose the engine's document model (against ADR 0020 and 0023).

---

## Decision

Adopt **Option A**.

1. **`format: 'text' | 'whatsapp' | 'html'`**, default `'text'`, not reflected. It is meant to be set once. Changing it at runtime rebuilds the schema and tools and re-parses the current `value`; documented, not optimised.
2. **`value` is always a string.** Each format is an internal module with `parse(value, fields)` and `serialize(doc)`. `text` keeps ADR 0021 unchanged.
3. **WhatsApp value.**
   - Plain text, paragraphs joined with `\n` (ADR 0021), with markers: `*bold*`, `_italic_`, `~strikethrough~`, and inline code. The exact inline-code marker is checked against WhatsApp's help page when the phase 1 plan is written; nothing else in this ADR depends on it.
   - **Writing:** markers sit directly against the text. Whitespace at the edge of every written range moves outside its markers, including a range that a nested mark splits into two. Formatting is closed before each line break and reopened after it. Nested marks are written in a fixed order, outermost first: bold, italic, strikethrough; code excludes the other marks. Field tokens can sit inside formatting (`*{{1}}*`). Copy and cut write the same text for the selection, so a copy pasted back keeps its formatting.
   - **Reading** (`value` and paste): a pair of the same marker that touches text at both ends becomes formatting; an unpaired or detached marker stays literal text. A literal `*a*` typed as text therefore reads back as bold on the next load; this matches what WhatsApp itself renders and is documented. A marker opens a range only at the start of a line or after whitespace or punctuation, and closes it only before whitespace, punctuation or the end of the line; the character after an opener and the one before a closer must not be whitespace. A field chip counts as a word character at a boundary. Marker characters inside inline code stay literal.
   - **Typing:** markers typed by hand stay literal in phase 1 (no input rules). Formatting comes from the toolbar, the shortcuts, `value` and paste.

   **What the value cannot express.** A field chip counts as a word character at a boundary, as `Bob` does in WhatsApp, where `*a*Bob` is not formatted either. A mark directly against a chip therefore cannot be represented: a bold `a` followed by a chip is written `*a*{{1}}` and reads back as literal text, and `*a*{{1}}*b*` reads back as one bold span. Consumers need a space or punctuation between a mark and a chip.

   For a small share of marker-dense values (about 0.01% of the strings up to seven characters over `*`, `_`, `~`, `` ` ``, letters and space), `serialize(parse(x))` needs a second pass to settle, because adjacent pairs of the same marker merge into one range that holds literal marker characters. The result never exceeds the limit, and the behaviour is accepted.

   **Lists and quotes.** Lines that WhatsApp renders as lists or quotes (`- item`, `1. item`, `> quote`) are plain text here: they are neither written nor read as formatting, and every character counts.
4. **Counting (amends ADR 0022 for this format):** the count is the serialised value, so every marker counts as one character, plus field weights as today. The limit filter applies to the serialised length, so applying Bold to a range can be refused when its markers do not fit.
   - **Refusal announcements (amends ADR 0022, 2026-12-10):** every refusal at the limit that the user caused is announced through the polite live region, including a pick from the Fields menu, and a repeated refusal is announced again. The public `insertText` and `insertField` methods stay silent and return `false`, because application code can call them without user action.
5. **Toolbar (amends ADR 0023).**
   - Each built-in tool declares the formats it is allowed in. A `toolbar` id not allowed in the current format is ignored with a development warning, like an unknown id.
   - New ids, allowed in `whatsapp` and later `html`: `bold`, `italic`, `strikethrough`, `code`.
   - Tools can have an on/off state. The editor sets `aria-pressed` on the tool's `bds-button`, which forwards it to its inner `<button>`; the pressed look is styled inside the editor. `bds-button` gets no `pressed` prop.
   - Default `toolbar` when the attribute is not set: `'emoji,link'` for `text` (unchanged), `'emoji,link,|,bold,italic,strikethrough,code'` for `whatsapp`. The `html` default is set in the phase 2 amendment. Amended 2026-12-09: a divider is its own comma-separated entry, so the `whatsapp` default is written with `,|,`; `toolbar` has no built-in default and each format supplies one (`text` keeps `'emoji,link'`), so an explicit `toolbar="emoji,link"` is honoured in every format.
   - Shortcuts: `Mod+B`, `Mod+I`, `Mod+Shift+X` (strikethrough) and `Mod+E` (code), shown in each tool's tooltip.
   * A tool that is only temporarily unavailable, for example emoji with no space left, stays focusable and reachable with the arrow keys: `bds-button` forwards a host `aria-disabled` to its inner button, ignores activation while it is `true`, and shows the disabled look. A disabled or read-only editor keeps the native `disabled`. While emoji is unavailable, the tool's accessible name adds the `limitReached` label, so assistive technology says why it does nothing.
6. **Loading:** `text` and `whatsapp` tools are in the main chunk. `html` and its tools load with `import()` on first use (lazy JSX modules verified in research F10).
7. **Slot methods:** `insertText` and `insertField` are unchanged and insert without formatting. `insertText('*hi*')` stays literal while editing, and reads back as bold once the value is loaded again.

---

## Consequences

**Positive:**

- v1 and v2 consumers see no change; `format` and the new tool ids are additive.
- The two WhatsApp screens can move off CKEditor 4 in phase 1, before any HTML work.
- The WhatsApp value is exactly what WhatsApp receives and renders, so the counter matches what the product sends.

**Trade-offs / obligations:**

- Formatting inside a word (`wo*rd*`) is written but may not render in WhatsApp; accepted as rare.
- Applying formatting near the limit can be refused because markers count; the limit announcement covers it.
- The serialiser and parser need round-trip specs for every rule above (boundary whitespace, line breaks, nesting order, unpaired markers, fields inside formatting).
- The HTML contract must be added as an amendment before phase 2 starts (done 2026-12-11, see the amendment below).
- ADR 0021, 0022 and 0023 point to this ADR (added 2026-12-04).

---

## Amendment — HTML format (phase 2)

**Date:** 2026-12-11
**Status:** Accepted (2026-12-11, before phase 2). Design: `ai-work/sessions/2026-12-11-bds-text-editor-v3-phase-2-design.md`.

1. **Allowed markup.** Each enabled tool declares what it writes; nothing else is kept.
   - Blocks: `p`, `h1`, `h2`, `h3`, `hr`; `br` inside a block. Alignment writes `text-align` on the block.
   - Marks: `strong`, `em`, `u`, `s`, `code`; `span` with `font-family`, `font-size`, `color`, `background-color`. Colours are opaque hex.
   - Fields are written as their token text and read back with ADR 0021 matching. A token inside an attribute or style never becomes a chip.
   - Reading accepts legacy shapes and writes canonical ones: `b`, `i`, `strike`, `del`, CKEditor 4 `font` tags and `align` attributes; `h4` to `h6` become `h3`. Classes are read for styling and never written.
2. **Cleaning.** Every path in (loading `value`, paste, leaving Source view) passes three layers: `dompurify` with an allow-list from the enabled tools; the schema, which keeps only what enabled tools declare; value checks in each styling tool, because `dompurify` does not inspect CSS. The editor is not a security boundary.
3. **Value.** The cleaned HTML fragment, without `html` or `body`; an empty editor gives `''`.
4. **Counting (amends ADR 0022 for this format).** The count is the visible text plus field weights; markup does not count. Limit filtering and refusal announcements work as in decision 4. Content over the limit cannot leave Source view.
5. **Toolbar (amends ADR 0023).** New ids allowed only in `html`: `format`, `font`, `size`, `textcolor`, `backgroundcolor`, `underline`, `alignleft`, `aligncenter`, `alignright`, `alignjustify`, `hr`, `source`. Default: `'format,font,size,|,textcolor,backgroundcolor,|,bold,italic,underline,strikethrough,|,alignleft,aligncenter,alignright,alignjustify,|,hr,|,fields,source'`. Clear formatting is the last item of the Format menu. The colour tools hide alpha. `bold`, `italic`, `strikethrough` and `code` are allowed in `html` too; `code` is not in the default, because none of the HTML screens has it, so a consumer adds it to `toolbar` to keep inline code.
6. **Source view.** A `bds-textarea` replaces the editing area; returning re-parses through the cleaning layers. Other tools are disabled while it is open.
7. **Legacy values and written shapes (2026-12-11, from a CKEditor 4.22.1 corpus).**
   - `div`, `pre`, `address`, `blockquote` and list items are read as paragraphs, keeping their text and inline formatting.
   - Keyword font sizes from `font` tags (`x-small` to `xxx-large`) map to the nearest size in the list; for example `large` becomes 18 px.
   - Left alignment writes no style.
   - Each style is its own nested `span`, as CKEditor 4 writes it.
   - Colours are read as 3- or 6-digit hex and written as lowercase 6-digit hex.
   - Characters are written as characters, not named entities; old values change once, on their first save, and then stay stable.
