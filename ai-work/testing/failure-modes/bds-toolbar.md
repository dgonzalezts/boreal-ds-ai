# Failure-Mode Catalog — bds-toolbar

Created 2026-12-02 with the roving-tabindex specs (EOA-21589 T32), audited cold against the uncommitted `bds-toolbar.tsx` (`isItemHidden`, `resolveItems`, `syncRovingTabindex`, `componentDidLoad`, `disconnectedCallback`), not against the plan's list. Only the behavior added by that change is catalogued; the pre-existing keyboard wiring is covered by the existing specs.

Spec files: `packages/boreal-web-components/src/components/layouts/bds-toolbar/bds-toolbar/__test__/bds-toolbar.{behavior,roving-tabindex}.spec.ts`. Paths below are relative to that `__test__` folder.

Summary: 9 rows, 9 `confirmed` (FM-TB-01 to FM-TB-09), 0 `pending-decision`. No source defect found.

Environment notes that shaped the specs:

- mock-doc has no `MutationObserver`; the roving-tabindex spec installs a stub class that captures the callback and exposes `observe` and `disconnect` mocks, and restores the original afterwards.
- `getComputedStyle` is stubbed per node through a `Map`, since mock-doc computes no inherited styles.
- `KeyboardController.prototype.setLinearNavigation` is replaced in both specs, matching the existing behavior spec, so the keyboard controller never touches tabindex or focus.

---

## Confirmed

### FM-TB-01 | Items hidden only by ancestors above the toolbar stay navigable

- **ID:** FM-TB-01
- **Category:** equivalence
- **Risk:** a toolbar inside a hidden-then-revealed container (closed drawer, collapsed section using `visibility:hidden`) loses every item, so no item gets `tabindex="0"` and the toolbar is unreachable once shown
- **Input that reveals it:** toolbar, its parent and the item all compute `visibility:hidden` (inheritance from above the toolbar)
- **Observed current behavior:** `bds-toolbar.tsx` `isItemHidden` walks up with a hidden node and stops at the toolbar when its parent is also hidden, returning `false`
- **Recommended contract:** visibility inherited from outside the toolbar never excludes an item; only hiding that starts at or below the toolbar does
- **Contract status:** confirmed (plan T32)
- **Why it matters:** the old filter returned an empty list and broke keyboard entry
- **Covered by:** `bds-toolbar.behavior.spec.ts::'keeps an item that is hidden only by inheritance from ancestors above the toolbar'`

### FM-TB-02 | Own or in-toolbar visibility:hidden excludes the item

- **ID:** FM-TB-02
- **Category:** equivalence
- **Risk:** a hidden item receives `tabindex="0"` and becomes an invisible tab stop
- **Input that reveals it:** the item with `visibility:hidden` and a visible parent; the item under a hidden wrapper inside the toolbar whose parent is visible; a nested hidden wrapper chain
- **Observed current behavior:** `isItemHidden` returns `true` as soon as a hidden node has a visible (or missing) parent
- **Recommended contract:** an item is excluded when its visibility is hidden and that hiding originates at or below the toolbar
- **Contract status:** confirmed (plan T32)
- **Why it matters:** hidden controls must not take part in the roving order
- **Covered by:** `bds-toolbar.behavior.spec.ts::'excludes an item with its own visibility:hidden when its parent is visible'`, `'excludes an item under a hidden wrapper inside the toolbar when the wrapper parent is visible'`, `'excludes an item inside a nested wrapper chain that is hidden below the toolbar'`

### FM-TB-03 | Explicit visibility:visible overrides a hidden wrapper

- **ID:** FM-TB-03
- **Category:** equivalence
- **Risk:** a deliberately revealed item inside a hidden wrapper is dropped from navigation
- **Input that reveals it:** hidden in-toolbar wrapper, item with `visibility:visible`
- **Observed current behavior:** the first loop iteration sees a visible item and exits the hidden-walk, returning `false` (not hidden)
- **Recommended contract:** computed `visibility:visible` on the item keeps it navigable
- **Contract status:** confirmed (plan T32)
- **Why it matters:** matches how browsers render and focus such an item
- **Covered by:** `bds-toolbar.behavior.spec.ts::'keeps an explicit visibility:visible item under a hidden wrapper inside the toolbar'`

### FM-TB-04 | display:none excludes below the toolbar, not on the toolbar

- **ID:** FM-TB-04
- **Category:** boundary
- **Risk:** display:none on a wrapper leaves a hidden tab stop; display:none on the toolbar emptying the list would leave no entry point once it is shown
- **Input that reveals it:** `display:none` on the item, on an in-toolbar ancestor, and on the toolbar itself
- **Observed current behavior:** the display walk stops at `this.el` (`node !== this.el`), so the toolbar's own display is never read
- **Recommended contract:** display:none on the item or any ancestor below the toolbar excludes it; display on the toolbar itself is ignored
- **Contract status:** confirmed (plan T32)
- **Why it matters:** keeps the existing display contract unchanged while the visibility rule evolves
- **Covered by:** `bds-toolbar.behavior.spec.ts::'should exclude items with display:none from the navigable items list'`, `'excludes an item inside an in-toolbar ancestor with display:none'`, `'does not let display:none on the toolbar itself affect the filter'`

### FM-TB-05 | One-shot init gives exactly one tab stop and never steals focus

- **ID:** FM-TB-05
- **Category:** race-timing
- **Risk:** zero tab stops makes the toolbar unreachable by Tab; several make Tab walk every item; calling `focus()` on load would pull focus from the page
- **Input that reveals it:** toolbar with several items, with a disabled first item, and with no items, loaded without interaction
- **Observed current behavior:** `componentDidLoad` calls `syncRovingTabindex` once, giving the first navigable item `0` and the others `-1`, returning early on an empty list; it never calls `focus`
- **Recommended contract:** after load exactly one navigable item has `tabindex="0"` (the first), the rest `-1`, non-navigable items are untouched, and focus is never moved
- **Contract status:** confirmed (plan T32)
- **Why it matters:** the roving-tabindex pattern requires a single tab stop from first paint
- **Covered by:** `bds-toolbar.roving-tabindex.spec.ts::'gives the first item tabindex 0 and the others -1 after load'`, `'leaves exactly one item reachable with tabindex 0'`, `'never moves focus while syncing'`, `'does not throw for an empty toolbar'`, `'skips items that are not navigable when choosing the first item'`

### FM-TB-06 | Re-sync keeps the current holder or falls back to the first item

- **ID:** FM-TB-06
- **Category:** race-timing
- **Risk:** appending items resets the user's position; removing, hiding or disabling the holder leaves zero tab stops; duplicate holders leave several
- **Input that reveals it:** items appended; holder removed, hidden, disabled; two items holding `0`; no navigable items left
- **Observed current behavior:** `syncRovingTabindex` picks the first item holding `0` (else the first item), writes `0` to it and `-1` to the others, and returns early without writes when no item remains
- **Recommended contract:** the current holder is preserved while it is navigable; otherwise the first navigable item takes over; duplicates collapse to the first holder; new items get `-1`
- **Contract status:** confirmed (plan T32)
- **Why it matters:** dynamic toolbars (overflow, async actions) must always keep one tab stop without jumping
- **Covered by:** `bds-toolbar.roving-tabindex.spec.ts` describe "re-sync": `'preserves the current tabindex 0 holder when items are appended'`, `'assigns tabindex -1 to newly appended items'`, `'falls back to the first item when the tabindex 0 holder is removed'`, `'... becomes hidden'`, `'... becomes disabled'`, `'leaves a single tabindex 0 when two items hold it'`, `'does nothing when no navigable item remains'`

### FM-TB-07 | Re-sync is idempotent and does not feed the observer

- **ID:** FM-TB-07
- **Category:** race-timing
- **Risk:** rewriting an unchanged attribute, or observing `tabindex`, would loop the observer forever or thrash style recalculation
- **Input that reveals it:** a second sync over already-correct items; an out-of-date single item; the observer options
- **Observed current behavior:** `setAttribute` only when `getAttribute('tabindex') !== value`; `OBSERVED_ATTRIBUTES` is `['disabled','hidden','aria-hidden']`
- **Recommended contract:** a sync writes only attributes whose value changes, and `tabindex` is never in the observed filter
- **Contract status:** confirmed (plan T32)
- **Why it matters:** the sync runs from the observer callback, so any self-triggering write is an infinite loop in a real browser
- **Covered by:** `bds-toolbar.roving-tabindex.spec.ts::'does not rewrite tabindex attributes that already hold the right value'`, `'rewrites only the attribute that is out of date'`, `'does not observe tabindex changes'`

### FM-TB-08 | Observer watches structure and state, and is released on disconnect

- **ID:** FM-TB-08
- **Category:** component-contract-bypass
- **Risk:** a missing observer leaves late-added or newly disabled items out of sync; a leaked one keeps running after removal
- **Input that reveals it:** observer construction after load; removal of the toolbar; keyboard controller replaced before removal
- **Observed current behavior:** `observe(el, { childList, subtree, attributes: true, attributeFilter })`; `disconnectedCallback` calls `_observer?.disconnect()`, nulls it, then `_keyboard.detach()`
- **Recommended contract:** one observer on the host with the documented options; both the observer and the keyboard controller are released on removal
- **Contract status:** confirmed (plan T32)
- **Why it matters:** avoids leaked observers on remounted toolbars
- **Covered by:** `bds-toolbar.roving-tabindex.spec.ts::'observes the toolbar for structural and state attribute changes'`, `'disconnects the observer when the toolbar is removed'`, `'detaches the keyboard controller as well as the observer on removal'`, `'does not throw on removal when the observer was never created'`; `bds-toolbar.behavior.spec.ts::'should call _keyboard.detach() when the component is removed from the DOM'`

### FM-TB-09 | Environments without MutationObserver still initialise

- **ID:** FM-TB-09
- **Category:** null-empty
- **Risk:** SSR or restricted runtimes would throw in `componentDidLoad`, breaking the whole toolbar
- **Input that reveals it:** `MutationObserver` undefined at load
- **Observed current behavior:** `typeof MutationObserver === 'undefined'` returns after the initial sync, so no observer is created
- **Recommended contract:** no throw; the initial roving tabindex is still applied; removal does not throw
- **Contract status:** confirmed (plan T32)
- **Why it matters:** the one-shot init must not depend on the observer
- **Covered by:** `bds-toolbar.roving-tabindex.spec.ts::'does not throw while loading'`, `'still performs the initial sync'`

### FM-TB-10 | Enter or Space on a focused non-item inside the toolbar must not click it

- **ID:** FM-TB-10
- **Category:** component-contract-bypass
- **Risk:** a `bds-dropdown` (or any popover list) inside a toolbar inserted its option twice in Firefox: the list clicks the option on Enter, then the toolbar's activation handler clicked `document.activeElement` too, and Firefox keeps focus on the list item until the popover hides a few milliseconds later; Chromium and WebKit had already moved focus away, so the second click was harmless there
- **Input that reveals it:** Enter or Space keydown bubbling to the toolbar while `document.activeElement` is a slotted `bds-list-menu-item`, an element inside a `bds-popover`/`bds-list-menu` in the toolbar, the toolbar host, the body, an element outside the toolbar, a disabled button, an item the toolbar resolves as hidden, or `null`
- **Observed current behavior:** `onActivate` calls `activateFocusedItem()` (`bds-toolbar.tsx:111-114`), which clicks `document.activeElement` only when `resolveItems()` includes it; `resolveItems` is re-evaluated on every activation
- **Recommended contract:** Enter and Space click the focused element only when it is one of the toolbar's own navigable items (visible, enabled `button`, `input`, `a[href]` or `[role="button"]`); any other focused element is left to its own handler; a null `activeElement` neither throws nor clicks; an item that becomes disabled is no longer activated
- **Contract status:** confirmed (plan T39)
- **Why it matters:** the Fields menu of `bds-text-editor` and any consumer dropdown inside a toolbar. Limit: the query is not scoped, so a `button` or `[role="button"]` rendered inside a nested popover still counts as an item and is clicked on Enter; this is current behavior and has no test
- **Covered by:** `bds-toolbar.behavior.spec.ts` describe "onActivate focus ownership": `'clicks the focused toolbar item exactly once'`, `'clicks a focused item nested inside a wrapper of the toolbar'`, `'clicks a focused role button item'`, `'does not click a focused list item slotted inside the toolbar'`, `'does not click a focused element inside a popover list menu of the toolbar'`, `'does not click the toolbar host when it holds focus'`, `'does not click the body when it holds focus'`, `'does not click a focused element outside the toolbar, even when it is a button'`, `'does not throw and clicks nothing when no element has focus'`, `'does not click a focused item that the toolbar resolves as hidden'`, `'does not click a focused disabled button'`, `'re-resolves the items on every activation'`; `bds-toolbar.activation.spec.ts` (real keyboard controller, focus pinned on the list option as Firefox does): `'clicks the item once'` for Enter and Space, `'lets the list activate the option exactly once'`, `'does not click the trigger button of the dropdown'`, `'still clicks the toolbar item that has focus afterwards'`, `'does not click the option from the toolbar'` (Space)
