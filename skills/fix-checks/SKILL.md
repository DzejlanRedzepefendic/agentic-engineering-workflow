---
name: fix-checks
description: Use when ruff, pyright, mypy, an import or a package install fails in a Python project, locally or in CI.
argument-hint: "[failing command or CI link]"
---

# Fix failing checks

Failure: $ARGUMENTS

## 1. Run what CI runs

Read the workflow file, `pyproject.toml`, `.pre-commit-config.yaml` and `Makefile` or `noxfile.py` for the exact commands and versions. Run them through the project's environment (`uv run`, `poetry run` or `.venv/bin/`). A different ruff or pyright version gives different errors.

Save the full error count before you change anything.

## 2. Fix causes, in this order

Imports, then types, then lint, then format. Early errors create later ones, so rerun after each group.

| Error | Look at first |
| --- | --- |
| `ModuleNotFoundError` for a dependency | `python -c "import sys; print(sys.executable)"`: often the wrong interpreter |
| `ModuleNotFoundError` for your own package | a `src/` layout that was never installed, or pytest run from another folder |
| `ImportError: partially initialized module` | an import cycle: move the shared piece to a lower module, or put a type-only import under `if TYPE_CHECKING:` |
| `AttributeError` on a standard library module | a local file with the same name, such as `random.py` or `types.py` |
| No matching distribution | `requires-python`, or no wheel for this platform and Python version |
| Type error on `None` | whether `None` can really arrive. If it can, handle it. If not, fix the type that says it can |
| Missing stubs | a `types-<package>` development dependency |
| Error on code nobody touched | a tool upgrade: compare the locked version with the one that ran |

A type error is a question about the code. Answer it before you silence it: each one is either a bug, a wrong annotation, or a limit of the checker.

For a real limit of the checker, suppress one line, one rule, with the reason: `# pyright: ignore[reportUnknownMemberType] - boto3 has no stubs`. Changes to the shared config, a `cast`, or `Any` need the user's agreement.

## 3. Prove it

Run every CI command again, plus the tests, because lint fixes can change behavior. Report the error count before and after, each suppression you added, and the bugs the checker found.
