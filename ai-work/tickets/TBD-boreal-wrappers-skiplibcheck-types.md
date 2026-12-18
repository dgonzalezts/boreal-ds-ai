# TBD — boreal-react and boreal-vue: packed types fail with skipLibCheck false

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source:** EOA-22749, plan task T50 (found in T22 part 2, 2026-12-17); a packaging issue outside phase 2
**Suggested project:** EOA · packages: `boreal-react`, `boreal-vue` · type: Task

## Summary

The packed types of `boreal-react` and `boreal-vue` fail a compile with `skipLibCheck: false`.

## What is known

- An unresolved `@/` alias appears in the packed types.
- `vue-router` is unresolved in the Vue types.
- Seen by compiling a consumer against the packs from `dev:pack:react` and `dev:pack:vue`.

## Scope

**In:**
- Find where the alias and the `vue-router` import enter the generated types.
- Fix the output so a consumer compiles with `skipLibCheck: false`.

## Acceptance Criteria

- [ ] A consumer project compiles against both packs with `skipLibCheck: false`.
- [ ] No change to the runtime output.

## Open Questions

- Whether `vue-router` should be a peer dependency or the import removed from the types.
