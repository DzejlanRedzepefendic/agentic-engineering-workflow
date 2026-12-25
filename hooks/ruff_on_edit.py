"""PostToolUse hook: format and lint the Python file that was just edited.

It runs only in projects that already configure ruff, and only reports what ruff could not
fix. Unused imports (F401) are left alone: agents often add the import in one edit and the
code that uses it in the next, and fixing in between deletes the import.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

MID_EDIT_RULES = {"F401"}
MAX_REPORTED = 20


def find_ruff_project(file: Path) -> Path | None:
    """Return the closest directory that configures ruff, without leaving the git repo."""
    for directory in file.parents:
        if (directory / "ruff.toml").is_file() or (directory / ".ruff.toml").is_file():
            return directory
        pyproject = directory / "pyproject.toml"
        if pyproject.is_file() and re.search(
            r"^\[tool\.ruff[\].]", pyproject.read_text(encoding="utf-8"), re.MULTILINE
        ):
            return directory
        if (directory / ".git").exists():
            return None
    return None


def find_ruff(project: Path) -> str | None:
    """Prefer the project's own ruff, so the hook and CI agree on the version."""
    for candidate in (project / ".venv/bin/ruff", project / ".venv/Scripts/ruff.exe"):
        if candidate.is_file():
            return str(candidate)
    return shutil.which("ruff")


def run_ruff(ruff: str, project: Path, *args: str) -> str:
    result = subprocess.run(
        [ruff, *args], cwd=project, capture_output=True, text=True, timeout=20, check=False
    )
    return result.stdout


def remaining_problems(report: str) -> list[str]:
    problems: list[dict[str, Any]] = json.loads(report or "[]")
    return [
        f"line {problem['location']['row']}: {problem['code'] or 'syntax'} {problem['message']}"
        for problem in problems
        if problem["code"] not in MID_EDIT_RULES
    ]


def lint(file: Path) -> list[str]:
    if file.suffix not in {".py", ".pyi"} or not file.is_file():
        return []
    project = find_ruff_project(file)
    ruff = find_ruff(project) if project else None
    if not project or not ruff:
        return []

    unfixable = ",".join(sorted(MID_EDIT_RULES))
    check = ["check", "--fix", "--unfixable", unfixable, "--force-exclude"]
    report = run_ruff(ruff, project, *check, "--output-format", "json", str(file))
    run_ruff(ruff, project, "format", "--force-exclude", str(file))
    return remaining_problems(report)


def main() -> int:
    try:
        event: dict[str, Any] = json.load(sys.stdin)
        file = Path(event["tool_input"]["file_path"]).resolve()
        problems = lint(file)
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError):
        return 0
    if problems:
        shown = "\n".join(problems[:MAX_REPORTED])
        output = {
            "hookEventName": "PostToolUse",
            "additionalContext": f"ruff found {len(problems)} problem(s) in {file.name}:\n{shown}",
        }
        print(json.dumps({"hookSpecificOutput": output}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
