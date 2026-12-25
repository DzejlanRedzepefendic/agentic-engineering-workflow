---
name: commit
description: Use when asked to commit changes, split a messy working tree into commits, or write a commit message.
argument-hint: "[scope or message hint]"
---

# Commit

Hint: $ARGUMENTS

1. Look at `git status --short`, `git diff HEAD` and `git log --oneline -10`. Follow the style of the log. If it has none, use Conventional Commits: `type(scope): summary`, with `feat`, `fix`, `refactor`, `test`, `docs`, `perf`, `build`, `ci` or `chore`.
2. Group the changes by purpose. Each commit is one idea and leaves the tests green. A refactor and a behavior change are two commits. A dependency change includes its lockfile.
3. Stage by path. For part of a file, write the hunks to a patch and use `git apply --cached`, because `git add -p` needs a terminal. Read `git diff --cached` before each commit.
4. Write the message:
   - Subject: imperative, up to 72 characters, says what changes for the reader. `fix(billing): charge once when the webhook is retried`.
   - Body, when the reason is not obvious: why the change was needed, and what you decided against. The diff already shows what changed.
5. Finish with `git status --short` and list the commits you made, plus anything left uncommitted.

On the default branch, create a branch first unless the user or the project commits there directly. If a commit hook fails, fix the cause, stage the fix and commit again. Push only when asked.
