# Modern Web Patterns Digest

Curated, project-approved results from the `modern-web-guidance` skill. Every entry is already filtered against the documented Browser Support floor in `apps/boreal-docs/src/stories/welcome.mdx` (Chrome/Edge ≥ 79, Firefox ≥ 67, Safari ≥ 14), so an entry can be applied without re-running the CLI.

## How this file is used

- **`writing-plans`** runs the Modern Web Guidance Gate, then appends or refreshes an entry here for every guide it retrieves.
- **`@frontend-subagent`** reads this file first on ad-hoc work outside a plan, and runs the CLI only when the topic is missing (see its "Modern Web Guidance" section).

## Entry format

```markdown
### <topic, 2–5 words — the search query used>

- **Guide ID(s):** `<id>[, <id>]`
- **Retrieved:** YYYY-MM-DD (skill version `<--skill-version value>`)
- **Pattern:** one or two sentences — what to use.
- **Floor status:** Baseline widely available | needs fallback | exceeds floor
- **Fallback / decision:** the fallback to ship, or "surface to human — exceeds Browser Support floor".
- **Boreal notes:** token, mixin, `bds-*` or no-`any` adaptations; omit when none.
```

## Rules for entries

- Never store a pattern whose floor status is "exceeds floor" without a recorded human decision.
- Re-retrieve an entry older than 6 months, or whenever the skill is reinstalled with a newer version, before reusing it.
- Entries describe the platform pattern only. Component-specific wiring belongs in the plan.

## Entries

_None yet. The first plan that runs the gate adds them._
