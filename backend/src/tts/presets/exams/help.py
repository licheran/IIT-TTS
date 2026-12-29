"""What each table and column of the exams preset means (the app's info icons)."""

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
        "The days of the exam session.",
        {
            "code": "The date, written YYYY-MM-DD, for example 2026-06-01.",
            "label": "The text shown in grids, for example Mon 01 Jun.",
            "order": "The position in the session: 1 is the first day.",
        },
    ),
    "Sessions": (
        "The exam slots of a day, for example a morning and an afternoon session.",
        {
            "code": "A short name, for example AM.",
            "start": "When the session starts, HH:MM.",
            "end": "When it ends.",
            "order": "The position in the day: 1 is the first session.",
            "is_break": "True for a slot nothing may be scheduled in.",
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
    "Cohorts": (
        "The groups of candidates who sit exams together.",
        {
            "code": "The unique code of the cohort, for example BSC-CS-1.",
            "name": "A longer name.",
            "size": "How many candidates.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Halls": (
        "The rooms exams are held in.",
        {
            "code": "The unique code of the hall.",
            "name": "A longer name.",
            "capacity": "How many candidates the hall seats.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Invigilators": (
        "The staff who supervise exams.",
        {
            "code": "The unique code of the invigilator.",
            "name": "A longer name.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Papers": (
        "The exam papers, for example one for each module.",
        {
            "code": "The paper's unique code, for example CS101.",
            "name": "The title.",
            "minutes": "How long the paper lasts in minutes.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "Exams": (
        "The exams to schedule: each row is one sitting of one paper that needs a day, a session, a hall and invigilators.",
        {
            "code": "The exam's unique code, for example CS101-EXAM.",
            "paper": "The paper being sat.",
            "kind": "EXAM or PRACTICAL.",
            "duration": "How many consecutive sessions the exam takes.",
            "start_pattern": "Which start pattern says when it may start.",
            "invigilators": "How many invigilators it needs.",
            "cohorts": "A shortcut for typing the cohorts that sit it, separated by ;.",
            "tags": "Labels of the form key=value, separated by ;.",
        },
    ),
    "ExamCohorts": (
        "Says which cohorts sit which exam: one row per pair.",
        {
            "exam": "The exam.",
            "cohort": "The cohort that sits it.",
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
    "Pins": (
        "Fixes an exam's day and session, and/or its hall and invigilators.",
        {
            "exam": "The exam to pin.",
            "day": "The day to fix it on.",
            "start_period": "The session it must start in.",
            "resources": "The hall and/or invigilators to fix.",
            "source": "Who made the pin: user for yours (the default).",
        },
    ),
}
