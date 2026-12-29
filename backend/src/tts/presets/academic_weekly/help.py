"""What each table and column of the academic preset means (the app's info icons; the wiki starts with the same sentences)."""

# One sentence a line, however long: the wiki starts its cells with the same words.
# ruff: noqa: E501
# Sheet name -> (what the table holds, column name -> what the column means).
HELP: dict[str, tuple[str, dict[str, str]]] = {
    "_meta": (
        "Information about the workbook itself, one setting per row.",
        {
            "key": "The name of the setting.",
            "value": "Its value.",
        },
    ),
    "Days": (
        "The days of the timetable week, left to right.",
        {
            "code": "A short name used by other tables, for example Mon.",
            "label": "The name shown in grids.",
            "order": "The position of the day in the week: 1 is the first column.",
        },
    ),
    "Periods": (
        "The time slots of a day, top to bottom.",
        {
            "code": "A short name, for example P01.",
            "start": "When the period starts, HH:MM on the 24-hour clock.",
            "end": "When it ends.",
            "order": "The position in the day: 1 is the top row.",
            "is_break": "True for a period nothing may be scheduled in, such as lunch.",
        },
    ),
    "StartPatterns": (
        "When a session of a given length may start.",
        {
            "code": "A name that activities refer to, for example 2H for two-hour activities.",
            "duration": "How many consecutive periods an activity with this pattern lasts.",
            "start_periods": "The periods an activity may start in.",
            "days": "The days it may be placed on.",
        },
    ),
    "Campuses": (
        "The campuses.",
        {
            "code": "The unique name of this row.",
            "name": "A longer name for people.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Buildings": (
        "The buildings that contain rooms.",
        {
            "code": "The unique name of this row.",
            "name": "A longer name for people.",
            "abbreviation": "A short form of the name, for example GP.",
            "campus": "The campus the building is on.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Rooms": (
        "The rooms activities can use.",
        {
            "code": "The unique name of this row.",
            "name": "A longer name for people.",
            "building": "The building the room is in.",
            "capacity": "How many people the room seats.",
            "room_type": "What kind of room it is, for example lab, auditorium, classroom.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Universities": (
        "The awarding universities, when the institute teaches programmes for several.",
        {
            "code": "The unique name of this row.",
            "name": "A longer name for people.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Programmes": (
        "The degree programmes, for example L6 SE.",
        {
            "code": "The unique name of this row.",
            "name": "A longer name for people.",
            "university": "The university the programme belongs to.",
            "tags": "Labels of the form key=value, separated by ;.",
            "level": "The level this programme belongs to.",
        },
    ),
    "Levels": (
        "The levels of each programme, for example L6 of SE.",
        {
            "programme": "The programme the level belongs to.",
            "level": "The level's name within the programme, for example L6.",
            "name": "A longer name for people.",
            "tags": "Labels of the form key=value, separated by ;.",
            "code": "The unique name of this row.",
            "university": "The university the level belongs to.",
        },
    ),
    "Modules": (
        "The modules (courses) that are taught.",
        {
            "code": "The module's unique code, for example 6SENG005C.",
            "name": "The module's title.",
            "level": "The one level the module is taught at.",
            "optional": "Tick for an optional module: only the groups that list it in their options take it.",
            "tags": "Labels of the form key=value, separated by ;.",
            "programme": "The programme the module belongs to, for information only.",
        },
    ),
    "Groups": (
        "The student groups: the cohorts that attend activities together.",
        {
            "code": "The unique name of this row.",
            "name": "A longer name for people.",
            "level": "The level the group belongs to.",
            "size": "How many students.",
            "options": "The optional modules this group takes, separated by ;.",
            "tags": "Labels of the form key=value, separated by ;.",
            "parent": "The programme the group belongs to, or the group it is part of.",
        },
    ),
    "SessionTypes": (
        "The kinds of session a module can have, such as a lecture, a tutorial or a lab.",
        {
            "code": "The kind's code, for example LEC or TUT.",
            "name": "A longer name for people, for example Lecture.",
            "start_pattern": "The start pattern that gives the length of the session and the times it may start.",
            "delivery": "Whether the session is held in a room or online.",
            "room_type": "The type of room the session needs, matching the room_type of a room.",
            "max_groups": "How many groups meet in one session.",
            "teachers": "How many teachers take each session.",
            "weekly": "How many times a week each group has this session.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Session": (
        "How each module holds each kind of session.",
        {
            "module": "The module this row is about.",
            "session_type": "The kind of session, for example LEC or TUT.",
            "start_pattern": "The start pattern that gives the length and the allowed start times.",
            "delivery": "Whether the session is held in a room or online.",
            "room_type": "The type of room the session needs.",
            "max_groups": "How many groups meet in one session.",
            "teachers": "How many teachers take each session.",
            "weekly": "How many times a week each group has this session.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Teachers": (
        "The teachers.",
        {
            "code": "The unique name of this row.",
            "name": "A longer name for people.",
            "modules": "The modules the teacher may teach, separated by ;.",
            "max_hours": "The most periods the teacher may be occupied in a week.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Availability": (
        "When a resource (a teacher, a room, a group) cannot be used, or had better not be.",
        {
            "resource": "The code of any resource: a teacher, room, group and so on.",
            "day": "The day.",
            "period": "The period, or * for the whole day.",
            "status": "Whether the resource cannot be used (unavailable) or had better not be (avoid).",
        },
    ),
    "Constraints": (
        "Your timetable rules beyond the ones that always hold.",
        {
            "code": "A unique name for the rule.",
            "type": "Which kind of rule: one of the catalogue types (for example max_gaps).",
            "scope": "Whom or what the rule covers, as a selector (for example type:StudentGroup).",
            "params": 'Settings of the rule, as JSON (for example {"max": 2, "per": "day"}).',
            "hard": "Whether the rule must hold, or is only preferred and scored.",
            "weight": "How much a broken soft rule costs.",
            "active": "Untick to switch the rule off without deleting it.",
        },
    ),
    "Activities": (
        "The sessions to schedule: each row is one lecture, tutorial or lab that needs a time and (usually) a room.",
        {
            "code": "The activity's unique code, for example 6SENG005C-TUT-01.",
            "module": "The module the activity belongs to.",
            "kind": "What sort of session it is: LEC, TUT, LAB, SEM or your own.",
            "duration": "How many consecutive periods it lasts.",
            "start_pattern": "Which start pattern says when it may start.",
            "delivery": "in_person or online.",
            "room_type": "The kind of room it needs.",
            "room_count": "How many rooms it needs.",
            "template": "The template that generated this activity.",
            "groups": "A shortcut for typing the groups that attend, separated by ;.",
            "teachers": "A shortcut for the teachers, separated by ;.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Pins": (
        "Fixes an activity's time and/or rooms.",
        {
            "activity": "The activity to pin.",
            "day": "The day to fix it on.",
            "start_period": "The period it must start in.",
            "rooms": "The room or rooms to fix.",
            "source": "Who made the pin: user for yours (the default).",
        },
    ),
}
