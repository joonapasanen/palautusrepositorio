# Copilot instructions

## Project architecture

- This is a flat Python application in `src/`, not an installed package. Local modules import each other by module name; the runnable entry point is `src/index.py`.
- The example in `index.py` fetches the NHL player text file through `PlayerReader`, passes the reader to `Statistics` (which loads and retains the players), builds a query, and prints matching players.
- `PlayerReader` parses the semicolon-separated records into `Player` objects. `Player.points` derives points from goals and assists; `Statistics` provides searches, team filtering, ranking, and matcher filtering over its loaded players.
- Queries are composed from matcher objects in `matchers.py`. Each matcher implements `test(player)`. `QueryBuilder` returns a new builder for each chained condition, combines chained conditions with `And`, and uses `Or` for `one_of(...)`.

## Project-specific conventions

- Keep query predicates as matcher objects with the shared `test(player)` interface; the logical matchers short-circuit when their result is already determined.
- `HasAtLeast` and `HasFewerThan` read a `Player` attribute by name, so query attributes must exist on `Player` (including derived properties such as `points`).
- Preserve the current module-level import style when adding code under `src/`; execute the application from the project directory.
- The player reader maps the input fields at indexes 0, 1, 3, and 4 to name, team, goals, and assists, respectively.

## Commands

- Python version: 3.14 or newer (`.python-version` is `3.14`; `pyproject.toml` requires `>=3.14`).
- Run the example from this directory with `python src/index.py`. It fetches its data from the network.
- `pyproject.toml` defines no build or lint commands. Run the tests on Python 3.14 with `PYTHONPATH=src uv run --no-project --python 3.14 --with pytest python -m pytest -q`; append `tests/test_query_parser.py::test_parse_team_condition` to run a single test.
