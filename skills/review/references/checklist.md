# Python review checklist

Use the section for your pass. These are places to look, not findings. Each one still needs a trigger and a wrong result.

## Correctness

- Mutable default arguments, and class attributes used as instance state
- `if value:` where `0`, `""` or an empty list is a valid value
- `except Exception` that hides the failure and returns a normal-looking result
- `raise NewError(...)` inside `except` without `from`, which loses the cause
- Generators and iterators read twice, or returned from inside a closed `with`
- Changing a list or dict while iterating over it
- Closures that capture a loop variable
- `datetime.now()` or `utcnow()` without a time zone, and day arithmetic across a clock change
- `float` for money, and `round()`, which rounds halves to even
- `zip()` over inputs of different lengths, without `strict=True` where the Python version has it
- Blocking calls inside `async def`: `requests`, `time.sleep`, file or database drivers
- `asyncio.create_task()` whose result nobody keeps, so the task can be garbage collected
- `asyncio.gather()` where one failure leaves the other tasks running
- Shared state across threads, and `fork` after threads or connections exist
- Files, sockets and sessions that are not closed when an error happens
- Retries around an operation that is not idempotent

## Security and data

- SQL built with f-strings, `%` or `.format()`
- `subprocess` with `shell=True`, `os.system`, `eval`, `exec`
- `pickle`, `yaml.load` without a safe loader, or `torch.load` on untrusted files
- Paths built from user input that can leave the intended folder, and archives extracted without checks
- Server-side requests to a URL the user controls
- An endpoint that checks who the user is, but not whether the record belongs to them
- Secrets or personal data in code, logs, error messages or test fixtures
- `verify=False`, `==` on tokens in place of `hmac.compare_digest`, `random` in place of `secrets`
- `assert` used for validation, which `python -O` removes
- Queries in a loop (N+1), missing limits, and a filter or sort on a column with no index
- Read, change, save without a lock or an atomic update
- Migrations that lock a large table, drop data, or break the version still running during a deploy
- An external call made before the database transaction commits

## Contracts and tests

- Callers of every changed signature, default value, return type and exception
- Renamed or removed fields in responses, events, queue messages and stored JSON
- Syntax or standard library features newer than `requires-python`
- New dependencies: needed, maintained, in the lockfile, in the right group
- New settings without a default, or missing from deployment
- A new branch or error path with no test
- Tests that patch the function they claim to test
- Tests that patch a name where it is defined and not where it is used
- `async def` tests that no plugin runs
- Assertions that hold for wrong answers
