"""Check what `claude plugin validate` does not: that the pieces of this plugin agree.

Usage: python scripts/validate_plugin.py [repo root]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
FENCED_CODE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
RELATIVE_LINK = re.compile(r"\]\((?!https?://|mailto:|#)([^)#\s]+)")
HOOK_SCRIPT = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)")
MAX_DESCRIPTION = 500
MAX_SKILL_LINES = 120
WRITE_TOOLS = {"Edit", "Write", "NotebookEdit"}


def parse(path: Path) -> tuple[dict[str, str], str]:
    """Split a markdown file into its flat `key: value` frontmatter and its body."""
    match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    if not match:
        return {}, path.read_text(encoding="utf-8")
    pairs = (line.split(":", 1) for line in match[1].splitlines() if ":" in line)
    return {key.strip(): value.strip().strip("\"'") for key, value in pairs}, match[2]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def check_versions(root: Path) -> list[str]:
    plugin = load_json(root / ".claude-plugin/plugin.json")
    marketplace = load_json(root / ".claude-plugin/marketplace.json")
    entry = next((p for p in marketplace["plugins"] if p["name"] == plugin["name"]), None)
    if entry is None:
        return [f"marketplace.json has no entry named {plugin['name']}"]

    pyproject = re.search(
        r'^version = "(.+?)"', (root / "pyproject.toml").read_text(encoding="utf-8"), re.MULTILINE
    )
    changelog = re.search(
        r"^## \[(\d.*?)\]", (root / "CHANGELOG.md").read_text(encoding="utf-8"), re.MULTILINE
    )
    versions = {
        "marketplace.json": entry.get("version"),
        "pyproject.toml": pyproject and pyproject[1],
        "CHANGELOG.md": changelog and changelog[1],
    }
    return [
        f"{name} is at {version}, plugin.json is at {plugin['version']}"
        for name, version in versions.items()
        if version != plugin["version"]
    ]


def check_skills(root: Path) -> list[str]:
    problems: list[str] = []
    for folder in sorted(path for path in (root / "skills").iterdir() if path.is_dir()):
        skill = folder / "SKILL.md"
        if not skill.is_file():
            problems.append(f"skills/{folder.name} has no SKILL.md")
            continue
        meta, body = parse(skill)
        description = meta.get("description", "")
        if meta.get("name") != folder.name:
            problems.append(f"skills/{folder.name}: name is {meta.get('name')!r}")
        if not description.startswith("Use "):
            problems.append(f"skills/{folder.name}: description must say when to use it")
        if len(description) > MAX_DESCRIPTION:
            problems.append(f"skills/{folder.name}: description is over {MAX_DESCRIPTION} chars")
        if len(body.splitlines()) > MAX_SKILL_LINES:
            problems.append(f"skills/{folder.name}: over {MAX_SKILL_LINES} lines, split it")
    return problems


def check_agents(root: Path) -> list[str]:
    problems: list[str] = []
    for path in sorted((root / "agents").glob("*.md")):
        meta, _ = parse(path)
        tools = {tool.strip() for tool in meta.get("tools", "").split(",") if tool.strip()}
        if meta.get("name") != path.stem:
            problems.append(f"agents/{path.name}: name is {meta.get('name')!r}")
        if not meta.get("description"):
            problems.append(f"agents/{path.name}: no description")
        if not tools:
            problems.append(f"agents/{path.name}: list its tools, or it inherits all of them")
        if tools & WRITE_TOOLS:
            problems.append(f"agents/{path.name}: agents here report, they do not edit files")
    return problems


def check_references(root: Path) -> list[str]:
    """Every relative link, `/plugin:name` mention and hook script must exist."""
    plugin = load_json(root / ".claude-plugin/plugin.json")["name"]
    known = {path.parent.name for path in (root / "skills").glob("*/SKILL.md")}
    known |= {path.stem for path in (root / "agents").glob("*.md")}
    problems: list[str] = []

    documents = [*root.glob("*.md"), *(root / "skills").rglob("*.md"), *root.glob("agents/*.md")]
    for path in sorted(documents):
        text = path.read_text(encoding="utf-8")
        name = path.relative_to(root)
        problems += [
            f"{name}: broken link {link}"
            for link in RELATIVE_LINK.findall(FENCED_CODE.sub("", text))
            if not (path.parent / link).exists()
        ]
        problems += [
            f"{name}: {plugin}:{mention} does not exist"
            for mention in sorted(set(re.findall(rf"\b{plugin}:([a-z][a-z-]*)", text)) - known)
        ]

    readme = (root / "README.md").read_text(encoding="utf-8")
    problems += [f"README.md does not list {name}" for name in sorted(known) if name not in readme]

    hooks = (root / "hooks/hooks.json").read_text(encoding="utf-8")
    problems += [
        f"hooks.json runs {script}, which does not exist"
        for script in HOOK_SCRIPT.findall(hooks)
        if not (root / script).is_file()
    ]
    return problems


def validate(root: Path) -> list[str]:
    return [
        *check_versions(root),
        *check_skills(root),
        *check_agents(root),
        *check_references(root),
    ]


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    problems = validate(root)
    for problem in problems:
        print(f"- {problem}")
    print(f"{len(problems)} problem(s) found" if problems else "Plugin is consistent")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
