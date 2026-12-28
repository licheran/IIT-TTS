# IIT-TTS: conflict-free university timetables

[![CI](https://github.com/licheran/IIT-TTS/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/licheran/IIT-TTS/actions/workflows/ci.yml)

IIT-TTS builds a weekly timetable from a spreadsheet. You list the groups, teachers, rooms and modules, press **Start**, and a constraint solver decides who meets where and when, so that nothing is double-booked and your preferences are met as far as possible.

I built it around a real problem at my university, the Informatics Institute of Technology (IIT) in Sri Lanka, where lectures and tutorials for many degree programmes share the same teachers and rooms.

![A student group's weekly timetable in the web app, with the details of one tutorial open](docs/wiki/img/timetable.png)

**Status:** alpha. The engine, REST API, web app and command line all work. Next is [guided data entry](docs/plan/phase-28-guided-entry.md).

## Results

| Dataset | Sessions | Result |
|---|---|---|
| Real Level 6 timetable (30 groups, 57 teachers, 10 rooms) | 77 | Every hard rule met in about 0.1 s |
| Synthetic institute, solver also chooses groups and teachers | 2,892 | Solved in 76 s with 8 workers |

Timings are from the development machine and are recorded in the [progress log](docs/LOG.md).

## How it works

```mermaid
flowchart LR
  data[Excel, CSV or<br/>table editor] --> check[Validate and<br/>pre-flight checks]
  check --> solve[Solve<br/>OR-Tools CP-SAT]
  solve --> verify[Independent<br/>verifier]
  verify --> out[Weekly grids and<br/>HTML, Excel, CSV]
```

- **The solver is never trusted.** A separate verifier, which never uses solver code, re-checks every timetable against the rules.
- **Failures are explained.** When no timetable exists, the app names a minimal set of rules that conflict, instead of only saying "infeasible".
- **The core knows nothing about universities.** Teaching timetables and exam timetables are two presets on the same engine ([ADR-0001](docs/adr/0001-generic-core-with-presets.md)).
- **Spreadsheets stay first-class.** Data round-trips through Excel and CSV, and import errors point to the exact sheet, row and column.
- **Runs are repeatable.** Every solve is saved with its inputs, so you can compare, publish and re-run it.

## Documentation

| Doc | Contents |
|---|---|
| [Product](docs/spec/01-product.md) | Definition, primary use case, requirements, non-goals |
| [Domain model](docs/spec/02-domain-model.md) | Core concepts, data model, selectors, academic mapping |
| [Workbook format](docs/spec/03-workbook-format.md) | The Excel/CSV import/export contract |
| [Constraints](docs/spec/04-constraints.md) | The constraint catalogue and its exact semantics |
| [Solver](docs/spec/05-solver.md) | CP-SAT formulation, pre-flight, explanations |
| [Architecture](docs/spec/06-architecture.md) | Packages, API, tech stack, quality gates |
| [User wiki](docs/wiki/README.md) | Every tab and table of the app, how tags and constraints work, and what to do when something fails |
| [Command line](docs/cli.md) | Every `tts` command, option, output and exit code |
| [Tests on GitHub](docs/ci.md) | Which tests run when, and how to run the slow ones |
| [Roadmap](docs/plan/ROADMAP.md) | Build phases and acceptance criteria |
| [ADRs](docs/adr/README.md) | Architecture decisions |

## Tech stack

Python 3.12 · FastAPI · OR-Tools CP-SAT · SQLAlchemy/Alembic · PostgreSQL · openpyxl · React + TypeScript · TanStack Table/Query · Tailwind · Docker Compose.

## Getting started

You need Python 3.12 and [uv](https://docs.astral.sh/uv/). Everything below runs in `backend/`:

```bash
cd backend
uv sync                                    # install

# Turn the L6 FET export into a workbook, then solve it
uv run tts import-fet tests/fixtures/l6/fet-groups-export.html --out l6.local.xlsx
uv run tts preflight l6.local.xlsx         # quick checks, no solving
uv run tts solve l6.local.xlsx --out l6-solved.local.xlsx --time-limit 30
uv run tts validate l6-solved.local.xlsx   # check a workbook's Assignments
```

| Command | What it does |
|---|---|
| `tts import-fet` | Converts a FET HTML export into a workbook |
| `tts export` | Rewrites a workbook in canonical form, or converts Excel ↔ CSV |
| `tts preflight` | Finds what makes a timetable impossible, without solving |
| `tts solve` | Pre-flight, solve, verify, and write the timetable back |
| `tts validate` | Checks a workbook's assignments with the independent verifier |
| `tts clashes` | Finds clashes between the timetables of several workbooks |

The full reference, with every option and exit code, is in [`docs/cli.md`](docs/cli.md).

Git ignores files named `*.local.xlsx`, which keeps experiments out of commits.

See [`backend/README.md`](backend/README.md) for setup and how to run the tests.

The full stack runs with Docker:

```bash
docker compose up --build        # API on :8000, web app on :5173, PostgreSQL on :5432
bash scripts/smoke.sh            # import L6, solve it, fetch a grid and export it
```

Open http://localhost:5173, create a dataset, import a workbook (for example `backend/tests/fixtures/l6/l6.xlsx` or `backend/tests/fixtures/exams/exams.xlsx`), run pre-flight, press **Start** and open the timetable. The web app's own checks are `pnpm lint && pnpm typecheck && pnpm test && pnpm e2e` in `web/`.

## How it was built

I built this with [Claude Code](https://claude.com/claude-code), working from written specs, decision records and phase plans that are all in [`docs/`](docs). Commits name it as co-author. The repository is set up for the same workflow:

- [`CLAUDE.md`](CLAUDE.md) holds the project rules, commands and workflow. There are extra guides in `backend/` and `web/`.
- `/next-task` picks up the next open task from the current phase, `/check` runs every quality gate, and `/new-adr` drafts a decision record.
- Progress is tracked in [`docs/STATUS.md`](docs/STATUS.md) and in the phase checklists.
