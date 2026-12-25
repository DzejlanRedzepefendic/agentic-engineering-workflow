---
name: write-tests
description: Use when writing or changing pytest tests, or when building a Python feature or bug fix test-first.
argument-hint: <behavior, function or bug to cover>
---

# Write pytest tests

Target: $ARGUMENTS

Keep only tests that would fail if the behavior broke. Look at two existing test files first and follow their layout, fixtures and naming.

## Steps

1. **List the behaviors** as plain sentences, each with an input and an expected result. Cover the normal case, the boundary (empty, one, limit, limit + 1), and each way it can fail.
2. **Go red.** Write one test and run it. For new code it fails because the behavior is missing. For a bug it fails with the reported symptom. An `ImportError` or a fixture error is not red yet.
3. **Go green** with the smallest change, then take the next behavior.
4. **Prove tests written after the code.** Break the line under test (flip a comparison, return early), confirm the test fails, and restore the line.
5. **Run the whole suite** and compare the number of collected tests with the number before. New tests that were not collected look exactly like success.

## Rules

- Call the public function, endpoint or CLI. Tests tied to private helpers break on every refactor.
- Assert the exact value. `assert result` and `assert len(items) > 0` pass on wrong answers.
- For errors, use `pytest.raises(SomeError, match="...")` with only the failing call inside the block.
- Use `@pytest.mark.parametrize` when only data changes between cases. Write separate tests when the setup or the assertion changes.
- Use `tmp_path` for files, `monkeypatch` for environment variables, and `caplog` or `capsys` for output.
- Use a real object or a small fake for code you own. Mock at the edge: network, clock, payment provider.
- Patch where the name is looked up. If `orders.py` has `from mail import send`, patch `orders.send`. Patching `mail.send` changes nothing.
- Pass `autospec=True` to `patch`, so a call with wrong arguments fails like the real one.
- Control time and randomness by passing them in, and wait on a condition instead of `time.sleep`.
- An `async def` test needs a plugin (`pytest-asyncio` or `anyio`) that the project already configures. Without it the test never runs its body.
- Name the test after the behavior: `test_refund_is_rejected_after_30_days`.

Finish by reporting the behaviors covered, the ones left out and why, and the final pytest summary line.
