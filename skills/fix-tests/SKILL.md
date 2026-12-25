---
name: fix-tests
description: Use when pytest tests fail, are flaky, or pass alone but fail in the full suite, locally or in CI.
argument-hint: "[test path or CI link]"
---

# Fix failing tests

Failure: $ARGUMENTS

## 1. See it fail

Run the failing test alone:

    pytest path/to/test_file.py::test_name -vv --tb=short

If the suite is large, send the `pyflow:test-runner` agent to run it and return only the failures. Write down how many tests were collected, passed, failed and skipped.

## 2. Name the kind of failure

| What you see | Kind | Next step |
| --- | --- | --- |
| Fails alone, and the assertion describes what users should get | the code is wrong | fix the code |
| Fails alone, and the behavior changed on purpose | the test is outdated | find the commit or request that changed it, then update the test |
| Passes alone, fails in the suite | shared state | step 3 |
| Fails some of the time | flaky | step 3 |
| Fails only in CI | environment | compare Python version, OS, time zone, locale, environment variables and installed versions |

If you cannot tell whether the code or the test is wrong, ask. Guessing here turns a bug into documented behavior.

## 3. Find shared state

Run the test after half of the tests that come before it, then halve again until one other test is left. That pair is your reproduction. Then look for:

- a module-level cache, a singleton or `functools.lru_cache`
- a mutable default argument or class attribute
- `os.environ`, `os.chdir` or `sys.path` changed without `monkeypatch`
- a fixture with `scope="module"` or `"session"` that returns something mutable
- the real clock, a real port, unsorted `set` or `os.listdir` order
- an asyncio task that outlives its test

For a flaky test, loop it until it fails, and use the same loop to prove the fix:

    for i in $(seq 50); do pytest path::test_name -q || break; done

## 4. Fix and prove

Fix the cause. The assertion keeps its strength: a loosened comparison, a retry, a longer sleep or a `skip` hides the failure and needs the user's agreement.

Then run the full suite. It must collect at least as many tests as in step 1. Report the cause in one sentence, the fix, and both summary lines.
