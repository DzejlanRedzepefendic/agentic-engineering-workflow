# agentic-engineering-workflow

A Claude Code plugin named `pyflow`, and the marketplace that serves it. Skills and agents are markdown. Hooks and scripts are Python with no dependencies.

## Commands

    uv sync
    uv run ruff check && uv run ruff format --check
    uv run pyright
    uv run pytest
    uv run python scripts/validate_plugin.py    # names, links, versions, README lists
    claude plugin validate .     
    claude --plugin-dir .                       # try local changes in a session

Run all of them except the last before saying that work is done.

## Rules

- `hooks/` must run on Python 3.9 with only the standard library. macOS still ships 3.9 as `python3`, and a hook that crashes there fails in silence.
- A hook that cannot read its input exits 0 and prints nothing. A broken guard must not block every command.
- A skill description says when to use the skill. Claude reads all descriptions in every session, so each word there costs tokens every time.
- Write a skill line only if Claude would get it wrong without it. State the action first, then the reason.
- Agents report and the main session edits. This keeps one owner for every change, and `validate_plugin.py` enforces it.
- A new skill or agent needs a row in `README.md`.
- A release bumps the version in `plugin.json`, `marketplace.json`, `pyproject.toml` and `CHANGELOG.md` together.

## Evals

`evals/` holds small repos with planted problems. They call a model and cost money, so run them when a skill's behavior changes, not in CI. See `evals/README.md`.
