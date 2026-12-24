"""The width gate and the flash detector catch what they are for."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools" / "debug")]

import build
import demo
import engine
import fit
from PIL import Image

BUDGETS = fit.boxes()


def errors(group, en, jp="あ"):
    return fit.check(BUDGETS, lambda: [("id", group, {"jp": jp, "en": en})])


def test_long_lines_and_extra_lines_are_named():
    assert not errors("status", "Asleep")
    assert "status has 38" in errors("status", "Fast asleep")[0]
    assert not errors("window_03", "End turn?")
    assert "4 lines" in errors("window_03", "a\\nb\\nc\\nd")[0]


def test_variables_count_as_their_widest_value():
    ruler = fit.Ruler(BUDGETS)
    digit = engine.width("0")
    assert ruler.line("{num:02DE0A}") == 3 * digit
    assert ruler.line("Yes{goto:05}No") == 40 + engine.width("No")
    assert ruler.line("{hi}ab{normal}") == engine.width("ab")
    cell = -(-engine.width("ab") // 8) * 8  # a colour starts in a new cell, and the space after it fills what is left
    assert ruler.line("ab{hi} ab{normal}") == cell + max(0, 4 - (cell - engine.width("ab"))) + engine.width("ab")
    assert ruler.line("{namepad:05FA08}") > 0


@pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")
def test_window_budgets_are_the_engine_s():
    pixels = fit.window_pixels(build.ROM.read_bytes())
    assert {g: BUDGETS[g][0] for g in pixels} == pixels


def test_a_single_odd_frame_is_a_flash():
    dark, light = (Image.new("RGB", demo.SIZE, c) for c in ("black", "white"))
    assert demo.flashes([dark, dark, light, dark, dark]) == [2]
    assert demo.flashes([dark, dark, light, light]) == []
