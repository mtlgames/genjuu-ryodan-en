"""The findings in docs/re/ hold for the dump: tables, control codes, name tables, graphics blocks."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build
from textscan import TBL, cpu, decode, off

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")

# table, count, record size, engine, end of the strings (docs/re/text.md)
TABLES = [
    (0x82A0F3, 36, 2, "story", 0x82BF80), (0x82BF80, 5, 2, "story", 0x82C67C), (0x82C8CE, 37, 2, "story", 0x82CA50),
    (0x82CAA4, 31, 2, "story", 0x82CBEA), (0x82D979, 1, 2, "story", 0x82DB74), (0x859968, 76, 2, "menu", 0x85B2A4),
    (0x85B2A4, 35, 2, "menu", 0x85B654), (0x85B654, 26, 2, "menu", 0x85BCEA), (0x85BCEA, 16, 2, "menu", 0x85C099),
    (0x85C5F1, 63, 6, "menu", 0x85CBFC),
]
KNOWN_ODD = re.compile(r"\[C[0-4]\]")  # the tiny ユニットすう label, ♯ in the story font


@pytest.fixture(scope="module")
def rom():
    return build.ROM.read_bytes()


def word(rom, at):
    return rom[at] | rom[at + 1] << 8


@pytest.mark.parametrize("table,count,size,font,end", TABLES, ids=lambda v: f"{v:X}" if isinstance(v, int) else v)
def test_strings_fill_their_range(rom, table, count, size, font, end):
    starts = sorted({table & 0xFF0000 | word(rom, off(table) + i * size) for i in range(count)})
    assert starts[0] == table + count * size
    for start, following in zip(starts, starts[1:] + [end]):
        text, stop = decode(rom, off(start), font)
        assert cpu(stop) == following, f"{start:06X} {text}"
        assert "[" not in KNOWN_ODD.sub("", text), f"{start:06X} {text}"


def test_text_seen_on_screen(rom):
    assert decode(rom, off(0x82BF8A), "story")[0].startswith("剣と魔法の世界/ヴァルカンドラ‥‥/人間と幻獣たちが共存する/伝説の地")
    assert decode(rom, off(0x859A00))[0].startswith("魔力を生み出すマナリスや 敵の本拠地/を占領して 戦いを")


@pytest.mark.parametrize("at,width,index,name", [
    (0x848BF7, 5, 1, "たたかう"), (0x848C38, 8, 1, "こんぼう"), (0x84859F, 8, 6, "せいきし"),
    (0x8484AA, 8, 1, "ベロボルグ"), (0x848587, 4, 1, "ゆうわく"), (0x848A8F, 4, 3, "すなち"),
])
def test_name_tables(rom, at, width, index, name):
    field = rom[off(at) + width * index:off(at) + width * (index + 1)]
    assert "".join(TBL[c] for c in field.rstrip(b"\0")) == name


def test_surveyed_blocks_are_in_the_transfer_table(rom):
    table = off(0x8180ED)
    sources = {rom[table + i * 6 + 2] << 16 | word(rom, table + i * 6) for i in range(113)}
    survey = (ROOT / "docs" / "re" / "graphics.md").read_text("utf-8")
    blocks = {int(a + b, 16) for a, b in re.findall(r"^\| \$(\w\w):(\w{4}) \|", survey, re.M)}
    assert len(blocks) == 15
    assert blocks - sources == {0xBE8000}  # the logo is turned into mode 7 tiles by code
