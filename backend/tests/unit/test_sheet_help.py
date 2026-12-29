"""Every table and column the application shows says what it means (P28.7)."""

import pytest

from tts.core.sheets import Preset
from tts.presets import get_preset
from tts.presets.academic_weekly.preset import PRESET, PRESET_V2

PRESETS = {"academic 1": PRESET, "academic 2": PRESET_V2, "exams": get_preset("exams")}


@pytest.mark.parametrize("preset", PRESETS.values(), ids=PRESETS)
def test_every_shown_table_and_column_has_a_help_sentence(preset: Preset) -> None:
    missing = []
    for sheet in preset.sheets:
        if sheet.export_only or sheet.hidden or sheet.import_only:
            continue
        if not sheet.help:
            missing.append(sheet.name)
        missing += [f"{sheet.name}.{c.name}" for c in sheet.columns if not c.help]
    assert missing == []
