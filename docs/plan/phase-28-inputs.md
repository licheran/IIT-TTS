# P28.8 — Inputs audit

What a person must know to type each kind of column, and what the app does about it. The user chose on 2026-12-29: build **labels, units and hints** now, beyond the time picker (P28.9). The other editors are not built.

| Column(s) | What must be known | Decision |
|---|---|---|
| `Periods`/`Sessions` `start`, `end` | `HH:MM`, 24-hour; end after start | Time picker and checks (P28.9) |
| exams `Days.code` | A date by convention; the importer does not check the format | Not now. A `date` kind would refuse files that import today (a format change) |
| choice columns (`delivery`, `status`, `mode`, `source`) | Which codes exist | Show readable labels (`In person`); the stored value is unchanged |
| int columns (`duration`, `size`, `capacity`, `max_groups`, `teachers`, `weekly`, `max_hours`, `minutes`) | The unit and the minimum | Show both as a hint in the empty field and in the info icon |
| `Availability.period` | `*` means the whole day | Offer `*` in the list |
| `Session` blank cells | The session type's value applies | Show the inherited value in grey |
| `room_type` (`Rooms`, `SessionTypes`, `Session`) | Must match across tables | Not now (suggestions). Pre-flight reports `no_candidate` |
| `Teachers.modules` | `module` or `module:KIND` | Not now (module-and-kind picker). The lookup lists modules |
| `Constraints.params` | The parameters of each type | Not now (form). The wiki lists them |
| `Constraints.scope` | Selector syntax | Not now (live check). The info icon gives an example, and the import checks it |
| `Periods.order`, `Days.order` | Position, 1 first | The help sentence is enough |
| `tags`, `start_periods`, `days`, `options`, `targets` | Lists and pairs | Existing editors (checklist, tag editor) are enough |

No date picker library is added, so no new ADR.
