# ADR 0025 — Localizable strings that contain numbers or plurals

**Date:** 2026-11-24
**Status:** Accepted (EOA-21589, 2026-11-24)

---

## Context

ADR 0014 sets the prop shape for localizable copy: a component with two or more strings exposes one `labels` object merged with `DEFAULT_<COMPONENT>_LABELS`. It explicitly leaves two questions open, and says each needs its own ADR once a component requires it:

1. **Plurals.** A flat string cannot say "1 day" and "18 days".
2. **Values inside a string.** A string that embeds a number, such as "N characters left" or a "longer than {max}" error.

`bds-text-editor` is the next component that needs both. Its accessibility work announces "N characters left" when the count crosses a threshold (ADR 0022 defers the localisation of that string to this ADR). The shared-component follow-ups ticket also lists a `{max}` placeholder for `tooLong` messages.

### What already ships

`bds-date-picker` solved plurals before this ADR existed. Its `DatePickerFooterLabels` carries a singular and a plural word per unit:

```ts
rangeSummaryDaySingular: 'day',
rangeSummaryDayPlural: 'days',
rangeSummaryHourSingular: 'hour',
rangeSummaryHourPlural: 'hours',
rangeSummaryMinuteSingular: 'minute',
rangeSummaryMinutePlural: 'minutes',
```

The component picks the word by count and composes the number and the word itself (`18 days`). Consumers localise by overriding the words, and a spec covers a French override (`jours`, `heures`). ADR 0014's note that Phase 7 would need a plural mechanism is therefore out of date: the mechanism exists and is in use.

### What it cannot do

- Only two forms. Languages with more plural categories (for example Russian, Arabic, Polish) cannot be expressed.
- The number always comes first, then the word. Languages that put the number elsewhere in the sentence cannot be expressed.

The library's current locales are English and Spanish (`bds-emoji-picker` and the editor's `emojiLocale` are `'en' | 'es'`), which both fit these limits.

---

## Non-Goals

- Does not introduce a project-wide i18n or message-catalog mechanism (still out of scope, as in ADR 0014).
- Does not change `bds-date-picker`. It already conforms to the decision below.
- Does not change `locale` handling.

---

## Options Considered

### Option A — Function label

`remainingCharacters?: (remaining: number) => string`. The consumer decides the whole sentence and can use `Intl.PluralRules` for any language.

- Handles every plural category and word order.
- A different mechanism from the date picker, so the library would have two plural conventions.
- JS property only. `labels` is already a JS property, so this adds no new restriction, but the object can no longer be plain serialisable data (JSON, a translation file) in one step.

### Option B — Template string with placeholders

`remainingCharacters: '{count} characters left'`, with the component replacing `{count}`.

- Solves word order and the `{max}` case, and the object stays plain data.
- Does not solve plurals by itself. "1 characters left" needs a second string, so it ends up as Option C plus a placeholder syntax.

### Option C — Singular and plural pair, as in `bds-date-picker`

`remainingCharactersSingular: 'character left'`, `remainingCharactersPlural: 'characters left'`. The component renders `${count} ${word}`, using the singular for exactly 1.

- Already shipped, tested and documented in one component, so consumers see one convention.
- Plain data, no function and no parser.
- Limited to two forms and number-first order, as described above.

### Option D — ICU message format

Full plural and select support, but it needs a parser dependency and a message syntax for what is today a handful of strings. Rejected for now.

---

## Decision

Adopt **Option C**, extended with one placeholder rule from Option B, so the library has a single convention.

1. **Counted strings** use a `<Name>Singular` / `<Name>Plural` key pair inside the component's `labels` object. The component uses the singular for a count of exactly 1 and the plural otherwise, including 0, and renders the number before the word. This is the existing `bds-date-picker` convention, now stated as the rule.
2. **Strings that embed a value but are not counted** (for example a limit in an error message) use a `{name}` placeholder inside the string, for example `'Maximum {max} characters'`. The component replaces each `{name}` it knows and leaves unknown placeholders untouched.
3. **Languages the pair cannot express** are out of scope until the library supports such a locale. At that point, a function label (Option A) is added as an optional override that takes precedence over the pair. The pair stays the default, so this is not a breaking change.

Applied to `bds-text-editor` (EOA-21589, T11):

- `remainingCharactersSingular` ("character left") and `remainingCharactersPlural` ("characters left"), rendered as `${n} ${word}`.
- `limitReached` ("Character limit reached") is a plain string.

---

## Consequences

- `bds-date-picker` needs no change. This ADR documents what it already does.
- T11 of the v2 plan is unblocked once this ADR is accepted. The two new keys go into `TextEditorLabels` and `DEFAULT_TEXT_EDITOR_LABELS`.
- A small shared helper that picks the word by count and joins it to the number can be added to avoid duplicating the rule in each component. It is not required by this ADR.
- ADR 0014's note that plurals need a new mechanism should point here once this ADR is accepted.
- Known limit: two plural forms and number-first order. It is recorded here so that a future locale with more forms triggers a deliberate extension (decision point 3) instead of a surprise.
