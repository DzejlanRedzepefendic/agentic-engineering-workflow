---
name: plan
description: Use when a change to a Python codebase spans several modules or has no obvious approach, or when the user asks for a plan before code.
argument-hint: <what should change>
---

# Plan a change

Goal: $ARGUMENTS

Planning is read-only. The plan is finished when another engineer could carry it out without asking you anything.

## 1. Pin down done

Write one sentence that names an observable result: a request that returns something new, a test that goes green, a number that moves. If the request supports two different results, ask which one before reading further.

## 2. Read the code

Find these, and note the `path:line` of each:

- the entry point (route, CLI command, task, public function) and the call path to the code that changes
- the closest existing feature, because the new code should look like it
- every caller of a signature or model you expect to change
- the tests that cover this path today
- the toolchain: package manager (which lockfile exists), `requires-python`, linter, type checker, and the commands CI runs

When this covers more than two separate areas, send one read-only `Explore` agent per area, in a single message. Open the files they cite yourself before you rely on them.

## 3. Attack the approach

List what would make the plan wrong, then check each item by running or reading something. Usual suspects in Python:

- data already in the database that breaks the new constraint or type
- a sync call that lands inside `async def` and blocks the event loop
- an import that creates a cycle
- a dependency that does not support the project's lowest Python version
- a public function whose callers live in another repo

## 4. Write the plan

Use this shape:

    # <Goal in one line>

    Done when: <observable result>
    Copying the pattern from: <path:line>

    1. <Change> in <files>
       Check: <command, and what it should print>
       Needs: <step numbers, or nothing>

    Risks: <what you checked, and what you found>
    Not doing: <what a reader might expect, and why it is out>
    Questions: <only those whose answer changes a step>

Each step is one commit that leaves the tests green. A step you cannot write a check for is still too vague, so split it or go back to step 2.

Show the plan and wait for approval. If steps need nothing from each other and touch different files, say that they can run through `/pyflow:parallel`.
