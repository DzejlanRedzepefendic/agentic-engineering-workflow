---
name: verify
description: Use before saying that Python work is done, fixed or passing, and before a commit or pull request.
argument-hint: "[what to verify, default: current changes]"
---

# Verify before you claim

Claim: $ARGUMENTS

Every claim needs output from a command that ran after the last edit.

| Claim | Evidence |
| --- | --- |
| Tests pass | the full suite's summary line, with a collected count no lower than before |
| The bug is fixed | the original reproduction now works, and the new test fails without the fix |
| The feature works | you used it the way a user does: a request, a CLI call, a page |
| Checks pass | every command from the CI workflow, with exit code 0 |
| The refactor is safe | baseline tests pass unedited |
| The agent finished | its diff, which you read |

## Steps

1. **Read the diff**: `git status --short` and `git diff HEAD`. Look for debug output, commented-out code, files that do not belong, secrets, and tests that were weakened.
2. **Run what CI runs**, with the project's environment and versions.
3. **Check that the tests bite.** Undo the fix (`git stash push <source files>`), watch the new test fail, and restore it with `git stash pop`.
4. **Use the real thing** once, with one normal and one bad input. Passing tests with a broken import in the entry point happen often enough.
5. **Compare with the request**, line by line. Each part is done, or listed as not done.

## Report

    Done: <what works now>
    Checked: <command> → <result>
    Not checked: <what, and why>

"Not checked" is a normal part of the report. "Should work" is not: run it, or list it there. If something fails, report the failure with its output.
