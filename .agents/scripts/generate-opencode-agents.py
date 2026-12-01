#!/usr/bin/env python3
"""Generate OpenCode agent files from the canonical Claude Code agents.

The canonical sources in ``.agents/agents/`` carry Claude Code frontmatter
(``tools`` as a comma string, ``Agent(...)`` delegation syntax, named colours,
``memory``, ``hooks``). OpenCode validates agent frontmatter strictly and reads
the native V2 shape, so this script derives a V2 frontmatter block while
keeping the prose body byte-identical.

Frontmatter is converted all at once: V2 reads a file as V2 as soon as it sees
``permissions``, and then silently ignores V1 keys such as ``tools``.
"""

import re
import shutil
import sys
from pathlib import Path

import yaml

FRONTMATTER_RE = re.compile(r"\A---\n(.*?\n)---\n(.*)\Z", re.DOTALL)
AGENT_CALL_RE = re.compile(r"Agent\(([^)]*)\)")

OUT_DIR = Path(".opencode") / "agents"
LEGACY_OUT_DIR = Path(".opencode") / "agent"

DEFAULT_PROVIDER = "github-copilot"

MODEL_ALIASES = {
    "haiku": "claude-haiku-5.5",
    "sonnet": "claude-sonnet-5.5",
    "opus": "claude-opus-5.5",
}

EFFORT_VARIANTS = {"low", "medium", "high"}

MEMORY_FALLBACK_NOTE = (
    "\n---\n\n"
    "**OpenCode memory note:** Claude Code auto-injects this agent's scoped "
    "memory (`.claude/agent-memory/<name>/MEMORY.md`) every invocation; "
    "OpenCode has no equivalent. Read and update the relevant topic files "
    "under `.agents/memory/` manually — see "
    "`.agents/memory/opencode-agent-memory-fallback.md`.\n"
)


def split_frontmatter(text: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("file has no parseable frontmatter block")
    frontmatter = yaml.safe_load(match.group(1)) or {}
    body = match.group(2)
    return frontmatter, body


def resolve_model(src: Path, frontmatter: dict) -> str:
    alias = frontmatter.get("model")
    if not alias:
        return ""

    model = MODEL_ALIASES.get(alias)
    if model is None:
        raise ValueError(
            f"{src.name}: unknown model alias {alias!r}; "
            f"expected one of {sorted(MODEL_ALIASES)}"
        )

    reference = f"{DEFAULT_PROVIDER}/{model}"
    effort = frontmatter.get("effort")
    if effort in EFFORT_VARIANTS:
        return f"{reference}#{effort}"
    return reference


def build_permissions(tools_line: str) -> list[dict]:
    permissions: list[dict] = []
    agent_match = AGENT_CALL_RE.search(tools_line)

    if agent_match:
        permissions.append(
            {"action": "subagent", "resource": "*", "effect": "deny"}
        )
        names = [n.strip() for n in agent_match.group(1).split(",") if n.strip()]
        for name in names:
            permissions.append(
                {"action": "subagent", "resource": name, "effect": "allow"}
            )

    plain_tools = AGENT_CALL_RE.sub("", tools_line)
    tools = [t.strip() for t in plain_tools.split(",") if t.strip()]
    if tools and "Bash" not in tools:
        permissions.append({"action": "shell", "resource": "*", "effect": "deny"})

    return permissions


def build_opencode_frontmatter(src: Path, frontmatter: dict) -> dict:
    description = frontmatter.get("description")
    if not description:
        raise ValueError(f"{src.name}: frontmatter is missing 'description'")

    tools_line = str(frontmatter.get("tools", ""))
    out: dict = {
        "description": description,
        "mode": "primary" if AGENT_CALL_RE.search(tools_line) else "subagent",
    }

    model = resolve_model(src, frontmatter)
    if model:
        out["model"] = model

    permissions = build_permissions(tools_line)
    if permissions:
        out["permissions"] = permissions

    return out


def generate(src: Path, out_dir: Path) -> Path:
    frontmatter, body = split_frontmatter(src.read_text())
    opencode_frontmatter = build_opencode_frontmatter(src, frontmatter)

    rendered = yaml.safe_dump(
        opencode_frontmatter,
        sort_keys=False,
        default_flow_style=False,
        allow_unicode=True,
        width=1000,
    )
    out_path = out_dir / src.name
    out_path.write_text(f"---\n{rendered}---\n{body}{MEMORY_FALLBACK_NOTE}")
    return out_path


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    src_dir = root / ".agents" / "agents"
    out_dir = root / OUT_DIR

    if not src_dir.is_dir():
        print(f"    error:    no canonical agents at {src_dir}", file=sys.stderr)
        return 1

    legacy_dir = root / LEGACY_OUT_DIR
    if legacy_dir.is_dir():
        shutil.rmtree(legacy_dir)
        print(f"    removed:  {LEGACY_OUT_DIR}/ (legacy directory, still discovered by OpenCode)")

    out_dir.mkdir(parents=True, exist_ok=True)

    generated = []
    for src in sorted(src_dir.glob("*.md")):
        try:
            out_path = generate(src, out_dir)
        except ValueError as error:
            print(f"    error:    {error}", file=sys.stderr)
            return 1
        generated.append(out_path.name)

    for existing in out_dir.glob("*.md"):
        if existing.name not in generated:
            existing.unlink()
            print(f"    removed:  {existing.name} (no matching source)")

    for name in generated:
        print(f"    generated: {name}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
