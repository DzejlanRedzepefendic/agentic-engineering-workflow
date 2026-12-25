---
name: project-rules
description: Use when the user corrects an agent, when an agent repeats a mistake, or when a Python project has no CLAUDE.md or an outdated one.
argument-hint: "[the correction, or nothing to review the whole file]"
---

# Turn corrections into rules

Input: $ARGUMENTS

A correction given twice should have been written down the first time. Put it in the strongest place that can hold it:

1. **A check**: a ruff rule, a type, a test, a hook. It cannot be forgotten, so prefer it.
2. **`CLAUDE.md`**: a convention or a reason that applies to most tasks and that no tool can check.
3. **A skill**: a procedure with steps that only some tasks need.
4. **Nowhere**: a one-time preference, or anything a quick look at the code already shows.

## Write the rule

- Say what to do, then why: "Use `Decimal` for money. Float rounding once produced invoices that were off by a cent." The reason lets an agent handle cases the rule did not foresee.
- Name the exact command, path or function.
- One rule in one place. Update an existing rule before adding a second one beside it.

## Start or review the file

For a new file, begin with [templates/CLAUDE.md](templates/CLAUDE.md) (`${CLAUDE_SKILL_DIR}/templates/CLAUDE.md`), fill it from the repo, and run every command you write into it. Delete the sections that have nothing to say.

For an existing file, check each line: is it still true, would an agent get it wrong without it, does a tool enforce it already? Remove lines that fail. A file that agents read on every task should stay under about 100 lines.

Show the proposed change as a diff and let the user approve it. These lines steer every later session.
