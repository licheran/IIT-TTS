"""University -> Programme -> Level -> Module (ADR-0007, Amendment 3, Phase 28)

Converts stored configured academic datasets. Before, a Level sat above its Programmes and a Group
hung under a Programme. Now a Programme belongs to a University, a Level to one Programme (its code
is `<programme>-<level>`) and a Group to a Level; a module belongs to one level, so a module that
several programmes took is split into `<module>-<programme>`.

Everything that names an old code is rewritten: Session rows, group options, teacher modules,
availability rows on a level, constraint selectors (a rule that names one old code becomes one rule
per new code) and saved timetable edits. When something cannot be rewritten, nothing is changed and
the problems are listed. Stored runs are history and keep the old codes: run the solver again.

`Programmes.university` is now required and a level must exist for every group, so a programme that
had no university or no level gets the placeholder `unassigned`, for the user to replace.

Hand-made datasets are not touched. The old shape is read here with its own code, so this
migration does not depend on the preset.

Revision ID: 0006
Revises: 0005
"""

import itertools
import json
from typing import Any

import sqlalchemy as sa
from alembic import op

from tts.core.selectors import (
    Clause,
    CodeClause,
    RefClause,
    Selector,
    SelectorError,
    UnderClause,
    UsesClause,
    format_selector,
    parse,
)

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

PRESET = "academic_weekly"
PLACEHOLDER = "unassigned"
LEVEL_SCHEMA = [{"name": "level", "kind": "str"}]


def _table(name: str, *columns: str, json_columns: tuple[str, ...] = ()) -> sa.TableClause:
    return sa.table(
        name,
        *(sa.column(c) for c in columns),
        *(sa.column(c, sa.JSON) for c in json_columns),
    )


dataset = _table("dataset", "id", "preset")
resource = _table(
    "resource",
    "id", "dataset_id", "code", "type", "name", "parent", "capacity",
    json_columns=("attributes", "tags"),
)  # fmt: skip
resource_type = _table(
    "resource_type", "id", "dataset_id", "code", json_columns=("attribute_schema",)
)
reference = _table(
    "reference",
    "id", "dataset_id", "code", "type", "name",
    json_columns=("attributes", "tags"),
)  # fmt: skip
availability = _table("availability", "id", "dataset_id", "resource", "day", "period", "status")
constraint = sa.table(
    "constraint",
    sa.column("id"),
    sa.column("dataset_id"),
    sa.column("code"),
    sa.column("type"),
    sa.column("scope"),
    sa.column("params", sa.JSON),
    sa.column("hard", sa.Boolean),
    sa.column("weight"),
    sa.column("active", sa.Boolean),
)
event = _table("event", "id", "dataset_id", "code", "kind", "reference", "demand")
event_resource = _table("event_resource", "id", "dataset_id", "event", "resource")
requirement = _table("requirement", "id", "dataset_id", "event")
pin = _table("pin", "id", "dataset_id", "event")
template = _table("template", "id", "dataset_id")


def _loaded(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


def _rows(bind: Any, table: sa.TableClause, dataset_id: int) -> list[dict[str, Any]]:
    found = bind.execute(
        sa.select(*table.c).where(table.c.dataset_id == dataset_id).order_by(table.c.id)
    ).mappings()
    rows = [dict(row) for row in found]
    for row in rows:
        for name in ("attributes", "tags"):
            if name in row:
                row[name] = [list(p) for p in _loaded(row[name]) or []]
        if "params" in row:
            row["params"] = _loaded(row["params"]) or {}
    return rows


def _attr(row: dict[str, Any], name: str) -> Any:
    return next((value for key, value in row["attributes"] if key == name), None)


def _with_attr(row: dict[str, Any], name: str, value: Any) -> list[list[Any]]:
    """The row's attributes with `name` set, or removed when `value` is None."""
    kept = [[k, v] for k, v in row["attributes"] if k != name]
    return kept if value is None else [*kept, [name, value]]


def _items(value: Any) -> list[str]:
    return [part.strip() for part in str(value or "").split(";") if part.strip()]


class _Dataset:
    """One stored dataset: what to change is worked out in full before anything is written."""

    def __init__(self, bind: Any, dataset_id: int) -> None:
        self.bind = bind
        self.id = dataset_id
        self.resources = _rows(bind, resource, dataset_id)
        self.references = _rows(bind, reference, dataset_id)
        self.problems: list[str] = []
        self.inserts: list[tuple[sa.TableClause, dict[str, Any]]] = []
        self.updates: list[tuple[sa.TableClause, int, dict[str, Any]]] = []
        self.deletes: list[tuple[sa.TableClause, int]] = []

        by_type: dict[str, list[dict[str, Any]]] = {}
        for row in self.resources:
            by_type.setdefault(row["type"], []).append(row)
        # A level of the old shape has no `level` attribute.
        self.old_levels = {
            r["code"]: r for r in by_type.get("Level", []) if _attr(r, "level") is None
        }
        self.programmes = {r["code"]: r for r in by_type.get("Programme", [])}
        self.groups = {r["code"]: r for r in by_type.get("StudentGroup", [])}
        self.teachers = by_type.get("Teacher", [])
        self.universities = {r["code"] for r in by_type.get("University", [])}
        self.new_level: dict[str, str] = {}  # programme -> the code of its level
        self.levels_of: dict[str, list[str]] = {code: [] for code in self.old_levels}
        self.split: dict[str, dict[str, str]] = {}  # module -> programme -> new module
        self.renamed_events: dict[str, str] = {}

    def add(self, table: sa.TableClause, **values: Any) -> None:
        self.inserts.append((table, {"dataset_id": self.id, **values}))

    def change(self, table: sa.TableClause, row: dict[str, Any], **values: Any) -> None:
        self.updates.append((table, row["id"], values))

    def drop(self, table: sa.TableClause, row: dict[str, Any]) -> None:
        self.deletes.append((table, row["id"]))

    def is_old_shape(self) -> bool:
        return bool(self.old_levels) or any(
            r["parent"] in self.programmes for r in self.groups.values()
        )

    def check_new_codes(self, table: list[dict[str, Any]], codes: list[str], what: str) -> None:
        taken = {r["code"] for r in table}
        for code in sorted({c for c in codes if c in taken or codes.count(c) > 1}):
            self.problems.append(f'the new {what} code "{code}" is already used')

    # --- resources ------------------------------------------------------------------------------

    def hierarchy(self) -> None:
        need_university = False
        made: list[str] = []
        with_groups = {r["parent"] for r in self.groups.values()}
        for code, programme in sorted(self.programmes.items()):
            old = self.old_levels.get(programme["parent"] or "")
            university = old["parent"] if old is not None else None
            if university not in self.universities:
                university = PLACEHOLDER
                need_university = True
            self.change(resource, programme, parent=university)
            if old is None and code not in with_groups:
                continue
            name = old["code"] if old is not None else PLACEHOLDER
            level = f"{code}-{name}"
            made.append(level)
            self.new_level[code] = level
            if old is not None:
                self.levels_of[old["code"]].append(level)
            self.add(
                resource,
                code=level,
                type="Level",
                name=old["name"] if old is not None else "",
                parent=code,
                capacity=None,
                attributes=[["level", name]],
                tags=old["tags"] if old is not None else [],
            )
        kept = [r for r in self.resources if r["code"] not in self.old_levels]
        self.check_new_codes(kept, made, "level")
        if need_university and PLACEHOLDER not in self.universities:
            self.check_new_codes(kept, [PLACEHOLDER], "university")
            self.add(
                resource,
                code=PLACEHOLDER,
                type="University",
                name="",
                parent=None,
                capacity=None,
                attributes=[],
                tags=[],
            )
        for old in self.old_levels.values():
            self.drop(resource, old)

    # --- modules and what names them ------------------------------------------------------------

    def modules(self) -> None:
        made: list[str] = []
        for module in [r for r in self.references if r["type"] == "Module"]:
            level = _attr(module, "level")
            at_level = sorted(code for code, p in self.programmes.items() if p["parent"] == level)
            listed = _items(_attr(module, "programmes"))
            takers = [p for p in (listed or at_level) if p in at_level]
            attributes = _with_attr(module, "programmes", None)
            row = {**module, "attributes": attributes}
            if not takers:
                if level in self.old_levels:
                    self.problems.append(
                        f'module "{module["code"]}" is at level "{level}", which has no programme '
                        "that takes it"
                    )
                self.change(reference, module, attributes=attributes)
            elif len(takers) == 1:
                new = _with_attr(row, "level", self.new_level.get(takers[0], level))
                self.change(reference, module, attributes=new)
            else:
                self.split[module["code"]] = {p: f"{module['code']}-{p}" for p in takers}
                for programme, code in self.split[module["code"]].items():
                    made.append(code)
                    self.add(
                        reference,
                        code=code,
                        type="Module",
                        name=module["name"],
                        attributes=_with_attr(row, "level", self.new_level.get(programme)),
                        tags=module["tags"],
                    )
                self.drop(reference, module)
        self.session_rows(made)
        self.check_new_codes(self.references, made, "module or Session row")
        self.group_rows()
        self.teacher_rows()

    def session_rows(self, made: list[str]) -> None:
        for row in [r for r in self.references if r["type"] == "Session"]:
            module = _attr(row, "module")
            if module not in self.split:
                continue
            kind = _attr(row, "session_type")
            for new in self.split[module].values():
                made.append(f"{new}-{kind}")
                self.add(
                    reference,
                    code=f"{new}-{kind}",
                    type="Session",
                    name=row["name"],
                    attributes=_with_attr(row, "module", new),
                    tags=row["tags"],
                )
            self.drop(reference, row)

    def group_rows(self) -> None:
        for group in self.groups.values():
            programme = group["parent"]
            options = []
            for module in _items(_attr(group, "options")):
                if module in self.split and programme not in self.split[module]:
                    self.problems.append(
                        f'group "{group["code"]}" lists module "{module}", which its programme '
                        "does not take"
                    )
                options.append(self.split.get(module, {}).get(programme or "", module))
            attributes = _with_attr(group, "options", ";".join(options) or None)
            self.change(
                resource,
                group,
                parent=self.new_level.get(programme or "", programme),
                attributes=attributes,
            )

    def teacher_rows(self) -> None:
        for teacher in self.teachers:
            items = []
            for item in _items(_attr(teacher, "modules")):
                module, colon, kind = item.partition(":")
                for new in self.split.get(module.strip(), {"": module.strip()}).values():
                    items.append(f"{new}{colon}{kind.strip()}")
            if _attr(teacher, "modules") is not None:
                attributes = _with_attr(teacher, "modules", ";".join(items))
                self.change(resource, teacher, attributes=attributes)

    # --- edits, availability, constraints -------------------------------------------------------

    def edits(self) -> None:
        fixed = _rows(self.bind, event_resource, self.id)
        for link in fixed:
            if link["resource"] in self.old_levels:
                self.problems.append(
                    f'session "{link["event"]}" is fixed on level "{link["resource"]}"'
                )
        codes = {}
        for row in _rows(self.bind, event, self.id):
            module = row["reference"]
            if module not in self.split:
                continue
            programmes = {
                self.groups[link["resource"]]["parent"]
                for link in fixed
                if link["event"] == row["code"] and link["resource"] in self.groups
            }
            new = self.split[module].get(next(iter(programmes), "") or "")
            if len(programmes) != 1 or new is None:
                self.problems.append(
                    f'the edit of session "{row["code"]}" has groups of several programmes; '
                    "undo that edit and try again"
                )
                continue
            code = row["code"].replace(module, new, 1)
            codes[row["code"]] = code
            demand = str(row["demand"]).replace(module, new, 1)
            self.change(event, row, code=code, reference=new, demand=demand)
        self.renamed_events = codes
        for table in (event_resource, requirement, pin):
            for row in _rows(self.bind, table, self.id):
                if row["event"] in codes:
                    self.change(table, row, event=codes[row["event"]])

    def availability_rows(self) -> None:
        for row in _rows(self.bind, availability, self.id):
            level = row["resource"]
            if level not in self.old_levels:
                continue
            if not self.levels_of[level]:
                self.problems.append(
                    f'an availability row is for level "{level}", which has no programme'
                )
                continue
            for new in self.levels_of[level]:
                self.add(
                    availability,
                    resource=new,
                    day=row["day"],
                    period=row["period"],
                    status=row["status"],
                )
            self.drop(availability, row)

    def variants(self, selector: Selector) -> list[Selector]:
        """The selector rewritten for the new codes: several when one clause named an old code
        that is now two or more, since `ref:` and `under:` take a single code."""
        choices: list[list[Clause]] = []
        for clause in selector.clauses:
            if isinstance(clause, RefClause) and clause.code in self.split:
                choices.append([RefClause(n) for n in self.split[clause.code].values()])
            elif isinstance(clause, UnderClause) and clause.code in self.old_levels:
                choices.append([UnderClause(n) for n in self.levels_of[clause.code]])
            elif isinstance(clause, CodeClause):
                codes: list[str] = []
                for code in clause.codes:
                    if code in self.old_levels:
                        codes += self.levels_of[code]
                    elif code in self.split:
                        codes += self.split[code].values()
                    else:
                        codes.append(self.renamed_events.get(code, code))
                choices.append([CodeClause(tuple(codes))] if codes else [])
            elif isinstance(clause, UsesClause):
                choices.append([UsesClause(inner) for inner in self.variants(clause.inner)])
            else:
                choices.append([clause])
        return [Selector(tuple(c)) for c in itertools.product(*choices)]

    def rewritten(self, text: str) -> list[str] | None:
        """The selector texts that replace `text`; None when it cannot be rewritten."""
        try:
            selector = parse(text)
        except SelectorError:
            old = [*self.old_levels, *self.split]
            return None if any(code in text for code in old) else [text]
        found = self.variants(selector)
        if found == [selector]:
            return [text]
        return [format_selector(s) for s in found] or None

    def constraint_rows(self) -> None:
        rows = _rows(self.bind, constraint, self.id)
        taken = {r["code"] for r in rows}
        for row in rows:
            code = row["code"]
            scopes = self.rewritten(row["scope"])
            params = dict(row["params"])
            if isinstance(params.get("filter"), str):
                filters = self.rewritten(params["filter"])
                if filters is None or len(filters) != 1:
                    self.problems.append(f'constraint "{code}": its filter names an old code')
                    continue
                params["filter"] = filters[0]
            others = json.dumps({k: v for k, v in params.items() if k != "filter"})
            if any(f'"{old}"' in others for old in (*self.old_levels, *self.split)):
                self.problems.append(f'constraint "{code}": its parameters name an old code')
                continue
            if scopes is None:
                self.problems.append(f'constraint "{code}": its scope names an old code')
                continue
            self.change(constraint, row, scope=scopes[0], params=params)
            for number, scope in enumerate(scopes[1:], start=2):
                copy = f"{code}-{number}"
                if copy in taken:
                    self.problems.append(f'the new constraint code "{copy}" is already used')
                self.add(
                    constraint,
                    code=copy,
                    type=row["type"],
                    scope=scope,
                    params=params,
                    hard=row["hard"],
                    weight=row["weight"],
                    active=row["active"],
                )

    def plan(self) -> None:
        self.hierarchy()
        self.modules()
        self.edits()
        self.availability_rows()
        self.constraint_rows()

    def write(self) -> None:
        for table, row_id in self.deletes:
            self.bind.execute(sa.delete(table).where(table.c.id == row_id))
        for table, row_id, values in self.updates:
            self.bind.execute(sa.update(table).where(table.c.id == row_id).values(**values))
        for table, values in self.inserts:
            self.bind.execute(sa.insert(table).values(**values))


def _configured(bind: Any, dataset_id: int) -> bool:
    """No typed activity and no template (`Dataset.kind`)."""
    typed = bind.execute(
        sa.select(event.c.id).where(event.c.dataset_id == dataset_id, event.c.demand.is_(None))
    ).first()
    templates = bind.execute(
        sa.select(template.c.id).where(template.c.dataset_id == dataset_id)
    ).first()
    return typed is None and templates is None


def upgrade() -> None:
    bind = op.get_bind()
    ids: list[int] = list(
        bind.execute(
            sa.select(dataset.c.id).where(dataset.c.preset == PRESET).order_by(dataset.c.id)
        ).scalars()
    )
    planned: list[_Dataset] = []
    problems: list[str] = []
    for dataset_id in ids:
        if not _configured(bind, dataset_id):
            continue
        # The Level type gains its attribute, also in a dataset that has no level yet.
        bind.execute(
            sa.update(resource_type)
            .where(resource_type.c.dataset_id == dataset_id, resource_type.c.code == "Level")
            .values(attribute_schema=LEVEL_SCHEMA)
        )
        stored = _Dataset(bind, dataset_id)
        if stored.is_old_shape():
            stored.plan()
            planned.append(stored)
            problems += [f"dataset {dataset_id}: {p}" for p in stored.problems]
    if problems:
        raise RuntimeError(
            "The database was not upgraded, because these cannot be converted:\n- "
            + "\n- ".join(problems)
        )
    for stored in planned:
        stored.write()


def downgrade() -> None:
    """Split modules cannot be told apart from modules that were always separate."""
