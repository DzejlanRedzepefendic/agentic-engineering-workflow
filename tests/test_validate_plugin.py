from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import validate_plugin

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def copy(tmp_path: Path) -> Path:
    """A copy of this plugin that a test can break."""
    ignore = shutil.ignore_patterns(".git", ".venv", "__pycache__", "results", ".*_cache")
    return Path(shutil.copytree(ROOT, tmp_path / "plugin", ignore=ignore))


def test_this_plugin_is_consistent() -> None:
    assert validate_plugin.validate(ROOT) == []


def replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_reports_a_version_that_was_not_bumped(copy: Path) -> None:
    manifest = copy / ".claude-plugin/plugin.json"
    data = json.loads(manifest.read_text())
    manifest.write_text(json.dumps({**data, "version": "9.9.9"}))
    problems = validate_plugin.validate(copy)
    assert [problem.split()[0] for problem in problems] == [
        "marketplace.json",
        "pyproject.toml",
        "CHANGELOG.md",
    ]


def test_reports_a_renamed_skill_everywhere_it_is_mentioned(copy: Path) -> None:
    (copy / "skills/verify").rename(copy / "skills/prove")
    problems = "\n".join(validate_plugin.validate(copy))
    assert "skills/prove: name is 'verify'" in problems
    assert "pyflow:verify does not exist" in problems


def test_reports_a_skill_missing_from_the_readme(copy: Path) -> None:
    (copy / "skills/brand-new").mkdir()
    (copy / "skills/brand-new/SKILL.md").write_text(
        "---\nname: brand-new\ndescription: Use when testing.\n---\nBody\n"
    )
    assert validate_plugin.validate(copy) == ["README.md does not list brand-new"]


def test_reports_a_broken_link(copy: Path) -> None:
    replace(copy / "skills/review/SKILL.md", "references/checklist.md", "references/gone.md")
    problems = validate_plugin.validate(copy)
    assert problems
    assert all("broken link references/gone.md" in problem for problem in problems)


def test_reports_an_agent_that_can_edit(copy: Path) -> None:
    replace(copy / "agents/python-reviewer.md", "tools: Read", "tools: Edit, Read")
    assert "do not edit files" in validate_plugin.validate(copy)[0]


def test_reports_a_missing_hook_script(copy: Path) -> None:
    (copy / "hooks/guard.py").unlink()
    problems = validate_plugin.validate(copy)
    assert "hooks.json runs hooks/guard.py, which does not exist" in problems
