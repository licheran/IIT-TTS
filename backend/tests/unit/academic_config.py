"""Builders for a small configured academic dataset (format version 2), shared by tests.

University U has programmes P1, P2 and P5, with the levels P1-L6, P2-L6 and P5-L5. Modules: M1
(mandatory, LEC and TUT) and M2 (optional, TUT) at P1-L6, and M3 (mandatory, LEC) at P2-L6, each
session type a row of the `Session` sheet. Teacher T1 teaches M1, T2 teaches the tutorials of M1
and M2, T3 teaches M3. Group P1/G1 takes the option M2.
"""

from datetime import time

from tts.core.model import Dataset, Day, Period, Reference, Resource, StartPattern, TimeModel
from tts.presets.academic_weekly import types


def resource(
    code: str, type_: str, parent: str | None = None, capacity: int | None = None, **attrs
):  # type: ignore[no-untyped-def]
    return Resource(
        code=code, type=type_, parent=parent, capacity=capacity, attributes=tuple(attrs.items())
    )


def module(code: str, level: str = "P1-L6", **attrs):  # type: ignore[no-untyped-def]
    return Reference(code=code, type=types.MODULE, attributes=(("level", level), *attrs.items()))


def session_type(code: str, **attrs):  # type: ignore[no-untyped-def]
    base = {
        "start_pattern": "2H",
        "delivery": "in_person",
        "room_type": "lab",
        "teachers": 1,
        "weekly": 1,
    }
    base.update(attrs)
    return Reference(code=code, type=types.SESSION_TYPE, attributes=tuple(base.items()))


def session(module_code: str, type_code: str, **attrs):  # type: ignore[no-untyped-def]
    """A `Session` row; its code follows from the module and the session type."""
    attributes = {"module": module_code, "session_type": type_code, **attrs}
    return Reference(
        code=f"{module_code}-{type_code}",
        type=types.SESSION,
        attributes=tuple(attributes.items()),
    )


def with_sessions(ds: Dataset, module_code: str, *rows) -> Dataset:  # type: ignore[no-untyped-def]
    """`ds` with the Session rows of one module replaced. A row is a session type code, or a pair
    of a code and the settings it overrides."""
    kept = tuple(
        r
        for r in ds.references
        if not (r.type == types.SESSION and dict(r.attributes)["module"] == module_code)
    )
    made = tuple(
        session(module_code, row)
        if isinstance(row, str)
        else session(module_code, row[0], **row[1])
        for row in rows
    )
    return ds.model_copy(update={"references": (*kept, *made)})


def dataset(**changes) -> Dataset:  # type: ignore[no-untyped-def]
    resources = [
        resource("U", types.UNIVERSITY),
        resource("P1", types.PROGRAMME, "U"),
        resource("P2", types.PROGRAMME, "U"),
        resource("P5", types.PROGRAMME, "U"),
        resource("P1-L6", types.LEVEL, "P1", level="L6"),
        resource("P2-L6", types.LEVEL, "P2", level="L6"),
        resource("P5-L5", types.LEVEL, "P5", level="L5"),
        resource("P1/G1", types.STUDENT_GROUP, "P1-L6", 30, options="M2"),
        resource("P1/G2", types.STUDENT_GROUP, "P1-L6", 30),
        resource("P1/G3", types.STUDENT_GROUP, "P1-L6", 30),
        resource("P2/G1", types.STUDENT_GROUP, "P2-L6", 30),
        resource("T1", types.TEACHER, modules="M1"),
        resource("T2", types.TEACHER, modules="M1:TUT;M2"),
        resource("T3", types.TEACHER, modules="M3"),
    ]
    references = [
        session_type("LEC", max_groups=3),
        session_type("TUT", max_groups=1),
        module("M1"),
        module("M2", optional=True),
        module("M3", level="P2-L6"),
        session("M1", "LEC"),
        session("M1", "TUT"),
        session("M2", "TUT"),
        session("M3", "LEC"),
    ]
    base = Dataset(
        preset="academic_weekly",
        resource_types=types.RESOURCE_TYPES,
        reference_types=types.REFERENCE_TYPES,
        resources=tuple(resources),
        references=tuple(references),
        time=TimeModel(
            days=tuple(
                Day(code=d, order=i) for i, d in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri"), 1)
            ),
            periods=tuple(
                Period(code=f"P{i}", start=time(7 + i, 0), end=time(8 + i, 0), order=i)
                for i in range(1, 5)
            ),
            start_patterns=(
                StartPattern(code="2H", duration=2, start_periods=("P1", "P3")),
                StartPattern(code="3H", duration=3, start_periods=("P1",)),
            ),
        ),
    )
    return base.model_copy(update=changes)


def replaced(ds: Dataset, code: str, **attrs) -> Dataset:  # type: ignore[no-untyped-def]
    """`ds` with the attributes of one row changed (resource or reference)."""

    def patch(row):  # type: ignore[no-untyped-def]
        if row.code != code:
            return row
        merged = dict(row.attributes)
        merged.update(attrs)
        return row.model_copy(update={"attributes": tuple(merged.items())})

    return ds.model_copy(
        update={
            "resources": tuple(patch(r) for r in ds.resources),
            "references": tuple(patch(r) for r in ds.references),
        }
    )
