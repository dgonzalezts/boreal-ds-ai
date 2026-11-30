---
name: tab-content-initial-active-needs-name-attribute
description: bds-tab-content decides its initial active state with an attribute selector on bds-tab[name][selected]; a wrapper component that sets bds-tab name via JSX props leaves the first panel display:none on first load
metadata:
  type: project
---

`bds-tab-content.componentWillLoad` sets `active` from `groupEl.querySelector('bds-tab[name="<tab>"][selected]')`. `bds-tab.name` is a plain `@Prop()` (not reflected), so a component that renders `<bds-tab name=...>` through Stencil JSX gets no `name` attribute and the initially selected panel stays `display:none` until the first `bdsTabSelect` (observed on bds-emoji-picker T6, 2026-11-24). Consequences: the panel is blank on first load and `setFocus()` onto an input inside it silently fails (element not focusable).

**How to apply:** when QA-ing any component that wraps `bds-tab-group` via JSX, check `getComputedStyle(panel).display` on first load before any tab click, and test `setFocus`/popover open from a cold state, not only after clicking a tab.

Related: `bds-search-bar` swallows Escape (stopPropagation + preventDefault) in its input, so an outer `bds-popover` does not close on Escape while focus is in an embedded search bar.

**Resolved (T24 re-run, 2026-11-24):** `bds-tab-content` now also reads the tabs' `name`/`selected` properties; cold-load, setFocus (ready, loading, error), Retry recovery and popover scenarios all pass in Chromium and WebKit. Static attribute markup in Storybook still works. Reusable scripts: `scratchpad/qa2/{a,bc,d,e,f,g,h}.js` (session-scoped). To test "data still loading" use `page.route` on the emoji data chunk (`build/p-*.js` containing "Smileys"/"Emoticonos"; hash changes per build) because a module already imported on the page is never re-fetched.

**Event-leak test gotcha:** a listener on the picker element itself still sees `bdsFocus`/`bdsBlur`/`bdsValidationChange` because Stencil's `@Listen` handler on the host calls `stopPropagation` (not `stopImmediatePropagation`); only listeners on ancestors/document/window are shielded.
