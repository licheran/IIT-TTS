# IIT-TTS backend (`tts`)

The scheduling engine: the domain-neutral core, the independent verifier, workbook import and export, and the OR-Tools CP-SAT solver, all driven by the `tts` command. Project rules are in [`CLAUDE.md`](CLAUDE.md). The specs are in [`../docs/spec/`](../docs/spec/).

## Setup

You need Python 3.12 and [uv](https://docs.astral.sh/uv/). Dependencies are pinned exactly in `pyproject.toml` and `uv.lock`.

```bash
uv sync
```

## The `tts` command

Run `uv run tts --help`, or `uv run tts <command> --help` for one command.

| Command | What it does | Exit codes |
|---|---|---|
| `tts import-fet <export.html> --out <file>` | Converts a FET "groups" HTML export into a workbook (`.xlsx` or `.zip`) or JSON. | 0 written · 1 unreadable export |
| `tts export <input> --out <file>` | Rewrites a workbook in canonical form, or converts between Excel and CSV. | 0 written · 1 the input has problems |
| `tts preflight <workbook>` | Finds what makes a timetable impossible, without solving. | 0 no errors · 1 unreadable · 4 errors |
| `tts solve <workbook> --out <file>` | Runs pre-flight, solves, verifies and writes the timetable back. | 0 written · 1 unreadable, or an unsupported hard constraint · 2 infeasible or timed out · 3 verifier rejected the result · 4 pre-flight error |
| `tts validate <workbook>` | Checks a workbook's `Assignments` with the independent verifier. | 0 valid · 1 unreadable or no assignments · 3 hard violation |
| `tts clashes <workbook> <workbook> ...` | Finds clashes between the timetables of several workbooks. | 0 no clash · 1 unreadable or no assignments · 3 at least one clash |

Every command exits with 2 on a usage error, such as a missing input file or an unrecognised file extension. **[The command-line reference](../docs/cli.md)** has every argument, option, output line and exit code, with examples.

Workbooks are `.xlsx` files or `.zip` files of CSVs (the extension decides). Reading one is all or nothing: every problem is listed as `Sheet!R<row>C<col> [column]: message` and nothing is used. The layout is the contract in [spec 03](../docs/spec/03-workbook-format.md).

Example, using the L6 regression fixture:

```bash
uv run tts import-fet tests/fixtures/l6/fet-groups-export.html --out l6.local.xlsx
uv run tts solve l6.local.xlsx --out l6-solved.local.xlsx --time-limit 30
```

The generated workbooks contain real teacher codes. Git ignores files named `*.local.xlsx`; see the fixture's [README](tests/fixtures/l6/README.md#privacy).

## The API and the worker

The web app talks to a FastAPI service. It manages datasets and their tables, imports and exports workbooks, runs the pre-flight checks, and starts, compares and publishes runs. The endpoints are described in [spec 06](../docs/spec/06-architecture.md), and the running API has interactive documentation at `/docs`.

Solving takes too long for a web request, so the API only puts a run in a queue in the database. A separate worker process takes it from there: pre-flight, solve, verify, then save the result. Several workers can share the queue without ever taking the same run.

To run both on your own machine, start each in its own terminal, from this folder:

```bash
uv run uvicorn tts.api.main:app --port 8000
uv run python -m tts.worker.main
```

They share a SQLite file, `tts.db`, in this folder. To use another database, set `TT_DATABASE_URL` to the same address in both terminals.

Both create or update the database tables when they start. `docker compose up --build` in the repository root starts everything, with PostgreSQL and the web app.

## Layout

| Package | Contents |
|---|---|
| `tts.core` | Frozen Pydantic models, the hierarchy (the occupancy rule), the time grid, selectors, sheet definitions, the constraint catalogue, scoring, clashes between datasets and the verifier. Pure and domain-neutral. |
| `tts.solver` | Builds the CP-SAT model (`compile_model`), solves it and decodes the result. Splits large datasets into steps, and explains why a dataset has no timetable. |
| `tts.expand` | Turns the template rows of older workbooks (format version 1) into events, once, during import. Templates are otherwise retired. |
| `tts.preflight` | Quick checks that find an impossible dataset before solving. |
| `tts.io` | Workbook `.xlsx` and CSV `.zip` import and export, FET HTML import, and HTML timetables. |
| `tts.presets` | The two presets, `academic_weekly` and `exams`: resource types, sheets and labels, with no scheduling logic. |
| `tts.store` | The database: SQLAlchemy tables, Alembic migrations and the only code that reads and writes the data. |
| `tts.api` | The REST API. |
| `tts.worker` | Takes queued runs and solves them. |
| `tts.cli` | The `tts` command. |

Allowed imports between packages are listed in [`CLAUDE.md`](CLAUDE.md) and enforced by `tests/unit/test_architecture.py`. The same test checks that `core`, `solver`, `expand` and `preflight` contain no academic vocabulary.

## Checks

```bash
uv run ruff check . && uv run ruff format --check .
uv run mypy src                 # strict on tts.core
uv run pytest -m "not scale"    # fast suite: unit, property, integration, L6 fixture
uv run pytest -m scale          # slow scale tests (CI runs these on test/ branches)
uv run pytest -k l6             # only the L6 regression tests
```

When GitHub runs each group, and how to start the slow tests there: [`docs/ci.md`](../docs/ci.md).

Tests judge every solver result by the verifier's output, not by the solver's status.
