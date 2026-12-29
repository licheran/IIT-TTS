# Programmes

Sheet name in Excel and CSV files: `Programmes`.

## What it is

The degree programmes, for example `L6 SE`. A programme belongs to a university and has levels.

## Columns

| Column | Meaning | Type | Required | Default | Allowed values or refers to |
|---|---|---|---|---|---|
| `code` | The unique name of this row. Other tables refer to it. | text | yes | — | — |
| `name` | A longer name for people. Free text. It is not used for matching. | text | no | — | — |
| `university` | The university the programme belongs to. | text | yes | — | a code from [Universities](Universities.md) |
| `tags` | Labels of the form `key=value`, separated by `;`. See the Tags page. | key=value pairs | no | — | — |

Tags are explained on the [Tags](tags.md) page.

## Rules

- An activity may name a whole programme as attending. It then occupies every group below it.

In a hand-made dataset (format version 1) a programme instead belongs to a level: its columns are `code`, `name`, `level` and `tags`.

## Example

From the L6 sample:

| `code` | `name` | `university` | `tags` |
|---|---|---|---|
| CS | Computer Science | UOW |   |
| SE | Software Engineering | UOW |   |

## Related

- [All tables](README.md)
- [Basics](../basics.md)
- [Import and editing errors](../troubleshooting/import-errors.md): what each message means and how to fix it
