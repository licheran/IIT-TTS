"""L6 written as configuration (format version 2) end to end (P21.6, P22): the workbook imports,
passes pre-flight, solves, verifies and exports through the CLI and the API, and a session edited
through the API survives the rebuild."""

import io
import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from make_config import build  # type: ignore[import-not-found]
from typer.testing import CliRunner

from tts.api.expansion import prepare_with_preset
from tts.api.main import create_app
from tts.cli import app
from tts.core.verifier import hard_violations, verify
from tts.io.workbook import import_xlsx
from tts.presets import derive_demands
from tts.store.db import make_engine, make_session_factory
from tts.store.repositories import DatasetRepo, RunRepo
from tts.worker.runner import Worker

HERE = Path(__file__).parent
WORKBOOK = HERE / "l6-config.xlsx"
runner = CliRunner()


def test_the_workbook_is_what_the_script_writes() -> None:
    outcome = import_xlsx(WORKBOOK)
    assert [e.format() for e in outcome.errors] == []
    assert outcome.data is not None and outcome.data.dataset == build()
    assert "assumptions" in outcome.data.meta


def test_the_session_table_derives_the_same_demands_as_the_inline_list_did() -> None:
    """P24.3 regression: `expected_demands.json` was dumped from the version of this workbook that
    kept each module's sessions in `Modules.sessions` (20 demands, 72 sessions)."""
    outcome = import_xlsx(WORKBOOK)
    assert outcome.data is not None
    made = derive_demands(outcome.data.dataset)
    derived = [json.loads(d.model_dump_json()) for d in made]
    expected = json.loads((HERE / "expected_demands.json").read_text(encoding="utf-8"))
    assert derived == expected
    assert sum(d.blocks * d.repeat for d in made) == 72


def test_the_workbook_holds_configuration_only() -> None:
    from openpyxl import load_workbook

    names = load_workbook(WORKBOOK).sheetnames
    assert "SessionTypes" in names and "Session" in names
    for retired in ("Templates", "Activities", "ActivityGroups", "ActivityTeachers", "Pins"):
        assert retired not in names


def test_the_cli_refuses_to_solve_a_configuration(tmp_path: Path) -> None:
    """A version 2 workbook cannot hold a timetable, so there is nothing `solve` could write."""
    solved = tmp_path / "solved.xlsx"
    result = runner.invoke(app, ["solve", str(WORKBOOK), "--out", str(solved)])
    assert result.exit_code == 1, result.output
    assert "web app" in result.output
    assert not solved.exists()


@pytest.fixture
def api(tmp_path: Path) -> Iterator[tuple[TestClient, object]]:
    url = f"sqlite:///{tmp_path / 'l6.db'}"
    with TestClient(create_app(url)) as client:
        yield client, url


def test_the_api_solves_the_configuration_and_keeps_an_edit_through_a_rebuild(
    api: tuple[TestClient, str],
) -> None:
    client, url = api
    created = client.post("/datasets", json={"name": "L6", "preset": "academic_weekly"}).json()
    dataset_id = created["id"]
    files = {"file": ("l6-config.xlsx", WORKBOOK.read_bytes(), "application/octet-stream")}
    assert client.post(f"/datasets/{dataset_id}/import", files=files).json()["ok"]
    assert client.post(f"/datasets/{dataset_id}/preflight").json()["has_errors"] is False
    planned = client.get(f"/datasets/{dataset_id}/sessions").json()
    sessions = sum(p["sessions"] for p in planned)
    assert sessions > 60

    factory = make_session_factory(make_engine(url))

    def solve() -> int:
        started = client.post(
            f"/datasets/{dataset_id}/runs",
            json={"num_workers": 2, "time_limit_s": 120, "mode": "feasible"},
        )
        assert started.status_code == 201, started.text
        assert Worker(factory, worker_id="w").run_once() is True
        run_id = int(started.json()["run_id"])
        assert client.get(f"/runs/{run_id}").json()["status"] == "succeeded"
        return run_id

    first = solve()
    table = client.get(f"/datasets/{dataset_id}/timetable").json()
    assert len(table["rows"]) == sessions and table["edits"] == 0
    target = next(r for r in table["rows"] if r["kind"] == "TUT")
    other_day = next(d for d in ("Mon", "Tue", "Wed", "Thu", "Fri") if d != target["day"])
    edited = client.put(
        f"/datasets/{dataset_id}/timetable/{target['code']}", json={"day": other_day}
    )
    assert edited.status_code == 200, edited.text
    assert edited.json()["edits"] == 1
    client.get(f"/datasets/{dataset_id}/timetable/check")  # judged at once; nothing stored

    second = solve()
    assert second != first
    kept = next(
        r
        for r in client.get(f"/datasets/{dataset_id}/timetable").json()["rows"]
        if r["code"] == target["code"]
    )
    assert kept["day"] == other_day and "day" in kept["edited"]
    with factory() as session:
        prepared = prepare_with_preset(DatasetRepo(session).load(dataset_id))
        result = RunRepo(session).result(second)
    assert hard_violations(verify(prepared, result)) == []

    exported = client.get(f"/datasets/{dataset_id}/export")
    assert exported.status_code == 200
    again = import_xlsx(io.BytesIO(exported.content))
    assert again.data is not None and again.data.dataset.kind == "configured"


def test_the_cli_preflight_sees_the_sessions_a_configuration_makes() -> None:
    """The command line derives the demands, as a run does, before it checks."""
    result = runner.invoke(app, ["preflight", str(WORKBOOK)])
    assert result.exit_code == 0, result.output
    assert "nothing_to_schedule" not in result.output
