"""Unpacking the text and packing it again gives the original ROM; the pointer writer follows a string that moves."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import bps
import build
import textrom
from textscan import off

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")


@pytest.fixture(scope="module")
def rom():
    return build.ROM.read_bytes()


def test_no_edits_give_the_original(rom):
    assert textrom.pack(rom, textrom.unpack(rom)) == rom


def test_checksum_writer_gives_the_original(rom):
    assert bps.snes_checksum(rom)[0] == rom


def test_pack_writes_every_text(rom):
    """Pack must not lean on bytes already in the ROM: wipe the strings, keep only the pointers."""
    wiped = bytearray(rom)
    for table, count, size, _, end in textrom.TABLES:
        wiped[off(table + count * size):off(end)] = b"\xAA" * (end - table - count * size)
    for first, width, count in textrom.FIELDS:
        wiped[off(first):off(first) + width * count] = b"\xAA" * (width * count)
    assert textrom.pack(bytes(wiped), textrom.unpack(rom)) == rom


@pytest.mark.parametrize("table,count,size,font,end", textrom.TABLES, ids=lambda v: f"{v:X}" if isinstance(v, int) else v)
def test_moved_strings_keep_their_slots(rom, table, count, size, font, end):
    texts = textrom.unpack(rom)
    before = textrom.pointers(rom, table, count, size)
    want = dict(texts)
    want[min(before)] = b"\x01"  # one letter: every later string moves up
    built = textrom.pack(rom, want)
    after, again = textrom.pointers(built, table, count, size), textrom.unpack(built)
    assert [again[p] for p in after] == [want[p] for p in before]
    assert len(set(before)) == 1 or max(after) < max(before)


def test_overflow_is_refused(rom):
    texts = textrom.unpack(rom)
    for at in (0x82BF8A, 0x848BF7):
        with pytest.raises(ValueError):
            textrom.pack(rom, texts | {at: texts[at] + b"\x01" * 6})
