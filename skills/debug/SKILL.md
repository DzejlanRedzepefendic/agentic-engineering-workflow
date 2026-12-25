---
name: debug
description: Use when Python code crashes, hangs, leaks memory, runs slowly or returns a wrong result and the cause is not known yet.
argument-hint: <symptom, traceback or steps>
---

# Debug to the root cause

Symptom: $ARGUMENTS

Change production code only after you can finish this sentence with evidence: "It fails because ___, and I know that because ___."

## 1. Reproduce

Get the symptom from one command that takes seconds. Reduce the input until removing anything more makes it disappear. If you cannot reproduce it, collect more facts (exact input, versions, time, logs around it) and say what is missing.

## 2. Read the whole traceback

Start at the last line, then go up to the first frame in project code. With "During handling of the above exception" or "direct cause", the first exception printed is the original one. A bare `except` or `except Exception: pass` nearby may be hiding the real error.

## 3. Test one explanation at a time

Write down up to three explanations. For each, name an observation that would prove it wrong, then make that observation. Compare with something that works: an earlier commit (`git bisect run <command>`), another input, another environment.

| Symptom | Tool |
| --- | --- |
| Wrong value | `breakpoint()`, or a log line at each step showing where the value first goes wrong |
| Hang or deadlock | `py-spy dump --pid <pid>`, or `python -X faulthandler` with `faulthandler.dump_traceback_later(10)` |
| Slow | `python -m cProfile -s cumtime`, or `py-spy record` on a live process. Count the database queries too |
| Memory growth | two `tracemalloc` snapshots and `compare_to` |
| Coroutine never awaited, stalled event loop | `PYTHONASYNCIODEBUG=1` |
| Slow startup | `python -X importtime` |
| Works in the shell, fails in the service | `sys.executable`, `sys.path`, working directory and environment of both |

Python traps worth a look: mutable default arguments, closures that capture a loop variable, generators read twice, naive and aware datetimes, float money, `is` used for values, and objects shared between threads or forked processes.

After three explanations proved wrong, stop and question an assumption. The code that runs may not be the code you are reading, so print `module.__file__`.

## 4. Fix the source

1. Write a test that fails with the symptom (`/pyflow:write-tests`).
2. Fix the place where the bad state is created. A guard where it crashes only moves the failure.
3. Watch the test go green, rerun the command from step 1, and run the full suite.
4. Search for the same pattern elsewhere and report the places you find.
5. Remove the logging and breakpoints you added.

Report the cause, the evidence, the fix, and the same pattern in other places.
