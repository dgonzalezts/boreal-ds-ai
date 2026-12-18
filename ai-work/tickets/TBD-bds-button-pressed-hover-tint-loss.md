# TBD — bds-button: a focused button shows its base colour, not its hover colour, in the solid primary, success and error variants

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source:** EOA-22749, plan task T35 (the text editor toolbar had the same pattern and was fixed in `11542d19`); checked against `bds-button.scss` on 2026-12-17
**Suggested project:** EOA · component: `bds-button` · type: Task, low priority, decision first

## Summary

In `bds-button.scss`, the shared `bds-button-logic` mixin writes `:hover` and then `:focus` with the same specificity. For the solid variant (`bds-button--var-default`) with `primary`, `success` or `error`, the mixin is called with `$focus-bg` set to the base colour and `$hover-bg` set to the dark colour. A button that has keyboard focus and is hovered therefore shows the base colour, not the darker hover colour.

## What is known

- Verified in the stylesheet: the three solid variants pass `$focus-bg: <base>` and a darker `$hover-bg`; the other variants pass no `$focus-bg`, so their focus colour equals their hover colour and nothing changes between the two.
- `bds-button` has no style for `aria-pressed`. The plan's original note ("pressed tint loss") described the text editor toolbar, not `bds-button`.
- `$focus-bg` is set explicitly, so the behavior may be intended: the focus ring is the focus signal and the fill returns to the base colour. Not confirmed with design. No Figma state was checked in EOA-22749.
- The variant class for danger is `bds-button--error`.

## Scope

**In:**
- Confirm with design whether hover on a focused solid button should keep the hover colour.
- If yes, change the rule order or specificity in the mixin, keeping the focus ring.

**Out:** the pressed look of toolbar buttons (done in the text editor).

## Acceptance Criteria

- [ ] A design decision is recorded: the base colour while focused is intended, or the hover colour must show.
- [ ] If the hover colour must show: a focused and hovered solid primary, success and error button shows the hover colour and the focus ring together; the other variants and states are unchanged; compiled CSS checked, not only the SCSS.

## Open Questions

- Does Figma define the focused plus hover state for the solid variants?
