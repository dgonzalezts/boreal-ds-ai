# OpenCode V2 Agent Frontmatter Has No V1 Fallback Path

## The Shape Change

OpenCode V1 agent frontmatter (`permission`, `tools`, `maxSteps`) is deprecated. V2 reads a file in exactly one format, decided by a single rule: if the file contains any of `permissions`, `request`, `system`, or `disabled`, it is read as **V2**, and every V1 key in it is then **ignored with a warning in the log** — not merged, not translated.

Consequences that cost time if you do not know them:

- Adding a V2 `model` or `permissions` block to an existing file that still sets `tools:` silently disables the tool restriction. A partial conversion is worse than no conversion, because nothing errors.
- Action names changed with the shape: `bash` → `shell`, `task` → `subagent`, `write`/`patch` → `edit`.
- `permissions` is an **ordered list where the last matching rule wins**, so a deny-all must come first: `[{action: subagent, resource: "*", effect: deny}, {action: subagent, resource: named, effect: allow}]`.

## Directory Names Are Plural

Preferred V2 locations are `.opencode/agents/` and `.opencode/commands/`. The singular `agent/`, `mode/`, `modes/`, `command/` directories are **still discovered**, which means renaming without deleting leaves two copies of every agent loaded under the same ID. `generate-opencode-agents.py` and `sync-symlinks.sh` therefore delete the legacy directories explicitly rather than just writing the new ones.

Files under V1 `mode/` or `modes/` are primary agents; moving one to `agents/` requires adding `mode: primary` explicitly.

## Model Selectors Are Provider-Scoped, and Variants Fail Loudly

`model` is `provider/model` with an optional `#variant`. Two traps:

1. **A model only resolves if its provider is available in the current project.** On this machine `opencode models` lists only `opencode/`, `opencode-go/`, `github-copilot/`, `google/`, and `ollama/` — there is **no `anthropic/` provider**, so the `anthropic/claude-sonnet-5-5#high` examples throughout the official docs do not resolve here at all.
2. **An unknown variant is a hard model-resolution error, not a fallback.** Variant names come from the model's catalog metadata and are not documented or published for every model (models.dev reports `variants: null` for the Claude entries).

Verified live on opencode v2.4.3, 2026-12-01:

| Selector | Result |
| --- | --- |
| `github-copilot/claude-sonnet-5.5#high` | works |
| `github-copilot/claude-haiku-5.5#high` | works |
| `github-copilot/claude-haiku-5.5#medium` | works |
| `opencode/claude-sonnet-5-5#high` | **fails**: "Insufficient balance. This request is pay-as-you-go, billed to OpenCode Models credits." |

The `opencode/` (Console) provider fails for every model on this machine regardless of variant — the billing check happens after model resolution, so the variant itself was never disproven, but the provider is unusable. `generate-opencode-agents.py` keeps the provider in a single `DEFAULT_PROVIDER` constant for this reason.

`opencode-go/` carries `claude-haiku-5-5` but **no sonnet**, so it cannot host a uniform sonnet/haiku tiering.

## MCP Servers Moved Under `mcp.servers`

V1 `mcp.<id>` with `enabled: true` is normalized, but native V2 is `mcp.servers.<id>` with the inverse `disabled` flag. Confirmed working in this repo's `opencode.json` via `opencode mcp list` (v2.4.3): both `drawio` and `playwright` connect under the new shape. A local server shows `pending` for the first few seconds while the process starts — that is startup latency, not a config failure; re-run `opencode mcp list` before assuming the shape is wrong.

## Markdown `name` Overrides the Agent ID

A string `name` in a markdown agent's frontmatter replaces the path-derived ID. The canonical `.agents/agents/frontend-developer.md` carries `name: Frontend Developer`, which would produce an ID containing a space and break `@frontend-developer` references from the plan-execution rules. The generator deliberately omits `name` so the filename stays the ID; do not "restore" it for cosmetic fidelity.

## Source

AI scaffold V2 migration, 2026-12-01. Docs: `opencode.ai/docs/agents/`, `/docs/models/`, `/docs/migrate-v1/`.
