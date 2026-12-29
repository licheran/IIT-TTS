# 03 — Workbook Format (Import/Export Contract)

Status: **Authoritative. This is a contract.** Current `format_version`: **2** for configured `academic_weekly` datasets (§2a), **1** for hand-made `academic_weekly` datasets (§2) and for `exams`. The maximum version is per preset. Any change bumps the version and needs a note in `docs/STATUS.md`. A version 2 workbook holds **configuration only**: no timetable, no edits (ADR-0007).

Code: `backend/src/tts/io/workbook.py`. The sheet definitions come from the preset (`02-domain-model.md` §6). This file specifies the `academic_weekly` preset.

## 1. General rules

1. **Container.** Either one `.xlsx` workbook with one sheet per table, or a `.zip` of UTF-8 CSV files named `<Sheet>.csv` with the same columns.
2. **Headers.** Row 1 holds the headers, exactly as specified (case-sensitive). Column order is free on import and fixed on export.
3. **Extra columns.** Headers starting with `x_` are user notes. They are kept through a round trip and ignored by the engine. Any other unknown header is an error.
4. **Codes.** Every entity row has a `code` that is unique within its sheet. Relationships refer to codes. Codes are trimmed, and matching is case-sensitive.
5. **Lists.** `;` separates list items. `key=value` pairs separate with `;` (for example `university=UOW;room_type=Lab`).
6. **Join sheets are canonical (version 1).** Convenience list columns (for example `groups` on Activities) are expanded into join rows on import. Export writes join sheets only. Version 2 has no join sheets. (The application's table editor shows a hand-made dataset's ActivityGroups and ActivityTeachers as the `groups` and `teachers` columns of Activities, and turns an edit back into join rows; the file is unchanged.)
7. **Blank values.** Empty cells mean null, or the default where one is stated.
8. **Booleans.** `true`/`false` (case-insensitive) and `1`/`0`.
9. **Times.** `HH:MM`, 24-hour.
10. **Atomic import.** Validate everything first and collect **all** errors. If there are any, import nothing.
11. **Error format.** `<Sheet>!R<row>C<col> [<column>]: <message>`, for example `ActivityGroups!R12C2 [group]: unknown code "L6 SE / G12"`.
12. **Round trip.** `export(import(wb)) == canonical(wb)`, and `import(export(ds)) == ds`.
13. **Export extras.** Exported `.xlsx` files have frozen header rows, data-validation dropdowns on reference columns, and sheets in the order below. In version 2 that order is the order the tables can be filled in: a sheet refers only to itself or to sheets above it.

## 2. Sheets (`academic_weekly`, format_version 1: hand-made datasets)

Version 1 is what hand-made datasets (typed or imported activities, such as the L6 fixture) import and export. A version 2 file cannot hold their events.

`*` = required · `→X` = code reference to sheet X

| Sheet | Columns |
|---|---|
| `_meta` | `key*`, `value`. Required keys: `format_version`, `preset`. Optional: `institution`, `exported_at`, `assumptions` (free text) |
| `Days` | `code*`, `label`, `order*` |
| `Periods` | `code*`, `start*`, `end*`, `order*`, `is_break` (default false) |
| `StartPatterns` | `code*`, `duration*`, `start_periods*` (list of →Periods), `days` (list of →Days, default all) |
| `Universities` | `code*`, `name`, `tags` |
| `Levels` | `code*`, `name`, `university` (→Universities), `tags` |
| `Programmes` | `code*`, `name`, `level` (→Levels), `tags` |
| `Groups` | `code*`, `name`, `parent*` (→Programmes or →Groups), `size` (int ≥ 0), `tags` |
| `Teachers` | `code*`, `name`, `tags` |
| `Campuses` | `code*`, `name`, `tags` |
| `Buildings` | `code*`, `name`, `abbreviation`, `campus` (→Campuses), `tags` |
| `Rooms` | `code*`, `name`, `building` (→Buildings), `capacity` (int ≥ 0), `room_type*`, `tags` |
| `Modules` | `code*`, `name`, `level` (→Levels), `programme` (→Programmes), `tags` |
| `Templates` | `code*`, `module*` (→Modules), `kind*`, `mode*` (`joint`\|`per_group`\|`batched`), `groups*` (selector), `batch_size` (required if batched), `teachers` (list of →Teachers), `duration*`, `start_pattern*` (→StartPatterns), `room_type` (blank means online), `sessions_per_week` (default 1), `active` (default true) |
| `Activities` | `code*`, `module` (→Modules), `kind*`, `duration*`, `start_pattern*` (→StartPatterns), `delivery` (default `in_person`), `room_type`, `room_count` (default 1; 0 if online), `template` (→Templates, set by the expander), `groups` (convenience list), `teachers` (convenience list), `tags` |
| `ActivityGroups` | `activity*` (→Activities), `group*` (→Groups, →Programmes or →Levels) |
| `ActivityTeachers` | `activity*` (→Activities), `teacher*` (→Teachers) |
| `Availability` | `resource*` (any resource code), `day*` (→Days), `period*` (→Periods, or `*` for the whole day), `status*` (`unavailable`\|`avoid`) |
| `Constraints` | `code*`, `type*` (catalogue type), `scope*` (selector), `params` (JSON object), `hard` (default true), `weight` (default 1), `active` (default true) |
| `Pins` | `activity*` (→Activities), `day` (→Days), `start_period` (→Periods), `rooms` (list of →Rooms), `source` (default `user`) |
| `Assignments` (export only) | `run`, `activity`, `module`, `kind`, `day`, `start`, `end`, `rooms`, `groups`, `teachers`, `buildings` |

### 2.1 Mapping to core (for implementers)

- Universities, Levels, Programmes, Groups, Teachers, Campuses, Buildings and Rooms become `resource` rows of the matching type.
- Parents: Level→University, Programme→Level, Group→(Programme|Group), Building→Campus, Room→Building.
- `Groups.size` and `Rooms.capacity` become `resource.capacity`.
- `Rooms.room_type` becomes the tag `room_type=<value>`.
- Modules become `reference` rows.
- Templates are read once on import (version 1 only): their rows are expanded by `expand/` into events, and the dataset keeps no templates (ADR-0007, Phase 23). The exporter never writes a `Templates` sheet. A template that cannot be expanded is an import error on the `Templates` sheet.
- Activities become `event` rows.
  - ActivityGroups and ActivityTeachers become fixed requirements.
  - `room_type`/`room_count` become a pooled Room requirement with filter `tag:room_type=<room_type>` and capacity rule `sum_of_fixed:StudentGroup`.

## 2a. Sheets (`academic_weekly`, format_version 2: configured datasets)

Amended on 2026-09-30 (ADR-0007, Amendment 1) without a version bump: the `Session` sheet replaces `Modules.sessions`. No version 2 file existed outside this repository.

`*` = required · `→X` = code reference to sheet X · `(new)` and `(changed)` are relative to §2.

| Sheet | Columns |
|---|---|
| `_meta` | `key*`, `value`. Required keys: `format_version` (2), `preset`. Optional: `institution`, `exported_at`, `assumptions` (free text) |
| `Days` | `code*`, `label`, `order*` |
| `Periods` | `code*`, `start*`, `end*`, `order*`, `is_break` (default false) |
| `StartPatterns` | `code*`, `duration*`, `start_periods*` (list of →Periods), `days` (list of →Days, default all) |
| `Campuses` | `code*`, `name`, `tags` |
| `Buildings` | `code*`, `name`, `abbreviation`, `campus` (→Campuses), `tags` |
| `Rooms` | `code*`, `name`, `building` (→Buildings), `capacity` (int ≥ 0), `room_type*`, `tags` |
| `Universities` | `code*`, `name`, `tags` |
| `Programmes` | `code*`, `name`, `university*` (changed: →Universities, the parent), `tags` |
| `Levels` | `programme*` (changed: →Programmes, the parent), `level*` (for example `L6`), `name`, `tags` (there is no code column: the code is derived, see Hierarchy below) |
| `Modules` | `code*`, `name`, `level*` (→Levels; exactly one), `optional` (bool, default false = mandatory), `tags` |
| `Groups` | `code*`, `name`, `level*` (changed: →Levels, the parent), `size` (int ≥ 0), `options` (new: list of →Modules at the group's level; its optional modules), `tags` |
| `SessionTypes` | `code*` (the kind, for example `LEC`), `name`, `start_pattern*` (→StartPatterns; it gives the length), `delivery` (`in_person`\|`online`, default `in_person`), `room_type` (required when in person, blank when online), `max_groups` (int ≥ 1; blank = all the module's groups in one session), `teachers` (int ≥ 0, default 1: teachers per session), `weekly` (int ≥ 1, default 1: sessions per week), `tags` |
| `Session` | `module*` (→Modules), `session_type*` (→SessionTypes), `start_pattern` (→StartPatterns), `delivery` (`in_person`\|`online`), `room_type`, `max_groups` (int ≥ 1), `teachers` (int ≥ 0), `weekly` (int ≥ 1), `tags`. One row per module and session type; the pair (`module`, `session_type`) is the key. A blank cell takes the session type's value, see below |
| `Teachers` | `code*`, `name`, `modules` (new: list of →Modules, or `module:KIND` to teach only that session kind), `max_hours` (new, amended in Phase 25: whole number ≥ 0, occupied periods per week; blank for no limit), `tags` |
| `Availability` | `resource*` (any resource code), `day*` (→Days), `period*` (→Periods, or `*` for the whole day), `status*` (`unavailable`\|`avoid`) |
| `Constraints` | `code*`, `type*` (catalogue type), `scope*` (selector), `params` (JSON object), `hard` (default true), `weight` (default 1), `active` (default true) |

**Hierarchy** (ADR-0007, Amendment 3): University → Programme → Level → Module, and a group belongs to a level. Parents: Programme→University, Level→Programme, Group→Level, Building→Campus, Room→Building. A level belongs to one programme and a module to one level, so a module taught to two programmes is entered twice, with two codes. A level's code is derived as `<programme>-<level>` (`CS-L6`); other sheets refer to it by that code. Two rows that derive the same code are duplicates.

Not in version 2: `Templates`, `Activities`, `ActivityGroups`, `ActivityTeachers`, `Pins`, `Assignments`. A file with one of them is refused (`<Sheet>: unknown sheet`).

**`Session`.** (Amendment 1 of ADR-0007: this sheet replaces the inline list `Modules.sessions`; format version 2 is amended, not bumped.) A module has the session types its `Session` rows list, and no others. Each row becomes one demand, with the code `<module>-<session_type>`.
- **A blank cell takes the session type's value.** A filled cell overrides it for this module only. The settings are `start_pattern`, `delivery`, `room_type`, `max_groups`, `teachers` and `weekly`. For example, `LEC` with `max_groups` 4 on one module's row lets that module's lectures hold four groups, while its `TUT` row stays blank and keeps the session type's one group.
- Because blank means "inherit", a row cannot override a number back to "all groups"; on `SessionTypes` a blank `max_groups` means all the module's groups in one session, and on a `Session` row it means the session type's value. Type a number at least as large as the module's groups to get the same effect.
- An online row never gets a room requirement, even if its session type has a room type. An in-person row whose session type is online must give a `room_type`.
- `tags` are added to the session's tags and win over the session type's and the module's, in the order session type, then module, then row.
- A module with no `Session` rows makes no sessions. Pre-flight warns when groups take such a module (kind `configuration`, a warning): `module "6SENG005C" is taken by 11 groups but has no Session rows, so nothing is scheduled for it`. It is not an error.
- A second row with the same (`module`, `session_type`) is an error.
- The sheet comes after `Modules` and `SessionTypes` in the workbook, because it refers to both.

**`Teachers.max_hours`.** (Amendment 2 of ADR-0007 and ADR-0008: format version 2 is amended again, not bumped.) The most periods a teacher may be occupied in a week, counted in periods (one period is one hour in the L6 data). Blank means no limit. It becomes a hard `max_load` rule for that teacher, derived when a run is prepared (spec 04 §3).

**`Teachers.modules`.** `6BUIS019C` means the teacher may take every session kind of that module; `6BUIS019C:TUT` means tutorials only. Several items are separated by `;`.

**Who takes a module.** A mandatory module is taken by every group of its level. An optional module is taken only by the groups of its level that list it in `options`.

**Blocks and sessions.** For each module and session kind, the taking groups are split by the solver into `⌈groups / max_groups⌉` blocks of nearly equal size (10 groups with `max_groups` 3 give 3 + 3 + 2 + 2). Each block has `weekly` sessions a week, always with the same groups. The room must seat all the students of the block.

## 3. Validation (import)

| Rule | Error example |
|---|---|
| Required column missing | `Rooms!R1 [capacity]: missing column` |
| Required value blank | `Activities!R7C3 [kind]: required` |
| Duplicate code | `Teachers!R40C1 [code]: duplicate "HAWE" (first at R12)` |
| Unknown reference | `ActivityTeachers!R8C2 [teacher]: unknown code "HAWEE"` |
| Bad type or range | `Rooms!R4C4 [capacity]: expected integer ≥ 0, got "thirty"` |
| Bad selector or JSON | `Constraints!R3C3 [scope]: unknown clause "teacher:"` |
| Unknown constraint type | `Constraints!R5C2 [type]: "max_gap" is not in the catalogue` |
| Hierarchy cycle | `Groups!R10C3 [parent]: cycle L6 SE / G1 → … → L6 SE / G1` |
| Format version | `_meta: format_version 3 not supported (max 2)` |

Version 2 adds:

| Rule | Error example |
|---|---|
| Module without a level | `Modules!R4C3 [level]: required` |
| Programme without a university | `Programmes!R3C3 [university]: required` |
| Level repeated | `Levels!R9C2 [level]: duplicate "CS" + "L6" (first at R4)` |
| Removed column in a version 2 file | `Modules!R1C4 [programmes]: unknown column`, `Groups!R1C3 [parent]: unknown column` |
| Group at an unknown level | `Groups!R10C3 [level]: unknown code "CS-L7"` |
| Bad flag | `Modules!R4C4 [optional]: expected true or false, got "maybe"` |
| Session row for an unknown module | `Session!R4C1 [module]: unknown code "6SENG099C"` |
| Session row for an unknown session type | `Session!R4C2 [session_type]: unknown code "LAB"` |
| Session row repeated | `Session!R9C2 [session_type]: duplicate "6SENG005C" + "LEC" (first at R4)` |
| Bad number on a Session row | `Session!R4C6 [max_groups]: expected integer ≥ 1, got "0"` |
| Online Session row with a room type | `Session!R4C5 [room_type]: an online session cannot have a room type` |
| In-person Session row without a room type | `Session!R4C5 [room_type]: required: the session is in person and neither the row nor session type "LEC" gives one` |
| `Modules.sessions` column in a version 2 file | `Modules!R1C6 [sessions]: unknown column` |
| Bad number | `Teachers!R9C4 [max_hours]: expected integer ≥ 0, got "-1"` |
| Teacher for a kind the module lacks | `Teachers!R9C3 [modules]: "6SENG005C:LAB": module "6SENG005C" has no session type "LAB"` (checked against the module's `Session` rows) |
| Option that is not optional | `Groups!R10C5 [options]: module "6SENG005C" is not optional` |
| Option at another level | `Groups!R10C5 [options]: module "5SENG001C" is at level "SE-L5", the group is at level "SE-L6"` |
| Online session type with a room type | `SessionTypes!R3C5 [room_type]: an online session cannot have a room type` |
| In-person session type without one | `SessionTypes!R3C5 [room_type]: required when delivery is "in_person"` |
| Bad number | `SessionTypes!R3C6 [max_groups]: expected integer ≥ 1, got "0"` |
| A file of one version with another's sheet | `Activities: unknown sheet` |

## 4. Example rows (from the L6 fixture)

```
Periods:        P01, 08:30, 09:30, 1, false   …   P05, 12:30, 13:30, 5, true
StartPatterns:  2H, 2, P01;P03;P06;P08;P10
Groups:         L6 SE / G1, , L6 SE, 30,
Rooms:          [2LA] -GP, , GP, 90, lab,
Activities:     6SENG005C-TUT-01, 6SENG005C, TUT, 2, 2H, in_person, lab, 1, , L6 SE / G1, HAWE;HARR,
Constraints:    C-GAPS, max_gaps, type:StudentGroup, {"max": 2, "per": "day"}, false, 5, true
```

(The teacher codes in the example row are illustrative. The fixture holds the real values.)

Version 2 example rows (from `tests/fixtures/l6-config/`, derived from the L6 fixture):

```
SessionTypes:   LEC, Lecture, 2H, in_person, lab, 7, 1, 1,
SessionTypes:   TUT, Tutorial, 2H, in_person, lab, 1, 1, 1,
Universities:   UOW, ,
Programmes:     SE, , UOW,
Levels:         SE, L6, ,
Modules:        6SENG005C, , SE-L6, false,
Session:        6SENG005C, LEC, , , , 4, , ,
Session:        6SENG005C, TUT, , , , , , ,
Teachers:       HAWE, , 6SENG005C:LEC;6SENG005C:TUT, 18,
Groups:         L6 SE / G1, , SE-L6, 30, ,
```
