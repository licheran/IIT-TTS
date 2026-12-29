"""Tables can be filled from first to last: no table needs a later one (P28.6, spec 03 §1)."""

from itertools import groupby

import pytest

from tts.core.sheets import Preset
from tts.presets import get_preset
from tts.presets.academic_weekly.preset import PRESET, PRESET_V2

PRESETS = {"academic 1": PRESET, "academic 2": PRESET_V2, "exams": get_preset("exams")}


@pytest.mark.parametrize("preset", PRESETS.values(), ids=PRESETS)
def test_a_column_refers_only_to_its_own_sheet_or_an_earlier_one(preset: Preset) -> None:
    order = [s.name for s in preset.sheets]
    late = [
        f"{sheet.name}.{column.name} -> {target}"
        for at, sheet in enumerate(preset.sheets)
        for column in sheet.columns
        for target in (*column.refs, *column.suggests)
        if target in order and order.index(target) > at
    ]
    assert late == []


def test_the_configured_sheets_are_in_the_sections_of_the_hierarchy() -> None:
    sheets = [s for s in PRESET_V2.sheets if s.target != "meta"]
    sections = {
        name: [s.name for s in found] for name, found in groupby(sheets, key=lambda s: s.section)
    }
    assert [name for name, _ in groupby(sheets, key=lambda s: s.section)] == list(sections)
    assert sections == {
        "Time": ["Days", "Periods", "StartPatterns"],
        "Places": ["Campuses", "Buildings", "Rooms"],
        "Academic structure": ["Universities", "Programmes", "Levels", "Modules", "Groups"],
        "Teaching": ["SessionTypes", "Session", "Teachers"],
        "Rules": ["Availability", "Constraints"],
    }
