"""PreToolUse hook: stop the shell commands an agent should not run on its own.

This is a guardrail against honest mistakes, not a security boundary. Anything it cannot
parse goes through to Claude Code's normal permission prompt.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import Any, NamedTuple

PROTECTED_BRANCHES = {"main", "master", "production"}
SECRET_NAME = re.compile(
    r"^(\.env(\..+)?|.+\.(pem|key|p12|pfx)|id_(rsa|ed25519|ecdsa)|credentials\.json)$"
)
SAFE_NAME = re.compile(r"(example|sample|template)$")

SEPARATORS = set(";|&()\n")
WRAPPERS = {"sudo", "env", "command", "time", "nohup", "exec"}
SHELLS = {"bash", "sh", "zsh"}
ASSIGNMENT = re.compile(r"^\w+=")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?^\s*\2\s*$", re.DOTALL | re.MULTILINE)
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}


class Verdict(NamedTuple):
    decision: str
    reason: str


def split_commands(text: str) -> list[list[str]]:
    """Split a shell line into simple commands, each a list of words."""
    text = HEREDOC.sub(r"\3\n", text.replace("\\\n", " "))
    lexer = shlex.shlex(text, posix=True, punctuation_chars="".join(SEPARATORS) + "<>")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""

    commands: list[list[str]] = [[]]
    in_comment = False
    for token in lexer:
        if token and set(token) <= SEPARATORS:
            in_comment = in_comment and "\n" not in token
            commands.append([])
        elif token.startswith("#"):
            in_comment = True
        elif not in_comment:
            commands[-1].append(token)
    return [words for words in commands if words]


def unwrap(words: list[str]) -> list[str]:
    """Drop leading `sudo`, `env` and `NAME=value` words."""
    index = 0
    while index < len(words) and (words[index] in WRAPPERS or ASSIGNMENT.match(words[index])):
        index += 1
    return words[index:]


def has_short_flag(args: list[str], flag: str) -> bool:
    return any(re.match(rf"^-[a-zA-Z]*{flag}", arg) for arg in args)


def git_lines(cwd: str, *args: str) -> list[str]:
    try:
        result = subprocess.run(
            ["git", *args],  # noqa: S607 - git comes from the user's PATH by design
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    return result.stdout.splitlines() if result.returncode == 0 else []


def is_secret(path: str) -> bool:
    name = PurePosixPath(path).name
    return bool(SECRET_NAME.match(name)) and not SAFE_NAME.search(name)


def check_push(args: list[str], cwd: str) -> Verdict | None:
    positional = [arg for arg in args if not arg.startswith("-")]
    refspecs = positional[1:]
    forced = has_short_flag(args, "f") or any(arg.startswith("--force") for arg in args)
    deleting = "--delete" in args or has_short_flag(args, "d")

    if "--mirror" in args or (forced and "--all" in args):
        return Verdict("deny", "This push can overwrite every branch on the remote.")

    for refspec in refspecs or ["HEAD"]:
        source, _, destination = refspec.lstrip("+").rpartition(":")
        branch = destination.replace("refs/heads/", "", 1)
        if branch in {"HEAD", "@"}:
            branch = next(iter(git_lines(cwd, "branch", "--show-current")), "")
        removes = deleting or (":" in refspec and not source)
        if branch in PROTECTED_BRANCHES and (forced or refspec.startswith("+") or removes):
            return Verdict(
                "deny",
                f"This rewrites or deletes `{branch}` on the remote. Push a feature branch and "
                "open a pull request, or ask the user to run it themselves.",
            )
    return None


def check_add(args: list[str], cwd: str) -> Verdict | None:
    paths = [arg for arg in args if not arg.startswith("-")]
    adds_everything = "--all" in args or has_short_flag(args, "A")
    directories = [path for path in paths if (Path(cwd) / path).is_dir()]
    if adds_everything or directories:
        listing = ["ls-files", "--others", "--modified", "--exclude-standard", "--"]
        paths += git_lines(cwd, *listing, *directories)

    secrets = sorted({path for path in paths if is_secret(path)})
    if secrets:
        return Verdict(
            "deny",
            f"This stages files that usually hold secrets: {', '.join(secrets)}. "
            "Add them to .gitignore and stage the other files by path.",
        )
    return None


def check_git(args: list[str], cwd: str) -> Verdict | None:
    while args and args[0].startswith("-"):
        if args[0] == "-C" and len(args) > 1:
            cwd = str(Path(cwd) / args[1])
        args = args[2:] if args[0] in GIT_OPTIONS_WITH_VALUE else args[1:]
    if not args:
        return None

    subcommand, rest = args[0], args[1:]
    if subcommand == "push":
        return check_push(rest, cwd)
    if subcommand == "add":
        return check_add(rest, cwd)
    if subcommand == "commit" and ("--no-verify" in rest or has_short_flag(rest, "n")):
        return Verdict("deny", "Fix what the commit hook reports instead of skipping the hook.")
    if subcommand == "reset" and "--hard" in rest:
        return Verdict("ask", "`git reset --hard` throws away uncommitted work.")
    if subcommand == "clean" and ("--force" in rest or has_short_flag(rest, "f")):
        return Verdict("ask", "`git clean -f` deletes untracked files for good.")
    return None


def check_command(words: list[str], cwd: str) -> Verdict | None:
    words = unwrap(words)
    if not words:
        return None
    program, args = PurePosixPath(words[0]).name, words[1:]

    if program in SHELLS and "-c" in args[:-1]:
        return check_line(args[args.index("-c") + 1], cwd)
    if program == "git":
        return check_git(args, cwd)
    if "--break-system-packages" in args:
        return Verdict(
            "deny",
            "This changes the system Python. Use the project's virtual environment "
            "(`uv add`, `uv pip install`, or `.venv/bin/pip`).",
        )
    return None


def check_line(line: str, cwd: str) -> Verdict | None:
    """Return the strictest verdict for a shell line: deny, then ask, then nothing."""
    verdicts = [verdict for words in split_commands(line) if (verdict := check_command(words, cwd))]
    return min(verdicts, key=lambda verdict: verdict.decision != "deny", default=None)


def main() -> int:
    try:
        event: dict[str, Any] = json.load(sys.stdin)
        verdict = check_line(event["tool_input"]["command"], event.get("cwd") or ".")
    except (KeyError, TypeError, ValueError):
        return 0
    if verdict:
        output = {
            "hookEventName": "PreToolUse",
            "permissionDecision": verdict.decision,
            "permissionDecisionReason": verdict.reason,
        }
        print(json.dumps({"hookSpecificOutput": output}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
