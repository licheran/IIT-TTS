# Levels

Sheet name in Excel and CSV files: `Levels`.

## What it is

The levels of each programme, for example `L6` of `SE`. A level belongs to **one programme** and contains groups and modules. The same level name in two programmes is two rows.

## Columns

| Column | Meaning | Type | Required | Default | Allowed values or refers to |
|---|---|---|---|---|---|
| `programme` | The programme the level belongs to. | text | yes | — | a code from [Programmes](Programmes.md) |
| `level` | The level's name within the programme, for example `L6`. | text | yes | — | — |
| `name` | A longer name for people. Free text. It is not used for matching. | text | no | — | — |
| `tags` | Labels of the form `key=value`, separated by `;`. See the Tags page. | key=value pairs | no | — | — |

Tags are explained on the [Tags](tags.md) page.

## Rules

- **There is no `code` column.** The code is made from the two cells as `<programme>-<level>`, for example `SE-L6`. Other tables refer to the level by that code. Two rows that make the same code are refused.
- A level is not scheduled itself. Its groups and modules are.
- Different levels may teach on different days or in blocks of different lengths. Give each level's sessions the start pattern that fits them: a start pattern can be limited to certain days.
- In a hand-made dataset (format version 1) a level instead belongs to a university and contains programmes: its columns are `code`, `name`, `university` and `tags`.

## Example

| `programme` | `level` | `name` | `tags` |
|---|---|---|---|
| CS | L6 |   |   |
| SE | L6 |   |   |

## Related

- [All tables](README.md)
- [Basics](../basics.md)
- [Import and editing errors](../troubleshooting/import-errors.md): what each message means and how to fix it
