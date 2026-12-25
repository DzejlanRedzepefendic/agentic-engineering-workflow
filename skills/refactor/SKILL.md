---
name: refactor
description: Use when working Python code needs to become simpler, clearer or less duplicated without changing what it does.
argument-hint: "[files or diff, default: current branch]"
---

# Refactor without changing behavior

Scope: $ARGUMENTS

With no scope given, use the files changed on this branch: `git diff --name-only $(git merge-base origin/HEAD HEAD)`.

## 1. Get a green baseline

Run the tests and type checker that cover the scope and save the results. Where the code has no tests, first write tests that record what it does today, odd cases included. Without a baseline you cannot tell a refactor from a rewrite.

## 2. Find what to change

Read the scope and its callers. Search the codebase for an existing helper before you keep or write one. Look for:

- the same rule written in two places
- nesting that early returns would flatten
- a function that does several jobs, or takes a flag that switches between them
- a `dict` passed through layers where a dataclass would name the fields
- a class with only `__init__` and one method, which is a function
- a wrapper, option or base class with a single user
- a manual loop that a comprehension, `sum`, `any`, `itertools` or `collections` expresses directly
- `try` blocks that cover more lines than can raise, and broad `except`
- comments that repeat the code. Keep those that explain why

Fewer lines is not the goal. Leave code alone when the shorter version is harder to read.

## 3. One change at a time

Make one change, run the tests, continue. Revert when a change breaks something you do not understand.

These count as behavior and stay the same: public signatures, exception types, log messages that alerts read, serialized field names, ordering, laziness (a list in place of a generator), and import side effects.

A bug you find goes in the report. Fixing it here would hide a behavior change inside a refactor.

## 4. Report

List each change with its reason, the bugs you found and left, and the test results before and after. The baseline tests pass unedited.
