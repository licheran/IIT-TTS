"""Choice labels, units and inherited values of the sheets (P28.10)."""

import pytest

from tts.core.sheets import Preset
from tts.presets import get_preset
from tts.presets.academic_weekly.preset import PRESET, PRESET_V2

PRESETS = {"academic 1": PRESET, "academic 2": PRESET_V2, "exams": get_preset("exams")}


@pytest.mark.parametrize("preset", PRESETS.values(), ids=PRESETS)
def test_every_choice_has_a_label(preset: Preset) -> None:
    for sheet in preset.sheets:
        for column in sheet.columns:
            assert tuple(v for v, _ in column.choice_labels) == column.choices


def test_a_blank_session_cell_takes_the_value_of_a_column_the_session_type_has() -> None:
    session = PRESET_V2.sheet("Session")
    session_types = PRESET_V2.sheet("SessionTypes")
    assert session is not None and session_types is not None
    inherited = [c for c in session.columns if c.inherits]
    assert [c.name for c in inherited] == [
        "start_pattern",
        "delivery",
        "room_type",
        "max_groups",
        "teachers",
        "weekly",
    ]
    for column in inherited:
        assert column.inherits == "session_type"
        assert session_types.column(column.name) is not None
