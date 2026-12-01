---
name: stencil-keyboardcontroller-prototype-spy-counts-all-components
description: jest.spyOn(KeyboardController.prototype, 'attach') counts every component's controller (bds-tab-group, bds-search-bar), so filter calls by target before asserting a count; the empty bds-emoji-picker state is the only place "attach never called" is clean
metadata:
  type: feedback
---

A prototype spy on `KeyboardController.prototype.attach`/`detach` sees every component that uses the controller in the page, not just the one under test. In `bds-emoji-picker` a tab switch showed +2 attach calls because `bds-tab-group` attaches too.

**Why:** found while writing the T28 re-attach specs (2026-11-30); an exact-count assertion failed on 5 vs 7 until the calls were filtered.

**How to apply:** filter `spy.mock.calls` by the target (`getAttribute('role') === 'grid'`) before comparing counts; take the baseline before mount, not at spy creation. A plain "never called" assertion only makes sense where no sibling component mounts (e.g. the picker's empty state, no tab group). Also: reverting only the component with `git diff > patch; git checkout -- file; ...; git apply patch` plus an md5 check is a clean proof-of-failure loop.
