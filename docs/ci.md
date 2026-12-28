# Tests on GitHub

GitHub Actions runs the tests, as set up in [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). There are two groups: quick checks that run all the time, and slow tests that run only when you ask.

| Group | What it checks | When it runs | Time |
|---|---|---|---|
| **Quick** (`backend` and `web` jobs) | Lint, types and every test except the slow ones | Every pull request, and every push to `main` | About 4 minutes |
| **Slow** (`scale` job) | The solver on large datasets, up to about 3,000 sessions | Push to a `test/` branch, or the Run button | About 5 minutes |

## When to run the slow tests

Run them after changing anything that affects how timetables are solved: `solver/`, `expand/`, the constraints in `core/`, or the OR-Tools version. The quick checks don't cover solving at full size, so a pull request can be green while the solver has become too slow.

## How to run them

**From a branch.** Push your current commit to a branch whose name starts with `test/`. Only the slow tests run.

```bash
git push origin HEAD:test/my-change
```

Delete the branch when you have the result:

```bash
git push origin --delete test/my-change
```

**From GitHub.** Go to **Actions** → **CI** → **Run workflow** and pick a branch.

**On your own computer.** This is slower on a machine with few cores.

```bash
cd backend
uv run pytest -m scale
```

## Working on a solver change

1. Work on a normal branch.
2. Push it to a `test/` branch and wait for the slow tests to pass.
3. Open a pull request into `main`, where the quick checks run.
4. Merge, then delete both branches.

Nothing forces step 2. A pull request doesn't show whether the slow tests were run, so link to the run in its description.

## Why not every night?

The slow tests used to run nightly. That repeated the same tests on unchanged code, and when one test was wrong it failed every night without anyone noticing. Running them on request ties each result to a change.
