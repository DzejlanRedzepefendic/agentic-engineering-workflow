from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import ruff_on_edit

HOOK = Path(ruff_on_edit.__file__)
RUFF_CONFIG = '[tool.ruff.lint]\nselect = ["E", "F", "I", "B"]\n'


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / "pyproject.toml").write_text(RUFF_CONFIG)
    return tmp_path


def test_formats_and_sorts_imports(project: Path) -> None:
    file = project / "app.py"
    file.write_text("import sys\nimport os\nprint( os.name,sys.path )\n")
    assert ruff_on_edit.lint(file) == []
    assert file.read_text() == "import os\nimport sys\n\nprint(os.name, sys.path)\n"


def test_keeps_an_import_that_is_not_used_yet(project: Path) -> None:
    file = project / "app.py"
    file.write_text("import json\n")
    assert ruff_on_edit.lint(file) == []
    assert file.read_text() == "import json\n"


def test_reports_what_ruff_cannot_fix(project: Path) -> None:
    file = project / "app.py"
    file.write_text("def add(item, items=[]):\n    return missing\n")
    problems = "\n".join(ruff_on_edit.lint(file))
    assert "B006" in problems
    assert "line 2: F821" in problems


def test_leaves_projects_without_ruff_config_alone(tmp_path: Path) -> None:
    file = tmp_path / "app.py"
    file.write_text("x=1\n")
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "app"\n')
    (tmp_path / ".git").mkdir()
    assert ruff_on_edit.lint(file) == []
    assert file.read_text() == "x=1\n"


def test_does_not_look_for_config_above_the_repo(project: Path) -> None:
    repo = project / "vendored"
    (repo / ".git").mkdir(parents=True)
    file = repo / "app.py"
    file.write_text("x=1\n")
    assert ruff_on_edit.find_ruff_project(file) is None


def test_respects_excluded_files(project: Path) -> None:
    (project / "pyproject.toml").write_text('[tool.ruff]\nextend-exclude = ["gen"]\n')
    file = project / "gen" / "client.py"
    file.parent.mkdir()
    file.write_text("x=1\n")
    assert ruff_on_edit.lint(file) == []
    assert file.read_text() == "x=1\n"


def test_ignores_other_file_types(project: Path) -> None:
    file = project / "notes.md"
    text = "```python\nx=1\n```\n"
    file.write_text(text)
    assert ruff_on_edit.lint(file) == []
    assert file.read_text() == text


def run_hook(stdin: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True, check=False
    )


def test_hook_prints_context_for_claude(project: Path) -> None:
    file = project / "app.py"
    file.write_text("print(missing)\n")
    result = run_hook(json.dumps({"tool_input": {"file_path": str(file)}}))
    output = json.loads(result.stdout)["hookSpecificOutput"]
    assert result.returncode == 0
    assert output["hookEventName"] == "PostToolUse"
    assert "F821" in output["additionalContext"]


@pytest.mark.parametrize("stdin", ["", "{}", '{"tool_input": {"file_path": "/no/such/file.py"}}'])
def test_hook_stays_silent_when_there_is_nothing_to_do(stdin: str) -> None:
    result = run_hook(stdin)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
