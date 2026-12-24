"""script/*.json holds every text of the ROM, and its Japanese encodes back to the original bytes."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build
import script
import textrom
from textscan import off

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")
NOT_JAPANESE = {"attack_ranges", "label_name_entry_bottom"}  # tile codes without letters


@pytest.fixture(scope="module")
def rom():
    return build.ROM.read_bytes()


@pytest.fixture(scope="module")
def files():
    return {p.stem: json.loads(p.read_text("utf-8")) for p in script.SCRIPT.glob("*.json")}


def test_files_are_the_extraction(rom, files):
    """Same ids, slots and Japanese as a fresh extraction: nothing lost, nothing edited by accident."""
    facts = lambda entries: [(e["id"], e["slots"], e["jp"]) for e in entries]
    assert {n: facts(e) for n, e in files.items()} == {n: facts(e) for n, e in script.extract(rom).items()}


def test_japanese_encodes_to_the_original_bytes(rom, files):
    texts, seen = textrom.unpack(rom), set()
    for name, codec, found in script.groups(rom):
        for entry in files[name]:
            at = int(entry["id"], 16)
            assert codec.encode(entry["jp"]) == texts[at], entry
            seen.add(at)
    assert seen == set(texts)


def test_every_byte_has_a_letter(files):
    for name in files.keys() - NOT_JAPANESE:
        for entry in files[name]:
            assert not re.search(r"\[\w\w\]|\{\w+:0\}", entry["jp"]), entry


def test_text_ranges_are_covered(rom, files):
    """Each string or field starts where the one before it ends, from the table to the end of its range."""
    texts = textrom.unpack(rom)
    for table, count, size, _, end in textrom.TABLES:
        at = table + count * size
        for entry in files[script.NAMES[table]]:
            assert int(entry["id"], 16) == at
            at += len(texts[at]) + 1
        assert at == end
    # the name tables of bank $84 lie back to back, except for the type tables at 8572-8586
    spans = sorted((a, a + w * n) for a, w, n in textrom.FIELDS if a >> 16 == 0x84)
    gaps = [(stop, start) for (_, stop), (start, _) in zip(spans, spans[1:]) if start != stop]
    assert gaps == [(0x8484DA, 0x848587)]


def test_the_stats_screen_spells_the_units_alike(files):
    """The two unit name tables agree wherever both are katakana, which also proves tbl/bignames.tbl."""
    pairs = [(a["jp"], b["jp"]) for a, b in zip(files["units"], files["units_stats_screen"])]
    kana = [(a, b) for a, b in pairs if re.fullmatch(r"[ァ-ヶー]+", a)]
    assert len(kana) > 45
    assert all(a == b for a, b in kana)


def test_no_name_is_stored_twice(rom, files):
    """No name of 4 letters or more appears outside the extracted ranges."""
    known = [(off(t), off(end)) for t, _, _, _, end in textrom.TABLES]
    known += [(off(a), off(a) + w * n) for a, w, n in textrom.FIELDS]
    names = {e["jp"] for n in ("units", "attacks", "kingdoms", "commands", "terrain", "movement_types") for e in files[n]}
    found = []
    for name in sorted(n for n in names if len(n) >= 4):
        for hit in re.finditer(re.escape(script.MENU.encode(name)), rom):
            if not any(lo <= hit.start() < hi for lo, hi in known):
                found.append((name, hex(hit.start())))
    assert found == []
