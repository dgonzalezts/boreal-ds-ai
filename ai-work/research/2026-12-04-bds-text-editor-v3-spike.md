---
ticket: —
component: bds-text-editor
status: concluded
---

# bds-text-editor v3 — rich HTML editor spike

## Goal

Decide how `bds-text-editor` grows from a plain-text composer into a rich HTML editor that can replace the CKEditor 4 "HTML Editor" screens, without making the component unmanageable. Ticket drafts: `ai-work/tickets/EOA-22368-bds-text-editor-v3-phase-1.md` and `ai-work/tickets/TBD-bds-text-editor-v3-phases-2-3.md`.

The spike answers four questions:

1. Which tools the real applications use, grouped into tiers for product to confirm.
2. How the component is structured so that the toolbar can grow from 3 tools to about 30 without one oversized file, and so that plain-text consumers do not pay for rich-text code.
3. Which ProseMirror packages each tier needs, and what they cost in bundle size.
4. What the HTML value contract is (opt-in mode, allowed markup, paste cleaning, Source view).

## Inputs

- Figma use-case board, page "↳ Use cases" (`4837:2528`) in file `rtiE5zGA4aoOuxIQMgfD6h`. Fifteen screenshots of the real applications, pulled on 2026-12-04:

| Node | Screen | Product | Tools seen (left to right) |
|---|---|---|---|
| `4837:2529` | "Message content", `{{0}}`, 5/160 | Composer | Add (⊕) |
| `4837:2530` | "Content", 0/600 | Composer | Emoji, Add |
| `4837:2531` | "Message content", `[URL_Identify_Senders]`, "24/1000 equals 1 Msg." | Composer | Fields, Links, Sender, divider, Templates |
| `4837:2532` | "Message content", 0/160 | Composer | Add, Emoji |
| `4837:2533` | DOM inspector over a message field: `cke_editor4`, role "application", 0/1024 | Composer on CKEditor 4 | Emoji, Add, divider, **B, I, S, `</>`** |
| `4837:2534` | "Title" 5/40 and "Message content" 5/300 with `{{1}}`, `{{2}}` | Composer | Emoji, Add |
| `4838:2536` | "Subject", 0/140 | Composer | Emoji, Fields |
| `4838:2539` | "Subject" with the Fields list open (DF-Name, DF-Cellphone, DF-Address, DF-Email, DF-OTP), required error | Composer | Emoji, Fields |
| `4838:2542` | "Text block" (form builder) | **HTML editor** | Maximize, Undo, Redo, Find, Replace, Format, Font, Size, Text colour, Background colour, B, I, U, Align left/centre/right/justify, Link, Unlink, Emoji, Numbered list, Bulleted list, Outdent, Indent, Table, Horizontal line, Fields, Image, Source |
| `4838:2545` | "Message bubble", 0/1024 | Composer (WhatsApp) | Emoji, Add, divider, **B, I, S, `</>`** |
| `4838:2548` | "Value", 0/1000, required error | Composer | Fields |
| `4838:2551` | "Message composition", 0/1000 | Composer | Fields, divider, Audios |
| `4838:2554` | "Message content", 4/4096, "Now you can make the line break with the Enter key." | Composer | Link, Emoji |
| `4838:2557` | Full editor, two toolbar rows, horizontal scroll | **HTML editor** | Maximize, Undo, Redo, Format, Font, Size, Text colour, Background colour, B, I, U, S, Blockquote, Link, Unlink, Emoji, Numbered list, Bulleted list, Outdent, Indent, Align ×4, Image, Table, Horizontal line, an unidentified block tool (icon ▸ with lines; possibly "Create Div" or a page break), Clear formatting, Source, Fields |
| `4838:2560` | "Edit header and footer" dialog | **HTML editor** | Format, Font, Size, Text colour, Background colour, B, I, U, S, Align ×4, Image, Table, Horizontal line, Clear formatting, Source, Fields |

- Earlier spike: `ai-work/research/2026-11-13-bds-text-editor-engine-spike.md`; ADRs 0020 to 0023.
- Current code on `feat/EOA-21589-bds-text-editor-v2` (measured 2026-12-04).

## Findings so far

### F1. Three products, not two

| Product | Screens | Output | Status in Boreal |
|---|---|---|---|
| Plain-text composer | 10 of 15 | Plain text with field tokens | Shipped (v1, v2) |
| WhatsApp composer | `4837:2533`, `4838:2545` | Plain text with WhatsApp markers (`*bold*`, `_italic_`, `~strike~`, ```` ``` ````) | Not built; the ticket lists it as "possibly" |
| HTML editor | `4838:2542`, `4838:2557`, `4838:2560` | HTML | v3 |

The WhatsApp composer also runs on CKEditor 4 today (`4837:2533` shows `cke_editor4`), so it is part of the same migration even though its output is not HTML.

### F2. The HTML toolbars differ per screen

The three HTML screens share a core and differ at the edges:

- **In all three:** Format, Font, Size, Text colour, Background colour, Bold, Italic, Underline, Image, Table, Horizontal line, Source, Fields.
- **In two of three:** Strikethrough, alignment (×4), Undo/Redo, Maximize, Link/Unlink, Emoji, lists, indent/outdent, Clear formatting.
- **In one:** Find, Replace, Blockquote, the unidentified block tool.

So the tool list must stay configurable per screen, as `toolbar` already is (ADR 0023).

### F3. The component file is already at the size limit of its pattern

| File | Lines |
|---|---|
| `bds-table.tsx` (largest in the library) | 2,120 |
| **`bds-text-editor.tsx`** | **1,369** |
| `bds-date-picker.tsx` | 1,244 |
| `bds-calendar-grid.tsx` | 1,178 |
| All editor helpers, plugins and types together | 791 |

The editor's three tools (Emoji, Link, Fields) live inside the component class: their handlers, popovers, state and render methods. About 300 of the 1,369 lines mention one of them, and the class has 14 `@State()` fields, 13 watchers and about 70 private members. Adding about 25 HTML tools in the same way would roughly triple the file. The helpers are already small and separate (the largest is 114 lines), so the problem is the tools, not the engine code.

### F4. Bundle cost is shared today

Every tool and the whole schema load in the single `bds-text-editor.entry.js` chunk (about 147 kB gzipped, EOA-21589 T17). If the rich tools join the same chunk, every plain-text composer pays for tables, lists and Source view. The emoji data already shows the alternative: it is a separate chunk loaded with `import()` on first use.

### F5. Tool count and effort (estimate, 2026-12-04)

The union of the three HTML screens, the WhatsApp screens and the shipped tools gives about **32 toolbar ids** (alignment counted as 4):

| Group | Tools | Count | Weight |
|---|---|---|---|
| Shipped (refactor only) | Emoji, Link (insert URL), Fields | 3 | refactor |
| WhatsApp marks | Bold, Italic, Strikethrough, Code | 4 | small (Bold, Italic, Strikethrough are reused in `html`) |
| Simple HTML | Underline, Clear formatting, Undo, Redo, Horizontal line, Blockquote, Unlink | 7 | small |
| Block structure | Format (paragraph, headings), Numbered list, Bulleted list, Indent, Outdent, Align ×4 | 9 | medium (`prosemirror-schema-list`) |
| Styling | Font, Size, Text colour, Background colour | 4 | medium; depends on the HTML contract (inline styles or classes) and on design; `bds-color-picker` exists |
| Heavy | Table, Image, Source view | 3 | large each: `prosemirror-tables` editing and keyboard access; image source or upload hook (`bds-file-uploader` and `bds-file-picker` exist and could back an upload hook); Source round trip and sanitising |
| Seen in one screen only | Find, Replace, Maximize | 3 | medium; candidates to drop |

Infrastructure that is not a tool: the tool-module refactor, the mode mechanism, the `whatsapp` and `html` serialisers and parsers, paste cleaning with `dompurify`, fields inside rich content, `aria-pressed` forwarding in `bds-button`, toolbar overflow in `bds-toolbar` (the HTML toolbars wrap to two rows), and docs, React and Vue parity, and QA for each tool.

**Calibration from v1 and v2 (git history):**

| Version | Calendar days | Scope | Diff |
|---|---|---|---|
| v1 (EOA-18739) | 7 (2026-11-18 to 11-24), 34 commits | Composer core, Fields, Link, counter, form association | 44 files, about 10,800 lines |
| v2 (EOA-21589) | 11 (2026-11-24 to 12-04), 44 commits | `bds-emoji-picker`, Emoji tool, Short URL, accessibility, full cross-browser and wrapper QA | 76 files, about 15,600 lines: about 2,950 source lines (no JSON) and the rest tests |

v2 delivered two tools and one new molecule in about two weeks, at roughly four test lines per source line.

**Estimate (judgement, not measured):** all of v3 is about 4 to 6 weeks in four phases:

1. Refactor, mode mechanism, `aria-pressed`, `whatsapp` mode: about 1 week.
2. `html` base and the text formatting of the header and footer screen (`4838:2560`): serialiser, paste cleaning, B/I/U/S, Clear formatting, Font, Size, colours, Alignment, Format (headings), Horizontal line, Source view, fields inside rich content: about 2 weeks.
3. Image, Table, lists with Indent and Outdent, link as anchor with Unlink, Undo and Redo buttons, Blockquote: about 2 weeks; Table alone about 1 week. (Blockquote was later dropped and Unlink, Indent and Outdent became menu items: icon decisions, F8.)

Re-cut on 2026-12-04 (user): the styling tools moved from phase 3 to phase 2 because the main HTML use case is inline-styled email content, and lists, links and history moved to phase 3. A straight swap was not possible: the styling tools write HTML and need the `html` base. Neither phase replaces a whole screen until Image and Table exist, because all three HTML screens have both. Find, Replace and Maximize were dropped.

### F6. Inline styles or classes: how CKEditor handles it (checked against the CKEditor docs, 2026-12-04)

CKEditor 4 writes one style per editor, chosen in configuration. Every styling feature has a style definition whose default is an inline style: `colorButton_foreStyle` and `colorButton_backStyle` (`<span style="color|background-color: …">`; since 4.15 a `colorName` placeholder allows a class instead), `fontSize_style` and `font_style` (`<span style="font-size|font-family: …">`), and alignment (`text-align`, or classes through `config.justifyClasses`). The Advanced Content Filter (`config.allowedContent`, built from the enabled buttons by default) removes every tag, attribute, class and style not allowed, on load and on paste. CKEditor 5 is similar: font values outside the configured list are dropped unless `supportAllValues: true`.

An unconfigured CKEditor 4 therefore writes inline styles. Whether the products changed this is unknown until a saved value is inspected (no sample available on 2026-12-04).

**Cost of supporting both:** only the styling tools are affected (Font, Size, Text colour, Background colour, Alignment; image and table sizes to a lesser degree). The internal model is the same (a mark or attribute holding a value); the styles differ in how HTML is read and written.

- **Reading both** (parse rules for `style` and `class`): small, and useful for migrating content whatever the stored style is.
- **Writing both:** a prop to choose, a second write rule and a doubled test set per styling tool, two menu designs (free values for inline styles, a token list for classes), and, for classes, a Boreal stylesheet that consumers must load wherever the content is displayed, outside the editor too. That stylesheet and its class names become a new public contract. Estimate (judgement): about 2 to 3 extra days in phase 3.

**Use cases in a CPaaS (2026-12-04).** Inline styles fit HTML that leaves the platform or carries the customer's brand: email campaigns and transactional email, email header and footer templates, customer-branded content (free colour values, not Boreal tokens), HTML handed to other systems (CRM, PDF generation, exports), and agent-written email replies. Classes fit only content shown inside the platform's own UI with the Boreal stylesheet loaded: in-product help text and announcements, internal notes and knowledge-base articles in an agent console, and platform-hosted pages that do not carry the customer's brand. SMS, WhatsApp, RCS and push need no HTML (`text` and `whatsapp` modes, 12 of the 15 screens).

**Decision (user, 2026-12-04):** read both styles (parse rules for `style` and `class` on every styling tool); write inline styles by default; add class output only when an in-product use case asks for it. The internal design keeps one output setting per styling tool so classes can be added later without a breaking change. A saved HTML sample from one of the three HTML screens should still be checked before phase 3.

## Options evaluated

### Structure

| Option | Summary | Verdict |
|---|---|---|
| **A. Tool modules inside one component** | Each tool is its own module (schema contribution, commands, shortcuts, on/off state, toolbar rendering). The component orchestrates; rich tools load with `import()` on first use. | **Chosen (user, 2026-12-04).** Keeps one public component and the ADR 0023 model; caps file length per tool. |
| B. Separate `bds-rich-text-editor` sharing a core | Naturally separate bundles, but two public APIs, duplicated form and toolbar wiring, and a migration choice for consumers. Same file-size problem unless it also uses tool modules. | Rejected. |
| C. Tools as public custom elements in the slot | Most flexible for consumers, but makes the engine public API, against ADR 0023. | Rejected. |

**Decision (user, 2026-12-04):** the HTML editor is the same `bds-text-editor` in an opt-in HTML mode, not a separate tag. Plain text stays the default.

**Decision (user, 2026-12-04):** the WhatsApp composer is in v3, as a third output mode in the same mechanism: `text` (default), `whatsapp` and `html`. In approach A a formatting tool such as Bold is one module whose output depends on the mode: `<strong>` in `html`, `*…*` in `whatsapp`. The `whatsapp` mode keeps the plain-text value contract (ADR 0021) and plain-text counting (ADR 0022), so it can ship before the `html` mode and prove the mode mechanism on small output first.

**Decision (user, 2026-12-04):** moving Emoji, Link and Fields out of the component into tool modules is the first task of the v3 implementation plan, not a separate ticket. It changes no behaviour: the existing specs must pass unchanged, and a Stryker run before and after shows the refactor kept the tests' strength. Every new tool builds on it.

### Who owns the tools: internal modules or public plugins

Considered on 2026-12-04: leave the component as it is and ship the missing features as plugins or add-ons. The core cannot stay unchanged either way: `schema.ts` allows only paragraphs, text and field chips; `serializer.ts` writes only plain text; and the slot's `insertText`/`insertField` cannot wrap a selection or report an on/off state. Plugins therefore need the same extension point as the tool modules. The real question is whether that contract is private or public.

| Public plugins (consumer-registered or a separate package) | |
|---|---|
| For | Today's code and specs untouched; bundle cost opt-in by import; small separate PRs; products could build richer tools than the slot allows. |
| Against | ProseMirror becomes public API, against ADRs 0020 and 0023, so an engine upgrade can break consumers; a plugin API to version and support in React and Vue; UI and accessibility drift in product-written plugins; a test matrix of plugin combinations; plugin UI from outside the package rendering inside a Stencil component is unverified. |

Keeping the old tools inline while only new tools become modules leaves two patterns and the 1,369-line class in place, to save a refactor of about 1 to 2 days that the existing specs protect.

**Decision (user, 2026-12-04):** the tools are internal modules; there is no public plugin API. The contract can be opened later if products need formatting tools of their own that the slot cannot express (ADR 0023 allows adding capabilities without a breaking change).

*(Further options in progress.)*

### F7. No new standalone component is expected (checked 2026-12-04)

`bds-emoji-picker` became its own component because nothing similar existed, it is reusable outside the editor, and it carries its own data. None of the v3 tools needs that:

| Tools | Built from |
|---|---|
| Marks, Undo and Redo, Horizontal line, Alignment | ProseMirror commands and `bds-button` |
| Format (with Clear formatting), Lists (with Indent and Outdent), Font, Size | `bds-dropdown` + `bds-list-menu`, as the Fields menu |
| Link as anchor, Remove link | the existing link popover |
| Source view | `bds-textarea` (on `develop` since EOA-21591, not on the v2 branch) |
| Image | a popover or `bds-dialog` form: URL and alt text (`bds-text-field`); an optional consumer upload hook, shaped like `linkTransform`, could use `bds-file-picker` |
| Table | rows and columns entered with `bds-number-field` in a popover (no hover-grid picker); a row and column menu with `bds-dropdown`; cell selection from `prosemirror-tables` |
| Text and background colour | `bds-color-controls` and `bds-color-format` (the panel parts of `bds-color-picker`) in the tool's own `bds-popover`; no change to `bds-color-picker` (checked in F10). Two small gaps: alpha always shows, and "Suggested colors" is not localisable. |

A new component would only be needed if design asks for UI these parts cannot express, such as a hover grid for table size.

### F8. Building without Figma designs (2026-12-04)

No Figma designs will be requested for v3. Most of the UI does not need them, because it is composed from existing Boreal components that already have designs, and a rich-text toolbar is a standard pattern with public references:

- **Behaviour:** CKEditor 4 (what users know today) and CKEditor 5; the WAI-ARIA Authoring Practices toolbar example, which is itself a text-formatting toolbar (toggle buttons with `aria-pressed`, an alignment group, a font menu), for keyboard and screen-reader behaviour.
- **Visuals:** `bds-toolbar`, `bds-button` (plain), `bds-divider`, `bds-dropdown` + `bds-list-menu`, `bds-popover`, `bds-dialog`, `bds-text-field`, `bds-number-field` and the colour-picker parts, all already designed.
- **Defaults to copy:** CKEditor 4 ships default lists for fonts, sizes and colours (its colour palette is 24 colours, `config.colorButton_colors`). Copying them keeps migrated content and user habits intact; they would be props with defaults, not design decisions.

Four items still need someone to decide and review, ranked by risk:

| Item | Why | Proposal |
|---|---|---|
| **Formatting icons** | 8 glyphs are missing from both the font and the Figma icon library (see *Icon availability and decisions* below). | **Decided (user, 2026-12-04):** every missing glyph has a fallback, so none blocks a phase. Request Strikethrough, Numbered list and Clear formatting from the icon designer to improve the fallbacks. |
| Pressed look of a toolbar button | No Boreal "selected" state for `bds-button` exists. | Reuse an existing selected-state token (for example the selected item of `bds-list-menu`) and get it approved in Storybook. |
| Styles of rich content inside the editor (headings, horizontal line, tables, blockquote) | For email output the editor should look like what recipients see, which is closer to browser defaults than to Boreal typography. | Neutral, browser-like content styles scoped to the editable area; reviewed with the other states. |
| Layout of the Image and Table forms | Small forms; CKEditor 4 uses dialogs. | Compose from existing fields; reviewed in Storybook. |

#### Icon availability and decisions (checked 2026-12-04)

Sources: `apps/boreal-docs/src/stories/images-icons/icons/helpers/icons.json` (412 icons, the font); the published Storybook "All icons" story, where 36 candidates were rendered with the real font (`boreal-styles.css`, served from the Boreal S3 bucket) to confirm what each glyph shows; and the Figma icon library, file `i1oibC3iIYKuEcslAI0d9B`, page "↳ Icons Vector" (`4272:19764`), 449 icons. Of the 60 Figma icons not yet in the font, none is a formatting icon: `colors` (`9064:9480`) is a painter's palette, `pen` (`9061:9462`) a pen nib, and `check-numbers` (`5510:8504`) a checklist. So the gaps are undesigned, not only unexported. `ICONS` in `Icons.ts` is a curated subset (it registers only `Link` and `Table` among these), so v3 adds the names it uses there.

**Available (17):** Bold `bold-font`, Italic `italics-font`, Underline `underlined`, Code `code`, Align left, centre, right and justify (`align-text-left`, `align-text-center`, `align-text-right`, `align-justified-text`), Bulleted list `point-list`, Table `table`, Image `photo`, Undo `arrow-undo`, Link `link`, Horizontal line `solid-line`, Text colour `text` (an "A" over a bar, as in CKEditor), Source `document-html`; Emoji `emoji-circle` and Fields `add-fields` are already used.

**Decision (user, 2026-12-04):** every missing glyph gets a fallback built from what exists; inline SVG is a last resort.

| Missing glyph | Phase | Handling |
|---|---|---|
| Strikethrough | 1 | Text button: the letter "S" with a line through it, as in the `RichContentEditorToolbar` story's letter buttons. Replaced by the glyph when it arrives. |
| Redo | 3 | `arrow-undo` mirrored with CSS (`transform: scaleX(-1)`); `arrow-clockwise` reads as refresh. |
| Background colour | 2 | The `text` glyph on a colour swatch drawn with CSS, which also shows the current colour (as in CKEditor). |
| Unlink | 3 | No toolbar button: a "Remove link" action inside the link popover (as in CKEditor 5). |
| Numbered list, Indent, Outdent | 3 | One **Lists** menu button (`point-list` icon with a chevron): Bulleted list, Numbered list, Increase indent, Decrease indent; the current list type shows as selected. Tab and Shift+Tab also indent inside lists. |
| Clear formatting | 2 | Last item of the **Format** menu (Paragraph, Heading 1 to 3, …, Clear formatting). |
| Blockquote | — | **Dropped** (one screen only). |

To request from the icon designer, to improve the fallbacks: Strikethrough first, then Numbered list and Clear formatting; optionally Indent, Outdent and a Redo matching `arrow-undo`.

Review replaces upfront design: mock-ups on the design page artifact and the Storybook stories are checked by the user (and a designer if available) before each phase's PR.

### F9. The existing "Text formatting toolbar" docs example (checked 2026-12-04)

`apps/boreal-docs/src/stories/layouts/bds-toolbar/` has two related stories: **Text formatting toolbar** (`TextFormattingBar`, after the WAI-ARIA APG toolbar example: B/I/U, alignment, Cut/Copy/Paste, Help) and **Rich content editor toolbar** (`RichContentEditorToolbar`: B/I/U as text, H1/H2, link, image, file). Structurally they match section 3: `bds-toolbar` with labelled `bds-button-group`s, dividers, and the same icons (`bold-font`, `italics-font`, `underlined`, `align-text-*`).

They are static markup, not a working pattern, and they confirm the toggle-state gap:

- `aria-pressed` and `aria-label` are set on the `bds-button` host, but `bds-button` passes only its `label` prop to the inner `<button>`. In the published Storybook the focused Bold button has no `aria-label`, no `aria-pressed` and no text, and the component's own "No accessible name found" warning fires 10 times on the page. Screen readers get unnamed buttons with no state.
- The pressed Align left button uses `color="primary"`, but it renders like the others, so there is no visible pressed look to reuse either.
- The divider is a local `div` with a hard-coded fallback colour, not `bds-divider`; the JSDoc lists a font-size spin input and a night-mode toggle that the markup does not render.

What v3 takes from it: the grouping and icons. What v3 adds: `aria-pressed` forwarded by `bds-button` to its inner button (decided 2026-12-04, below), a pressed look styled inside the editor, state driven by the editor, `bds-divider`, menus for Format, Font and Size, and colour popovers. Once the forwarding exists, the stories' `aria-pressed` starts working and they still need `label` for names; that is a docs fix outside the editor, logged as §19 in `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md`.

### F10. Spike checks (run 2026-12-04)

**1. Lazy-loading a module that contains JSX: works.** There was no precedent in the repo (only data, SVG and libraries such as `dompurify` were loaded with `import()`). A throwaway probe was added and then reverted: a `tools/probe/probe-tool.tsx` exporting a function that returns JSX, loaded with `import()` from the editor's `componentDidLoad`, stored in a `@State()` and called in `render`. Built with Stencil 4.45.2 (`dist`, `www`, `dist-custom-elements`) into a scratch directory:

- Each build emitted the probe as its own chunk (183 bytes in `dist/esm`), imported only by the editor entry, and importing `h` from the shared runtime chunk, so the runtime is not duplicated.
- In the browser, all 17 editors of the playground (`www`, lazy loader) and an editor registered with `defineCustomElement` from `dist-custom-elements` rendered the probe's JSX after the chunk loaded, and the editor kept working (`insertText`, ProseMirror mounted). The `dist-custom-elements` output has no bare imports, so the chunk resolves without a bundler.
- Not checked: the React and Vue wrappers through the pack apps; they consume the same two outputs, so this is a QA item for phase 1, not a risk.

So tool modules can carry their own `render` and load on first use; Section 1 holds as written.

**2. Package versions (npm registry, 2026-12-04).** All MIT.

| Package | Latest | Installed in the library | Peer needs |
|---|---|---|---|
| `prosemirror-schema-list` | 1.6.1 | no | model, state, transform ^1.7.3 |
| `prosemirror-inputrules` | 1.7.0 | no | state, transform |
| `prosemirror-tables` | 1.8.5 | no | keymap ^1.2.3, model ^1.25.4, state ^1.4.4, transform ^1.10.5, view ^1.41.4 |
| `prosemirror-view` | 1.44.1 | `~1.42.9` | — |
| `prosemirror-model` | 1.25.13 | `~1.25.13` | — |
| `dompurify` | 3.5.1 | `^3.4.17` | — |

The installed versions meet every requirement of the three new packages, so adding them needs no upgrade of the existing ones. `prosemirror-view` is two minors behind; the `~` range keeps it there, which is a separate dependency-update decision. Versions to pin are fetched again when each phase's plan is written.

**3. Bundle cost (esbuild 0.28.2, minified, gzipped, JS only, production `NODE_ENV`, as in the engine spike).** Base = what the editor imports today (model, state, view, history, keymap, commands): 66.4 kB.

| Addition | gzip added | Phase |
|---|---|---|
| `prosemirror-inputrules` | +1.0 kB | 1 (WhatsApp markers), if used |
| `prosemirror-schema-list` | +1.5 kB | 3 |
| `prosemirror-tables` | +12.9 kB, plus 0.5 kB CSS (`style/tables.css`) | 3 |
| All three | +15.1 kB | |

Small against the 147 kB editor chunk, and all of it lands in lazily loaded tool chunks, not in the `text`-mode path. The editor's own code for the new tools is not counted here; the per-phase bundle check measures it.

**4. Colour picker panel: compose, no change to `bds-color-picker` needed.** `bds-color-picker` renders its popover content from two public sub-components: `bds-color-controls` (colour box, hue and alpha sliders, a default slot, "Suggested colors" swatches; prop `hsva`, `colorSwatches`; event `bdsPickerChange`) and `bds-color-format` (format and value inputs, optional dropper; events `bdsFormatColorChange`, `bdsFormatAlphaChange`). The colour tools put the same two in their own `bds-popover`, pass the CKEditor 4 palette as `colorSwatches`, and reuse `parseColor`, `toHexString` and `isValidColorValue` from `bds-color-picker/helpers/color-utils.ts`. A "Remove colour" (CKEditor's "Automatic") `bds-button` goes in the popover too. Two gaps in the sub-components, both small:

- The alpha slider and alpha input always show. Email clients do not all support `rgba()` (Outlook desktop does not), so the tools should write opaque hex. Either add a prop to hide alpha in `bds-color-controls` and `bds-color-format`, or ignore alpha and write hex. To decide in the phase 2 plan.
- "Suggested colors" is a hard-coded English label, so the colour popover cannot be localised through `labels` without a prop on `bds-color-controls`.

**Phase 1 bundle check (2026-12-11).** Production build against the branch base: the `bds-text-editor` entry chunk went from 147,114 to 156,006 bytes gzipped (+8,892, +6.04%; raw 622,475 to 664,269). The format mechanism, the add-on contract and the four mark tools account for 99.4% of it, with no new dependency and no ProseMirror code outside the editor chunk. `bds-button` grew by 967 bytes gzipped (9,909 raw) from the `aria-pressed` and `aria-disabled` styles.

### Toggle state without a `pressed` prop (decided 2026-12-04)

Design has not added a pressed variant to `bds-button`, so the `pressed` prop proposed in section 3 was reconsidered. Showing the state is still required: the formatting buttons are toggles, so assistive technology must get their state (WCAG 4.1.2), and sighted users must see it.

| Option | Verdict |
|---|---|
| A. `pressed` prop on `bds-button` (state plus a selected variant) | Rejected for now: a design addition nobody has approved. |
| B. The editor renders its own native `<button aria-pressed>` toggles, as the `bds-date-picker` presets do (`$boreal-ui-primary-base` / `$boreal-text-inverse` when selected) | Fallback: no `bds-button` change, but copies its base styles (size, hover, focus ring). |
| **C. `bds-button` forwards host `aria-pressed` to its inner `<button>`; the editor styles the pressed look** | **Chosen (user).** An accessibility fix, not a variant; `bds-card` already forwards `aria-pressed`; fixes §19 without editing the stories' state markup. |
| D. `bds-checkbox-button` and `bds-radio-button` | Rejected: both are form-associated (they would join the surrounding form's validation and reset inside an editor that is itself a form field) and sized for text labels, not 28px icon buttons. |
| E. No state | Not viable: fails WCAG 4.1.2 and the toolbar acceptance criterion. |

Implementation notes for option C:

- `inheritAttributes` (`utils/a11y/attributes.ts`, used by `bds-card`) copies the attribute once in `componentWillLoad` and removes it from the host, so later changes are lost. The editor changes `aria-pressed` on every selection change, so `bds-button` needs live forwarding: a `MutationObserver` on the host's `aria-pressed`, mirrored into internal state and rendered on the inner `<button>`, then removed from the host (on a custom element with no role it would be an invalid ARIA attribute). Disconnect the observer in `disconnectedCallback`.
- The pressed look lives in the editor stylesheet, on the inner button (`.bds-text-editor__toolbar .bds-button[aria-pressed='true']`; the host attribute is removed after forwarding), reusing an existing selected-state token pair; it depends on `bds-button`'s light-DOM markup (`.bds-button`), which is acceptable inside the same package. If design later adds a pressed variant, the editor switches to it with no API change.
- Specs: forwarding at load, after a later change, and after removal; no `aria-pressed` left on the host.

## Validated design sections

Presented in the brainstorming session and confirmed by the user on 2026-12-04.

**1. Tool modules.** A tool implements one internal contract: `id`, the `formats` it is allowed in, its `schema` contribution (nodes, marks), `plugins` (shortcuts, paste and input rules), `isActive` (drives `aria-pressed`), `isEnabled`, and `render`. Tools with their own UI (popovers) keep that state in their own controller and request a re-render instead of adding `@State()` to the component. The component keeps props, form association, validation, lifecycle, label, helper text, counter and toolbar layout; it builds the schema and plugins from the active tools only. `text`-mode tools stay in the main chunk; formatting tools and the `html` mode load with `import()` (refined in ADR 0026: the `whatsapp` marks stay in the main chunk too). Layout: `bds-text-editor.tsx` (target under about 600 lines), `tools/` (registry, contract, one folder per tool with its specs), `formats/` (text, whatsapp, html), `helpers/` (as today). Lazy-loading a module that contains JSX was verified in both builds (F10).

**2. Modes and value.** `format`: `text` (default) | `whatsapp` | `html`; `value` is always a string; each mode is a `formats/` module with `parse` and `serialize`.

| | `text` | `whatsapp` | `html` |
|---|---|---|---|
| Value | Plain text (ADR 0021) | Plain text with `*` `_` `~` and code markers | HTML string |
| Reading | As today | Paired markers become marks; an unpaired marker stays literal | `DOMParser.fromSchema`; markup of tools not enabled is dropped |
| Fields | Token | Token | Token inside the HTML |
| Counting | As today | Includes the markers | Visible text and fields, no tags |
| Paste | Plain text | Keeps the mode's marks, the rest as text | `dompurify` (`transformPastedHTML`), then the schema |

HTML is normalised on load without firing `bdsChange`, which the docs must state as the main migration risk. Source view (`html` only) swaps the editable area for a plain text area and parses back through the same cleaning path. Changing `format` at runtime rebuilds the schema and re-parses `value`; documented as set once. Styling tools read inline styles and classes and write inline styles (F6 decision).

**3. Toolbar.** `toolbar` keeps its syntax; ids not allowed in the current mode are ignored with a warning. Built from existing parts: `bds-toolbar`, `bds-button-group`, `bds-divider`, `bds-dropdown` + `bds-list-menu` (Format, Font, Size, showing the current value, blank when mixed), and `bds-popover` + `bds-color-picker` for colours. On/off state: `bds-button` forwards host `aria-pressed` to the inner button (see *Toggle state* below; a `pressed` prop was the first proposal); `bds-toggle` is a switch, not a toggle button. Toolbar state is computed once per transaction and rendered once. Long toolbars use the existing `bds-toolbar` `wrap` prop (two rows, as CKEditor); an overflow "More" menu is deferred. Each tool brings its shortcuts (shown in its tooltip); the one-tab-stop, arrow-key, `Alt+F10` and `Escape` model is unchanged. Design dependencies: the pressed look, menu widths and the colour popover.

**4. Error handling and testing.** Untrusted HTML enters through `value`, paste and Source view, and each path goes through three layers: `dompurify` with its defaults (removes scripts, `on*` handlers and `javascript:` URLs; URL attributes limited to safe protocols); the document model (drops every tag and attribute no enabled tool declares); and value validation in each styling tool's read rule (colours, size pattern, configured fonts), because `dompurify` keeps `style` attributes without checking the CSS in them (checked against the DOMPurify threat-model docs, 2026-12-04). The Link tool allows only `http`, `https`, `mailto` and `tel`; images need `https`. Output is produced only by tool write rules. The docs state that the editor is not a security boundary: values must be cleaned again on the server before display. Normalisation on load fires no `bdsChange`; a developer warning listing what `dompurify` removed is decided during planning. The `html` mode cannot parse `value` before its chunk loads: the editor shows a loading state, and on failure an error text (new `labels` key) and read-only state, and never serialises an empty document over `value`; a failed dynamic import does not recover without a reload (v2 finding). Over-limit content from Source view is kept and reported as `tooLong` (ADR 0022). Tests: pure per-tool specs next to each module (schema, commands, `isActive`, output per mode); per-mode round-trip specs (`serialize(parse(x))`, WhatsApp marker edge cases, an HTML corpus of attack payloads and real CKEditor 4 content once a sample exists); component specs for orchestration only, with the existing specs passing unchanged after the refactor; coverage then Stryker at 90% or more per unit, v1 and v2 units included; failure-modes catalog; browser QA in Chromium, WebKit and Firefox (selection, IME, paste from Word and Google Docs, `aria-pressed` with screen readers); React and Vue parity through the pack apps; and a bundle check that the `text`-mode chunk grows only by the refactor.

## Recommendation

1. **Structure:** one `bds-text-editor` with internal tool modules and three output modes (`text`, `whatsapp`, `html`), as in the validated sections. No public plugin API.
2. **Delivery in phases**, each one or two reviewable pull requests:
   - **Phase 1 (about 1 week, fits the first v3 delivery):** move Emoji, Link and Fields into tool modules with no behaviour change; the mode mechanism; `aria-pressed` forwarding in `bds-button`; the `whatsapp` mode with Bold, Italic, Strikethrough and Code. Replaces the two WhatsApp screens on CKEditor 4 and brings the component under about 600 lines.
   - **Phase 2 (about 2 weeks):** the `html` mode with cleaning, and the formatting of the email-like header and footer screen: B/I/U/S, Clear formatting, Font, Size, Text and Background colour (read both styles, write inline), Alignment, Format (headings), Horizontal line, Source view as a plain text area, and fields inside rich content.
   - **Phase 3 (about 2 weeks):** Image, Table, the Lists menu (bulleted, numbered, indent, outdent), link as anchor with "Remove link" in its popover, Undo and Redo buttons. Blockquote dropped (icon decisions, F8).
   - ~~Phase 4: Find, Replace, Maximize.~~ **Dropped (user, 2026-12-04)** for the reduced scope. Maximize appears in two of the three HTML screens, so product can ask for it back.
3. **Spike checks: done (F10).** Lazy JSX modules work in both builds; the three new ProseMirror packages fit the installed versions and add about 15 kB gzipped in total, all lazy; the colour tools compose `bds-color-controls` and `bds-color-format` (alpha and label gaps to decide in phase 2). Phase 1 can be planned.
4. **Decision records:** ADR 0026 (`format`, the WhatsApp value, on/off tools) before phase 1, drafted 2026-12-04 as Proposed; its HTML amendment before phase 2, backed by a value copied from a live screen or a generated CKEditor 4 corpus (design doc, phase 2 section). No Figma designs will be requested: the visuals come from existing Boreal components and the behaviour from reference editors (see F8).

## Expected file tree (end of phase 3, after the re-cut)

Paths under `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/` unless stated. P1 to P3 mark the phase that adds or changes each item.

| Folder | Contents |
|---|---|
| `./` | `bds-text-editor.tsx` (P1, slimmed to orchestration, target under about 600 lines), `bds-text-editor.scss` (P1 to P3, styles for rich content) |
| `types/` | existing files; `format` and tool-id enums (P1) |
| `utils/` | `constants.ts`: new `labels` keys per tool and the load-error text (P1 to P3) |
| `helpers/` | unchanged in P1 so the existing specs keep their imports: `editor-adapter`, `counter`, `field-view`, `insertion`, `serializer` (now the `text` format's implementation); `schema.ts` builds the schema from the active tools (P1); `plugins/` gains the HTML paste cleaner (P2) |
| `formats/` | `index.ts` registry, `text.ts` (wraps the existing serializer), `whatsapp.ts` (P1); `html.ts`, `sanitize.ts` with the `dompurify` setup, both lazy (P2) |
| `tools/` | `registry.ts`, `types.ts` (the contract), `toolbar-state.ts`, `render.tsx` (shared button and menu rendering) (P1) |
| `tools/emoji/`, `tools/link/`, `tools/fields/` | each a `*-tool.tsx` plus a controller for popover state (P1); Link gains the anchor and "Remove link" in P3 |
| `tools/marks/` | one mark-tool factory plus definitions: Bold, Italic, Strikethrough, Code (P1); Underline (P2) |
| `tools/blocks/` | Format menu (headings, Clear formatting as its last item), Alignment, Horizontal line (P2); the Lists menu (P3) |
| `tools/source/` | Source view (P2) |
| `tools/history/` | Undo and Redo buttons (P3; the keyboard shortcuts already work through `prosemirror-history`) |
| `tools/styling/` | Font, Size, Text and Background colour, shared style-value validation (P2) |
| `tools/image/`, `tools/table/` | Image (P3); Table with its row and column menu (P3) |
| `tools/*/__test__/`, `formats/__test__/` | pure specs per tool and per format (P1 to P3) |
| `__test__/` | the existing 17 spec files and test utilities, unchanged in P1; orchestration specs for modes, registry, toolbar state and lazy loading (P1, P2) |

Outside the editor folder:

| Location | Change |
|---|---|
| `components/actions/bds-button/` | live `aria-pressed` forwarding and its spec (P1); no styles |
| `packages/boreal-web-components/package.json` | `prosemirror-schema-list` and `prosemirror-tables` (P3); `dompurify` is already a dependency |
| `apps/boreal-docs/src/stories/forms/bds-text-editor/` | stories and MDX per mode and tool group (P1 to P3) |
| `apps/boreal-docs/src/stories/actions/bds-button/` | accessibility note on `aria-pressed` in the MDX (P1) |
| `ai-docs/decisions/` | ADR 0026 for `format` and the WhatsApp value (before P1); its HTML amendment (before P2) |
| `ai-work/` | implementation plan, failure-modes catalog rows, QA test plan |

The React and Vue wrappers are generated and need no manual change; `bds-toolbar` needs none either (`wrap` exists).

## Open questions

- `whatsapp` mode details: whether the markers count towards the limit (WhatsApp counts them), how typed markers are parsed back into formatting, and whether `</>` means inline code (`` ` ``) or a block (```` ``` ````).
- What the HTML output is for: email header and footer markup (inline styles, tables for layout) or web content (classes, semantic tags). This decides the allowed markup and how Font, Size and colours serialise.
- Image source: URL only, or an upload hook supplied by the app?
- Source view: a plain `textarea`, or a code editor with highlighting (bundle cost)?
- The unidentified block tool in `4838:2557`.
