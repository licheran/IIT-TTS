# Tables

## What it's for

The Tables tab is where you enter and correct your data. It has **one tab per table** (Days, Periods, Rooms, Programmes, Levels, Modules, Groups, Session and so on). The names come from the preset. Each table is described on its own page in the [table reference](../tables/README.md).

Everything you change here is checked straight away by the same rules as an import, and saved. There is no Save button.

![The Teachers table with the entry row under the headers](../img/tables.png)

## How to use it

### Move between tables

Click a table's name in the tabs above the grid. For a dataset built from configuration the tabs are in rows, one for each **section**, in the order you can fill them: **Time** (Days, Periods, Start patterns), **Places** (Campuses, Buildings, Rooms), **Academic structure** (Universities, Programmes, Levels, Modules, Groups), **Teaching** (Session types, Session, Teachers), **Rules** (Availability, Constraints) and **Timetable** (Activities). A table only refers to tables before it. When a table is empty and needs an earlier one that is empty too, a note names it, for example "Fill Programmes first: Levels refers to it."

Tables that are built by the program (the Assignments of a run) are not listed. A dataset built from configuration has one extra tab at the end, **Activities**, which shows the sessions the solver made and lets you correct them: see [Activities](activities.md). A hand-made dataset (a format version 1 file, such as the L6 sample) has an Activities table of its own, with the groups and teachers of each activity as columns.

### What a field means

A small **i** beside each column header, each field of the entry row and each table's title explains it. Point at it, or move to the header's **i** with Tab. It says what the value means, its format, whether it is required, its default, what a blank means and which table it refers to. An empty number field also hints the smallest value and the unit, for example `≥ 1 groups`.

### Times

A time is typed as `HH:MM` on the 24-hour clock, whatever your computer's settings, or picked with the **▾** button, which offers an hour and a minute. The minute steps follow the times already in the table. A wrong value (`9.30`) is explained before anything is saved, and an end must be later than its start.

### Values the program fills in for you

- A choice reads as words (**In person**, **Avoid if possible**); a file still holds the codes (`in_person`, `avoid`).
- A blank cell of the **Session** table shows, in grey, the value its session type gives.
- In **Availability**, choose `*` in `period` for the whole day.

### Add rows with the entry row

The blue row **directly under the column headers** is always there. It stays in view while you scroll.

1. Click the first field (or just press Tab until you reach it) and type.
2. Press **Tab** to go to the next field. **Shift+Tab** goes back.
3. Press **Enter**, in any field, to add the row.
4. The fields are cleared and the cursor goes back to the **first field**, ready for the next row. Type, Tab, Enter, and repeat.

Details:

- Columns marked `*` in the header are required. The field's label says `(required)`.
- Leaving a field with Tab never adds the row. Only Enter (or the **Add** button) does.
- **Esc** clears everything you have typed in the row.
- Pressing Enter on an empty row does nothing.
- A choice (a drop-down) and a checkbox keep their value from row to row, because they usually repeat. Everything else is cleared.
- A checkbox starts at the column's default. For example, `active` starts ticked.
- Columns you cannot type (derived columns) and your own `x_` note columns are left out of the entry row. Note columns can be edited in the grid afterwards.
- Lists, tags and JSON are typed as text in the entry row: `HAWE;HARR` for a list, `floor=2;wing=B` for tags, `{"max": 2}` for JSON.
- If the row is refused, what you typed stays. The reason is shown above the table, and the cursor goes to the field the message is about. Correct it and press Enter again.

### Edit a cell

1. Click a cell to select it, or move with the arrow keys. **PageUp** and **PageDown** move ten rows.
2. Press **Enter** or **F2**, or double-click, to edit.
3. Type the new value and press **Enter** to keep it, or **Esc** to cancel.

The new value shows immediately and is checked by the server. If it is refused, the editor opens again with your text and the reason.

What the editor looks like depends on the column:

| Column holds | Editor |
|---|---|
| Text or a whole number | A text box |
| One of a fixed set of values (for example `delivery`) | A drop-down |
| A time | A text box with the **▾** time picker |
| One code from another table (for example a room's `building`) | A text box that suggests the codes of the other table as you type, with the **⋯** lookup beside it |
| Several codes (for example an activity's `teachers`) | A checklist with a filter box and a **Look up** button. Tick the codes, then press **Done** |
| A list of codes the program reads itself (a teacher's `modules`) | A text box with the **⋯** lookup beside it. Type `module:KIND` by hand to limit a teacher to one kind of session |
| Tags | One row per `key` and `value`, with **Add tag** and a remove button. Press **Done** when finished |
| JSON (constraint `params`) | A text area that tells you when the JSON is not valid. **Done** is disabled until it is |
| True or false | A checkbox. Press Enter or double-click to switch it, with no editor |

### Look up a code

When a cell holds a code from another table, you do not have to remember it. Beside the field is a small **⋯** button, or press **Ctrl+Space** (or **Alt+Down**) in the field. A **lookup** opens along the right edge of the page and shows the other table, with all its columns, so you can see which row you mean.

![The lookup of a room's building, beside the Rooms table](../img/lookup.png)

- Type in **Search the table** to find a row by any column: a name, a campus, a capacity.
- **Click a row** to put its code in the field. For a field that holds one code, the lookup closes. For a list (for example a teacher's `modules`), it stays open: click a row to add its code, and click it again to take it out. Chosen rows are marked.
- A cell that may refer to rows of several tables (the `resource` of an Availability row) has one small tab for each table at the top of the lookup.
- The lookup is read-only. Nothing is saved until you press Enter in the field, as always. Opening it, searching and closing it never saves or loses what you typed.
- **Esc** closes the lookup first. Press it again to cancel the edit.
- The lookup is also in the entry row. The **⋯** button is not on the Tab path, so typing a row with the keyboard alone works as before.
- In a table that refers to another table by a code, the suggestions in the field show the **name** beside each code when the row has one.

### Delete a row

Press **Delete** at the end of the row and confirm.

A row cannot be deleted while other rows still refer to its code. The delete is refused, nothing changes, and the rows that still refer to it are listed above the table (for example `ActivityTeachers!R2C2 [teacher]: unknown code "HAWE"`). Delete or correct those rows first, then delete this one.

### Find rows

- Type in **Filter rows** to show only rows that contain the text in any column. The counter beside it shows how many rows match, for example `12 of 480 rows`.
- Click a column header to sort by that column. Click again to reverse it, and once more to go back.
- Tables of thousands of rows scroll smoothly, because only the rows in view are drawn.

### Follow a link from another tab

A pre-flight message that names a row links here, opens the right table and highlights the row in yellow.

## Example

To add three teachers to the Teachers table: click the `code` field of the entry row, type `AB`, press Tab, type `Ada B`, press Enter. The row appears below the entry row and the cursor is back in `code`. Type `CD`, Tab, `Cy D`, Enter. Then `EF`, Tab, `Eve F`, Enter.

## Related

- [The tables](../tables/README.md), one page for each, and [Tags](../tables/tags.md)
- [Activities](activities.md)
- [Import / export](import-export.md)
- [Import and editing errors](../troubleshooting/import-errors.md)
- [Basics](../basics.md)
