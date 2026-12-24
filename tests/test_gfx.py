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


def test_no_japanese_bubble_left(roms):
    """The lettered tiles of the capture scene's bubbles: every copy in the ROM is redrawn, not only the listed ones."""
    rom, out = roms
    specs = [s for name, s in gfx.LABELS.items() if name.startswith("bubble_")]
    assert len(specs) == 32
    for spec in specs:
        block = gfx.BLOCKS[spec["block"]]
        for number in (t for line in spec["tiles"] for t in line):
            old = block.tile(rom, number)
            if old != block.tile(out, number):
                assert old not in out, f"{spec['block']} tile {number:02X}"


def test_bubbles_are_cleared(roms):
    """Without the English, a bubble is the same outline in every copy, whichever Japanese (説得 or マナクレ) stood in it."""
    outlines = {}
    for name, spec in gfx.LABELS.items():
        if name.startswith("bubble_"):
            old = gfx.picture(roms[0], gfx.BLOCKS[spec["block"]], spec, False)
            empty = gfx.redraw(old, {**spec, "text": ""})
            ink = {(x, y) for y, row in enumerate(empty) for x, v in enumerate(row) if v in spec["ink"]}
            assert ink == outlines.setdefault(name[-1], ink), name
    assert sorted(outlines) == ["0", "1", "4", "5"]


def test_survey_has_no_open_row():
    survey = (ROOT / "docs/re/graphics.md").read_text("utf-8").split("## Survey")[1].split("Not in need of work")[0]
    rows = [re.split(r"(?<!\\)\|", line)[1:-1] for line in survey.splitlines() if line.startswith("| $")]
    assert len(rows) == 21
    for row in rows:
        assert len(row) == 6 and row[5].strip(), row[0]
        for name in re.findall(r"`(\w+?)(?:_?\*)?`", row[5]):
            assert name in ("mark", "price_list") or any(k.startswith(name) for k in gfx.LABELS), f"{row[0]}: no label {name}"
