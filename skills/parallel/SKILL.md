---
name: parallel
description: Use when Python work splits into two or more tasks that touch different files and can run at the same time in separate agents, or when the user asks to parallelize or delegate work.
argument-hint: <the plan or the tasks>
---

# Run tasks in parallel

Work: $ARGUMENTS

Parallel agents pay off when tasks are independent. Keep the work in one session when tasks edit the same file, when one needs the other's result, or when several symptoms may share one root cause.

## 1. Divide by file

Write a table with a row per task: task, files it owns, files it may only read, the command that proves it. Every file has one owner. When two tasks need the same file, merge the tasks or do that file first yourself.

Shared files get one owner, usually you: `pyproject.toml`, the lockfile, `conftest.py`, package `__init__.py` files, database migrations.

## 2. Commit the contract first

Before anyone starts, write and commit what the tasks share: function signatures, `Protocol` classes, Pydantic models or dataclasses, exception types. Agents that agree on a real import cannot drift apart. Agents that agree on a paragraph will.

## 3. Isolate writers

Give each agent that edits files its own git worktree. Read-only agents can share the checkout.

A Python worktree needs its own environment. Run `uv sync` (or create a new `.venv`) inside it. An editable install in a shared environment points at the original checkout, so tests in the worktree pass or fail against the wrong code. Prove it once:

    python -c "import <package>; print(<package>.__file__)"

The path must be inside the worktree. Test databases, ports and temp folders also need a name per worktree.

## 4. Brief each agent

An agent knows only its brief. Include all six parts:

    Goal: <one observable result>
    Own: <files you may edit>
    Read first: <contract, the example to copy, project rules>
    Constraints: <what must stay the same>
    Done when: <command> prints <result>
    Report: files changed, the command you ran with its last lines, anything you were unsure about

Start independent agents in one message so they run at the same time.

## 5. Integrate one at a time

1. Read the full diff of each task. The report says what the agent meant to do, and the diff says what it did.
2. Merge one branch, run the full checks, then merge the next. A failure then has one suspect.
3. If two branches changed dependencies, take either lockfile and run `uv lock`. If two added Alembic migrations, `alembic heads` must print one head.
4. After the last merge, run `/pyflow:verify` on the combined result. Tasks that pass alone can still break each other.

Work is done when every row in the table is merged or explicitly dropped, and the worktrees are removed.
