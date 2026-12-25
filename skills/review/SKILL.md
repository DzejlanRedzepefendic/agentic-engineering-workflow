---
name: review
description: Use when asked to review Python code, a branch, a diff or a GitHub pull request for bugs, security problems and missing tests.
argument-hint: "[PR URL, branch or path, default: current branch]"
---

# Review Python changes

Target: $ARGUMENTS

The result is a short list of real problems. A wrong finding costs the author more than a missed nit, so every finding is verified before it is reported.

## 1. Get the diff

- Pull request: `gh pr view <url> --json title,body,baseRefName,headRefName,headRefOid,files` and `gh pr diff <url>`
- Branch: `git diff $(git merge-base origin/HEAD HEAD)`
- Path: the files themselves

For a pull request, read the files at the head commit. The local checkout may be on another branch. Then state in one sentence what the change is meant to do. The description is a claim to check, along with everything else.

## 2. Find problems

Up to about 200 changed lines, review it yourself in three passes. For a larger diff, start three `pyflow:python-reviewer` agents in one message and give each the target, the intent and one pass:

1. **Correctness**: wrong results, edge cases, error handling, async and concurrency
2. **Security and data**: untrusted input, secrets, permissions, queries, migrations, data loss
3. **Contracts and tests**: callers of changed code, compatibility, and tests that would stay green if the change were broken

Each pass uses its section of [references/checklist.md](references/checklist.md), in this skill's folder: `${CLAUDE_SKILL_DIR}/references/checklist.md`.

## 3. Verify each finding

Try to prove each finding wrong: read the callers, look for a check elsewhere, run a small script. With more than three findings, hand them to `pyflow:finding-verifier` agents, which have not seen your reasoning.

Keep a finding only if you can name the input or state that triggers it and the wrong result that follows. Drop anything that ruff or the type checker already reports, and matters of taste. Mark a problem that existed before the change as such.

## 4. Report

Most serious first:

    **[blocker | should fix | minor] <what is wrong>** `path/file.py:42`
    Triggered by: <input or state>
    Result: <what happens>
    Fix: <the smallest change>

End with a verdict (approve, or request changes), what you ran, and what you did not check. If nothing survived, say that and stop.

Post to GitHub only when the user asks for it.
