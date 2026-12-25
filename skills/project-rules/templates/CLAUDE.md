# <Project name>

<One sentence: what this service does, and for whom.>

## Commands

    uv sync                    # install
    uv run pytest -q           # all tests
    uv run pytest path::test   # one test
    uv run ruff check --fix    # lint
    uv run ruff format         # format
    uv run pyright             # types

Run tests, ruff and pyright before saying that work is done.

## Layout

- `src/<package>/api/`: HTTP layer. Parses input, calls a service, returns a response.
- `src/<package>/services/`: business rules. No HTTP and no SQL here.
- `src/<package>/db/`: queries and models.
- `tests/`: mirrors `src/`.

## Conventions

<Only what a tool does not check, each with its reason.>

- Raise an error from `<package>/errors.py`. The API layer maps those to status codes.
- Datetimes are timezone-aware UTC inside the code. Convert at the edge.
- New code follows `<path to the best example in this repo>`.

## Gotchas

<What has already cost someone an hour.>

- The tests need Postgres: `docker compose up -d db`.

## Ask first

- Changes to `pyproject.toml` dependencies, migrations, CI or public API.
