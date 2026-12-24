"""The parts of the debug tool that need no emulator: save edits and the scene list."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools" / "debug")]

import build

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")


def test_save_edit_touches_only_its_slot():
    import save
    data = bytearray(0x8000)
    data[0x600:0x610] = save.SIGNATURE
    data[save.SLOTS[1]] = 1
    before = bytes(data)
    save.edit(data, name="Ann", won=12, unlock=3, units=[1, 6, 12], days=9, total_days=300, no_battle=True)
    assert save.get(data, 1, "name") == bytes([0x41, 0x7D, 0x7D, 0, 0, 0, 0, 0])
    assert save.get(data, 1, "total_days") == bytes([0x2C, 1])
    assert save.get(data, 1, "maps")[:14] == bytes([0x83] * 12 + [5, 4])
    assert data[:0x610] == before[:0x610] and data[0x4000:] == before[0x4000:]
    with pytest.raises(SystemExit):
        save.edit(data, slot=2, won=1)


def test_signature_is_the_game_s():
    import save
    rom = build.ROM.read_bytes()
    assert rom[0x8A76:0x8A86] == save.SIGNATURE


def test_scene_list_is_well_formed():
    rows = [line.split("\t") for line in (ROOT / "tools/debug/scenes.tsv").read_text("utf-8").splitlines() if line[0] != "#"]
    assert all(len(row) == 3 and "=" in row[1] and row[2].isdigit() for row in rows)
    assert len({row[0] for row in rows}) == len(rows)
