from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import guard
import pytest

HOOK = Path(guard.__file__)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A git repo with `main` checked out."""
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)  # noqa: S607
    return tmp_path


def decide(command: str, cwd: Path) -> str | None:
    verdict = guard.check_line(command, str(cwd))
    return verdict.decision if verdict else None


@pytest.mark.parametrize(
    "command",
    [
        "git push --force origin main",
        "git push -f origin main",
        "git push -uf origin main",
        "git push --force-with-lease origin main",
        "git push origin +main",
        "git push origin +HEAD:refs/heads/main",
        "git push --force",
        "git push --force origin HEAD",
        "git push origin :main",
        "git push origin --delete master",
        "git push --mirror",
        "git -C . push --force origin main",
        "git -c user.name=x push --force origin main",
        "cd app && git push --force origin main",
        "git status # tidy\ngit push --force origin main",
        "GIT_TRACE=1 git push --force origin main",
        "bash -c 'git push --force origin main'",
        "/usr/bin/git push --force origin main",
        "git commit --no-verify -m 'x'",
        "git commit -nm 'x'",
        "git add .env",
        "git add src/app.py config/.env.production",
        "git add deploy/server.pem",
        "pip install --break-system-packages requests",
    ],
)
def test_denies(command: str, repo: Path) -> None:
    assert decide(command, repo) == "deny"


@pytest.mark.parametrize("command", ["git reset --hard HEAD~1", "git clean -fd", "git clean -xdf"])
def test_asks(command: str, repo: Path) -> None:
    assert decide(command, repo) == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main",
        "git push --force-with-lease origin feature/login",
        "git push --force origin feature/main-menu",
        "git push -u origin feature/login",
        "git commit -m 'never use git push --force origin main'",
        "git commit -m 'explain --no-verify'",
        "git commit --amend --no-edit",
        "git add .env.example src/app.py",
        "git reset --soft HEAD~1",
        "git clean -n",
        "echo git push --force origin main",
        "cat > notes.md <<'EOF'\ngit push --force origin main\nEOF",
        "# git push --force origin main",
        "uv add requests",
        "",
    ],
)
def test_lets_through(command: str, repo: Path) -> None:
    assert decide(command, repo) is None


def test_command_after_a_heredoc_is_still_checked(repo: Path) -> None:
    command = "cat > notes.md <<'EOF'\nhello\nEOF\ngit push --force origin main"
    assert decide(command, repo) == "deny"


def test_deny_wins_over_ask(repo: Path) -> None:
    assert decide("git reset --hard && git push --force origin main", repo) == "deny"


@pytest.mark.parametrize("command", ["git add -A", "git add --all", "git add .", "git add config"])
def test_finds_secrets_behind_a_broad_add(command: str, repo: Path) -> None:
    (repo / "config").mkdir()
    (repo / "config/.env").write_text("TOKEN=x")
    assert decide(command, repo) == "deny"


def test_broad_add_is_fine_when_the_secret_is_ignored(repo: Path) -> None:
    (repo / ".env").write_text("TOKEN=x")
    (repo / ".gitignore").write_text(".env\n")
    assert decide("git add -A", repo) is None


def test_bare_force_push_is_fine_on_a_feature_branch(repo: Path) -> None:
    subprocess.run(["git", "switch", "-qc", "feature/x"], cwd=repo, check=True)  # noqa: S607
    assert decide("git push --force", repo) is None


def test_reads_a_command_that_continues_on_the_next_line(repo: Path) -> None:
    subprocess.run(["git", "switch", "-qc", "feature/x"], cwd=repo, check=True)  # noqa: S607
    assert decide("git push --force \\\n  origin main", repo) == "deny"


def test_follows_git_into_another_folder(
    repo: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    (repo / ".env").write_text("TOKEN=x")
    elsewhere = tmp_path_factory.mktemp("elsewhere")
    assert decide(f"git -C {repo} add -A", elsewhere) == "deny"


def run_hook(stdin: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True, check=False
    )


def test_hook_prints_the_decision_claude_code_expects(repo: Path) -> None:
    event = {"tool_input": {"command": "git push -f origin main"}, "cwd": str(repo)}
    result = run_hook(json.dumps(event))
    output = json.loads(result.stdout)["hookSpecificOutput"]
    assert result.returncode == 0
    assert output["hookEventName"] == "PreToolUse"
    assert output["permissionDecision"] == "deny"
    assert "main" in output["permissionDecisionReason"]


@pytest.mark.parametrize(
    "stdin", ["", "not json", "{}", '{"tool_input": {"command": "echo \'unbalanced"}}']
)
def test_hook_stays_silent_on_input_it_cannot_read(stdin: str) -> None:
    result = run_hook(stdin)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
