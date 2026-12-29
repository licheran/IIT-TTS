"""The Alembic migration matches the models, and the published-run index holds."""

from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import inspect, select
from sqlalchemy.exc import IntegrityError

from tts.store.db import make_engine, make_session_factory, session_scope, upgrade
from tts.store.models import Base, DatasetRow, RunRow


@pytest.fixture
def engine(tmp_path: Path):
    url = f"sqlite:///{tmp_path / 't.db'}"
    upgrade(url)
    return make_engine(url)


def test_the_migration_creates_every_table_of_the_spec(engine) -> None:
    expected = {
        "dataset", "resource_type", "resource", "reference_type", "reference", "day", "period",
        "start_pattern", "availability", "event", "event_resource", "requirement", "constraint",
        "template", "pin", "run", "assignment", "assigned_resource", "created_event",
        "created_participant", "diagnostic",
    }  # fmt: skip
    assert expected <= set(inspect(engine).get_table_names())


def test_the_migration_and_the_models_agree(engine) -> None:
    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        assert compare_metadata(context, Base.metadata) == []


def test_a_dataset_can_have_only_one_published_run(engine) -> None:
    factory = make_session_factory(engine)
    with session_scope(factory) as session:
        session.add(DatasetRow(name="d", preset="p"))
        session.flush()
        dataset_id = session.scalars(select(DatasetRow.id)).one()
        session.add(RunRow(dataset_id=dataset_id, published=True))
        session.add(RunRow(dataset_id=dataset_id, published=False))
        session.add(RunRow(dataset_id=dataset_id, published=False))
    with pytest.raises(IntegrityError), session_scope(factory) as session:
        session.add(RunRow(dataset_id=dataset_id, published=True))


def test_the_templates_migration_expands_stored_templates_and_drops_them(tmp_path: Path) -> None:
    from datetime import time

    from sqlalchemy import text

    from tts.core.model import (
        Dataset,
        Day,
        Period,
        Reference,
        Resource,
        StartPattern,
        Template,
        TimeModel,
    )
    from tts.presets.academic_weekly import types
    from tts.store.repositories import DatasetRepo

    old = Dataset(
        preset="academic_weekly",
        resource_types=types.RESOURCE_TYPES,
        reference_types=types.REFERENCE_TYPES,
        resources=(
            Resource(code="PR1", type="Programme"),
            Resource(code="G1", type="StudentGroup", parent="PR1", capacity=30),
        ),
        references=(Reference(code="M1", type="Module"),),
        time=TimeModel(
            days=(Day(code="Mon", order=1),),
            periods=(Period(code="P1", start=time(8), end=time(9), order=1),),
            start_patterns=(StartPattern(code="1H", duration=1, start_periods=("P1",)),),
        ),
        templates=(
            Template(
                code="TP1", kind="LEC", mode="joint", reference="M1", targets="type:StudentGroup",
                duration=1, start_pattern="1H", sessions_per_week=2,
            ),
        ),
    )  # fmt: skip
    url = f"sqlite:///{tmp_path / 'old.db'}"
    upgrade(url, "0003")
    factory = make_session_factory(make_engine(url))
    with session_scope(factory) as session:
        dataset_id = DatasetRepo(session).create("old", "academic_weekly", old)
    upgrade(url)
    with session_scope(factory) as session:
        stored = DatasetRepo(session).load(dataset_id)
        assert stored.templates == ()
        assert [e.code for e in stored.events] == ["M1-LEC-01", "M1-LEC-02"]
        assert all(e.template is None for e in stored.events)
        assert session.execute(text("SELECT count(*) FROM template")).scalar_one() == 0


def test_the_session_migration_turns_the_inline_sessions_into_session_rows(tmp_path: Path) -> None:
    from datetime import time

    from tts.core.model import (
        AttributeDef,
        Dataset,
        Day,
        Period,
        Reference,
        ReferenceType,
        Resource,
        StartPattern,
        TimeModel,
    )
    from tts.presets.academic_weekly import types
    from tts.store.repositories import DatasetRepo

    old_module = ReferenceType(
        code="Module",
        name="Module",
        attribute_schema=(
            *types.REFERENCE_TYPES[0].attribute_schema,
            AttributeDef(name="sessions", kind="str"),
        ),
    )
    old_types = tuple(
        t for t in (old_module, *types.REFERENCE_TYPES[1:]) if t.code != types.SESSION
    )
    old = Dataset(
        preset="academic_weekly",
        resource_types=types.RESOURCE_TYPES,
        reference_types=old_types,
        resources=(
            Resource(code="L6", type="Level"),
            Resource(code="PR1", type="Programme", parent="L6"),
            Resource(code="G1", type="StudentGroup", parent="PR1", capacity=30),
        ),
        references=(
            Reference(
                code="LEC",
                type="SessionType",
                attributes=(("start_pattern", "1H"), ("room_type", "lab"), ("max_groups", 4)),
            ),
            Reference(code="TUT", type="SessionType", attributes=(("start_pattern", "1H"),)),
            Reference(
                code="M1",
                type="Module",
                attributes=(
                    ("level", "L6"),
                    ("sessions", "LEC(max_groups=2, delivery=online);TUT;LEC;NOPE(x)"),
                ),
            ),
            Reference(code="M2", type="Module", attributes=(("level", "L6"),)),
        ),
        time=TimeModel(
            days=(Day(code="Mon", order=1),),
            periods=(Period(code="P1", start=time(8), end=time(9), order=1),),
            start_patterns=(StartPattern(code="1H", duration=1, start_periods=("P1",)),),
        ),
    )
    url = f"sqlite:///{tmp_path / 'old.db'}"
    upgrade(url, "0004")
    factory = make_session_factory(make_engine(url))
    with session_scope(factory) as session:
        dataset_id = DatasetRepo(session).create("old", "academic_weekly", old)
    upgrade(url)
    with session_scope(factory) as session:
        stored = DatasetRepo(session).load(dataset_id)
    rows = {r.code: dict(r.attributes) for r in stored.references if r.type == "Session"}
    assert rows == {
        "M1-LEC": {"module": "M1", "session_type": "LEC", "delivery": "online", "max_groups": 2},
        "M1-TUT": {"module": "M1", "session_type": "TUT"},
    }
    assert "sessions" not in dict(next(r for r in stored.references if r.code == "M1").attributes)
    assert {t.code for t in stored.reference_types} >= {"Session", "Module", "SessionType"}
    module_type = next(t for t in stored.reference_types if t.code == "Module")
    assert "sessions" not in [a.name for a in module_type.attribute_schema]
    assert [i for i in stored.validate_invariants()] == []


def _old_hierarchy(*extra_constraints, edited_groups=("P1/G1",), extra_references=()):  # type: ignore[no-untyped-def]
    """A configured dataset as it was stored before 0006: Level above Programme above Group.
    M1 is taken by both programmes, M2 by P1 only; one tutorial of M1 has been edited."""
    from datetime import time

    from tts.core.model import (
        Availability,
        Constraint,
        Dataset,
        Day,
        Event,
        FixedRequirement,
        Period,
        Pin,
        Reference,
        Resource,
        StartPattern,
        TimeModel,
    )
    from tts.presets.academic_weekly import types

    def resource(code, type_, parent=None, **attrs):  # type: ignore[no-untyped-def]
        return Resource(code=code, type=type_, parent=parent, attributes=tuple(attrs.items()))

    def reference(code, type_, **attrs):  # type: ignore[no-untyped-def]
        return Reference(code=code, type=type_, attributes=tuple(attrs.items()))

    return Dataset(
        preset="academic_weekly",
        resource_types=types.RESOURCE_TYPES,
        reference_types=types.REFERENCE_TYPES,
        resources=(
            resource("U", "University"),
            resource("L6", "Level", "U"),
            resource("P1", "Programme", "L6"),
            resource("P2", "Programme", "L6"),
            resource("P1/G1", "StudentGroup", "P1", options="M3"),
            resource("P2/G1", "StudentGroup", "P2"),
            resource("T1", "Teacher", modules="M1;M2:TUT"),
        ),
        references=(
            reference("LEC", "SessionType", start_pattern="1H", room_type="lab"),
            reference("TUT", "SessionType", start_pattern="1H", room_type="lab"),
            reference("M1", "Module", level="L6"),
            reference("M2", "Module", level="L6", programmes="P1"),
            reference("M3", "Module", level="L6", programmes="P1", optional=True),
            reference("M1-TUT", "Session", module="M1", session_type="TUT", max_groups=1),
            reference("M2-TUT", "Session", module="M2", session_type="TUT"),
            *extra_references,
        ),
        time=TimeModel(
            days=(Day(code="Mon", order=1),),
            periods=(Period(code="P1", start=time(8), end=time(9), order=1),),
            start_patterns=(StartPattern(code="1H", duration=1, start_periods=("P1",)),),
        ),
        availability=(Availability(resource="L6", day="Mon", period="P1", status="avoid"),),
        constraints=extra_constraints
        or (Constraint(code="C1", type="max_per_day", scope="ref:M1", params={"max": 1}),),
        events=(
            Event(
                code="M1-TUT-01", kind="TUT", duration=1, start_pattern="1H",
                reference="M1", demand="M1-TUT",
            ),
        ),
        fixed=tuple(FixedRequirement(event="M1-TUT-01", resource=g) for g in edited_groups),
        pins=(Pin(event="M1-TUT-01", day="Mon", source="user"),),
    )  # fmt: skip


def preflight_errors(dataset):  # type: ignore[no-untyped-def]
    from tts.api.expansion import prepare_with_preset
    from tts.presets import configuration_issues

    prepared = prepare_with_preset(dataset)
    wrong = [i.message for i in prepared.validate_invariants()]
    return wrong + [i.message for i in configuration_issues(prepared) if not i.warning]


def _stored_at_0005(tmp_path: Path, old):  # type: ignore[no-untyped-def]
    from tts.store.repositories import DatasetRepo

    url = f"sqlite:///{tmp_path / 'old.db'}"
    upgrade(url, "0005")
    factory = make_session_factory(make_engine(url))
    with session_scope(factory) as session:
        dataset_id = DatasetRepo(session).create("old", "academic_weekly", old)
    return url, factory, dataset_id


def test_the_level_migration_moves_levels_under_programmes_and_splits_shared_modules(
    tmp_path: Path,
) -> None:
    from tts.store.repositories import DatasetRepo

    url, factory, dataset_id = _stored_at_0005(tmp_path, _old_hierarchy())
    upgrade(url)
    with session_scope(factory) as session:
        stored = DatasetRepo(session).load(dataset_id)
    resources = {r.code: r for r in stored.resources}
    assert resources["P1"].parent == "U" and resources["P2"].parent == "U"
    assert "L6" not in resources
    assert resources["P1-L6"].parent == "P1" and resources["P1-L6"].attribute("level") == "L6"
    assert resources["P1/G1"].parent == "P1-L6" and resources["P2/G1"].parent == "P2-L6"
    assert resources["P1/G1"].attribute("options") == "M3"
    assert resources["T1"].attribute("modules") == "M1-P1;M1-P2;M2:TUT"

    references = {r.code: dict(r.attributes) for r in stored.references}
    assert "M1" not in references and "M1-TUT" not in references
    assert references["M1-P1"] == {"level": "P1-L6"} and references["M1-P2"] == {"level": "P2-L6"}
    assert references["M2"] == {"level": "P1-L6"}  # one programme: not split
    assert references["M1-P2-TUT"] == {"module": "M1-P2", "session_type": "TUT", "max_groups": 1}

    assert sorted(a.resource for a in stored.availability) == ["P1-L6", "P2-L6"]
    assert sorted((c.code, c.scope) for c in stored.constraints) == [
        ("C1", "ref:M1-P1"),
        ("C1-2", "ref:M1-P2"),
    ]
    (edit,) = stored.events
    assert (edit.code, edit.reference, edit.demand) == ("M1-P1-TUT-01", "M1-P1", "M1-P1-TUT")
    assert [f.event for f in stored.fixed] == ["M1-P1-TUT-01"]
    assert [p.event for p in stored.pins] == ["M1-P1-TUT-01"]
    # Demands are derived, so check the dataset as a run prepares it.
    assert preflight_errors(stored) == []


def test_the_level_migration_changes_nothing_when_an_edit_cannot_be_rewritten(
    tmp_path: Path,
) -> None:
    from tts.store.repositories import DatasetRepo

    old = _old_hierarchy(edited_groups=("P1/G1", "P2/G1"))  # a joint session of M1
    url, factory, dataset_id = _stored_at_0005(tmp_path, old)
    with pytest.raises(RuntimeError, match='the edit of session "M1-TUT-01"'):
        upgrade(url)
    with session_scope(factory) as session:
        stored = DatasetRepo(session).load(dataset_id)
    assert {r.code for r in stored.resources} == {r.code for r in old.resources}
    assert {r.code for r in stored.references} == {r.code for r in old.references}
