# QA Bug Reports Index

## Open

| File | Ticket | Component | Severity | Priority | Title |
| ---- | ------ | --------- | -------- | -------- | ----- |
| [2026-07-06-bds-search-bar-bug-001.md](./2026-07-06-bds-search-bar-bug-001.md) | — | `bds-search-bar`, `VirtualScrollController` | Medium | P2 | bds-search-bar suggestion-list "virtualization" only repositions DOM nodes — it does not reduce moun… |
| [2026-11-30-form-fields-bug-001.md](./2026-11-30-form-fields-bug-001.md) | — | `useFormField`, `bds-textarea`, `bds-text-field`, `bds-tag-field` | Medium | P2 | initial value assigned by the React wrapper never reaches FormData for bds-textarea, bds-text-field… |
| [2026-11-30-bds-typography-bug-001.md](./2026-11-30-bds-typography-bug-001.md) | — | `bds-typography` | Low | P3 | bds-typography info icon is exposed to assistive tech and appends a private-use glyph to the label's… |
| [2026-11-30-form-field-shell-bug-001.md](./2026-11-30-form-field-shell-bug-001.md) | — | `form-field-shell` | Low | P3 | form-field focus ring shows on mouse focus, not only keyboard focus (--focused modifier) |
| [EOA-21591-form-fields-bug-001.md](./EOA-21591-form-fields-bug-001.md) | EOA-21591 | — | Low | P3 | [Form fields] Nested slot="helper-text" renders an empty helper and a dangling aria-describedby |
| [2026-12-01-bds-calendar-grid-bug-001.md](./2026-12-01-bds-calendar-grid-bug-001.md) | — | `bds-calendar-grid`, `KeyboardController` | Low | P3 | bds-calendar-grid roving tab stop does not follow focus that is not a keyboard move or a parent re-render (programmatic focus, disabled and filler cells, quick-picker cells) |

## Fixed

| File | Ticket | Component | Severity | Priority | Title |
| ---- | ------ | --------- | -------- | -------- | ----- |
| [2026-07-29-bds-dialog-bug-001.md](./2026-07-29-bds-dialog-bug-001.md) | — | `bds-dialog` | High | P1 | bds-dialog closes when clicking anywhere inside its own content, not just the backdrop |
| [EOA-10544-bds-select-bug-001.md](./EOA-10544-bds-select-bug-001.md) | EOA-10544 | `bds-select` | High | P1 | bds-select — valueChange and bdsChange fire twice per selection with inconsistent detail values |
| [EOA-10544-bds-select-bug-002.md](./EOA-10544-bds-select-bug-002.md) | EOA-10544 | `bds-select` | High | P1 | bds-select — Popover does not close after item selection |
| [EOA-10544-bds-select-bug-003.md](./EOA-10544-bds-select-bug-003.md) | EOA-10544 | `bds-select` | High | P1 | bds-select[multiselect] — max-tags limit on slotted bds-tag-field is not enforced for list selection… |
| [2026-08-19-shared-field-error-message-bug-001.md](./2026-08-19-shared-field-error-message-bug-001.md) | EOA-17093 | `bds-text-field`, `bds-tag-field`, `bds-number-field` | Medium | P2 | errorMessage never overrides the built-in validation message unless error is also manually forced tr… |
| [2026-08-27-bds-table-bug-001.md](./2026-08-27-bds-table-bug-001.md) | — | `bds-table`, `bds-calendar-grid`, `boreal-docs` | Medium | P2 | bds-table and bds-calendar-grid leak unscoped table/th/td CSS onto each other |
| [EOA-10062-bds-tooltip-bug-001.md](./EOA-10062-bds-tooltip-bug-001.md) | EOA-10062 | `bds-tooltip`, `anchoredMixin`, `bds-typography`, `bds-text-field` | Medium | P2 | Tooltip anchors to form field container instead of trigger icon |
| [EOA-14605-bds-search-bar-bug-001.md](./EOA-14605-bds-search-bar-bug-001.md) | EOA-14605 | `bds-search-bar` | Medium | P2 | bds-search-bar — duplicate loading spinner, over-broad style overrides, distorted spinner, and non-r… |
| [EOA-15147-bds-tooltip-bug-001.md](./EOA-15147-bds-tooltip-bug-001.md) | EOA-15147 | `bds-tooltip` | Medium | P2 | stayOnHover never keeps the tooltip open, and the Storybook controls for hideArrow/stayOnHover have… |
| [2026-11-30-bds-tooltip-bug-001.md](./2026-11-30-bds-tooltip-bug-001.md) | EOA-22368 | `bds-tooltip` | Low | P3 | every bds-tooltip uses the same id="tooltip-content", so multiple tooltips on a page produce duplica… |
| [2026-08-06-bds-button-accessible-name-remaining.md](./2026-08-06-bds-button-accessible-name-remaining.md) | EOA-17133 | `bds-pagination`, `bds-dialog`, `bds-drawer`, `bds-popover` | Low | P3 | Remaining [BorealDS Button] No accessible name found sources — numbered pagination buttons and dialo… |
| [2026-08-18-bds-popover-bug-001.md](./2026-08-18-bds-popover-bug-001.md) | EOA-17085 | `bds-popover`, `bds-tooltip` | Low | P3 | data-hidearrow attribute name is inverted from its actual meaning in bds-popover and bds-tooltip |
