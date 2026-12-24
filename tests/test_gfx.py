"""The graphics text (tools/gfx.py): the maps and tiles it writes show the English labels, and the survey has no open row."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import engine  # noqa: E402
import gfx  # noqa: E402


@pytest.fixture(scope="module")
def roms():
    if not build.ROM.exists():
        pytest.skip("no original ROM")
    rom = gfx.moved(build.ROM.read_bytes())
    out = bytearray(rom)
    gfx.apply(build.ROM.read_bytes(), out)
    return rom, bytes(out)


def test_labels_read_back(roms):
    rom, out = roms
    for name, spec in gfx.LABELS.items():
        if "table" in spec:
            continue
        block, maps = gfx.BLOCKS[spec["block"]], "cells" in spec
        want, got = gfx.redraw(gfx.picture(rom, block, spec, maps), spec), gfx.picture(out, block, spec, maps)
        if "limit" in spec:  # blank wood there comes from another block, which picture() reads as empty
            want = [[v or spec["paper"] for v in row] for row in want]
        assert got == want, name


def test_name_grid_types_what_it_shows(roms):
    out = roms[1]
    codes = out[gfx.off(gfx.GRID_CODES):][:100]
    letters = {c: char for char, c in engine.CODES.items()}
    assert ["".join(letters[c] for c in codes[10 * r + 10:10 * r + 20]) for r in range(7)] == gfx.GRID
    assert list(codes[:4]) == [0x20, 0xFD, 0xFE, 0xFF]


def test_survey_has_no_open_row():
    survey = (ROOT / "docs/re/graphics.md").read_text("utf-8").split("## Survey")[1].split("Not in need of work")[0]
    rows = [re.split(r"(?<!\\)\|", line)[1:-1] for line in survey.splitlines() if line.startswith("| $")]
    assert len(rows) == 17
    for row in rows:
        assert len(row) == 6 and row[5].strip(), row[0]
        for name in re.findall(r"`(\w+?)(?:_?\*)?`", row[5]):
            assert name in ("mark", "price_list") or any(k.startswith(name) for k in gfx.LABELS), f"{row[0]}: no label {name}"
