"""script.py: the game's text as script/*.json, and back to bytes for the build.

    python -X utf8 tools/script.py extract [--force]   write the files that are missing; --force rewrites all of them
                                                       and LOSES their English

One file per table of textrom.py. An entry is id (CPU address in the original), slots (the table indices that use it),
jp, en, and notes where the text is not what it seems. \\n is a line break, {name:ARGS} a control code (docs/re/text.md),
[XX] a byte without a letter."""
import json
import re
import sys
from pathlib import Path

import textrom
from tbl import Table
from textscan import ARGS, TBL, TBL_DIR, KANJI

SCRIPT = Path(__file__).resolve().parents[1] / "script"
NAMES = {
    0x82A0F3: "scenario", 0x82BF80: "openings", 0x82C8CE: "map_names", 0x82CAA4: "music_names", 0x82D979: "ending",
    0x859968: "unit_descriptions", 0x85B2A4: "attack_effects", 0x85B654: "tutorial", 0x85BCEA: "movement_descriptions",
    0x85C5F1: "windows",
    0x848BF7: "commands", 0x848C38: "attacks", 0x848587: "status", 0x8483BE: "attack_ranges", 0x8483EE: "movement_types",
    0x84859F: "units", 0x8484AA: "kingdoms", 0x84846E: "skills", 0x84882F: "units_stats_screen", 0x848A8F: "terrain",
    0x81EF88: "label_best_days", 0x81EF96: "label_days_world_map", 0x82D74D: "label_days_the_end",
    0xCFA7B4: "label_name_entry", 0xCFA7F4: "label_name_entry_bottom", 0x81DAA7: "label_skill",
    0x80ECBE: "label_units_gained",
}
CONTROLS = {
    "menu": {0xF0: "hi", 0xF1: "page", 0xF5: "str", 0xF6: "name", 0xF7: "choice", 0xF8: "normal", 0xF9: "usable",
             0xFA: "num", 0xFB: "glyph", 0xFC: "numpad", 0xFD: "namepad", 0xFE: "center"},
    "story": {0xFB: "player", 0xFE: "days"},
}
# C0: the two fonts differ. 78 and E3: kanji the menu font has twice, where the text uses the one-byte code.
OWN = {"menu": ["C0C1C2C3C4=ユニットすう", "78=魂", "E3=氷"], "story": ["C0=♯"]}
NOTES = {
    0x85C853: "ユニットすう is one tiny label squeezed into 5 cells",
    0xCFA7F4: "lower halves of the tiles of CFA7B4: the build has to derive them from its text",
}


def engine_table(font):
    kanji = sorted(KANJI[font].items(), reverse=True)  # menu: F4xx first, F2xx and F3xx draw the same page
    # A kanji the font has twice encodes to the first code listed: else the two-byte one, as the game's own text does.
    return Table(OWN[font] + [f"{c:04X}={v}" for c, v in kanji] + [f"{c:02X}={v}" for c, v in TBL.items()]
                 + ["FF=\\n"] + [f"{c:02X}={{{n}:{ARGS[font].get(c, 0)}}}" for c, n in CONTROLS[font].items()])


def tilemap_table(attribute):
    """Menu-font glyphs as tilemap words: the top tile, then the attribute byte."""
    words = {(c >> 4 << 5 | c & 15) | attribute << 8: v for c, v in TBL.items()}
    return Table([r"0000=\s"] + [f"{word.to_bytes(2, 'little').hex()}={v}" for word, v in words.items()])


MENU, STORY = engine_table("menu"), engine_table("story")
OF = {font: table for font, table in (("menu", MENU), ("story", STORY))}
OF_FIELD = {
    0x8483BE: Table([]),  # (1), (2-3): the screen loads its own tiles over these codes
    0x84882F: Table.load(TBL_DIR / "bignames.tbl"),
    0x81EF88: Table(["6E25=最", "6F25=短", "EB20=ク", "EC20=リ", "ED20=ア", "EE20=日", "EF20=数"]),  # own tiles
    0x81EF96: tilemap_table(0x24), 0x82D74D: tilemap_table(0x24), 0xCFA7B4: tilemap_table(0), 0xCFA7F4: Table([]),
}


def groups(rom):
    """(file name, table codec, {address: slots}) for every text of the ROM."""
    for table, count, size, font, _ in textrom.TABLES:
        slots = {}
        for i, start in enumerate(textrom.pointers(rom, table, count, size)):
            slots.setdefault(start, []).append(i)
        yield NAMES[table], OF[font], dict(sorted(slots.items()))
    for first, width, count in textrom.FIELDS:
        yield NAMES[first], OF_FIELD.get(first, MENU), {first + i * width: [i] for i in range(count)}


def extract(rom):
    """{file name: entries} with empty English."""
    texts = textrom.unpack(rom)
    return {name: [{"id": f"{at:06X}", "slots": slots, "jp": codec.decode(texts[at], 0, len(texts[at]))[0], "en": ""}
                   | ({"notes": NOTES[at]} if at in NOTES else {}) for at, slots in found.items()]
            for name, codec, found in groups(rom)}


def load(rom):
    """{address: bytes} for textrom.pack: the English where there is some, else the Japanese."""
    texts = {}
    for name, codec, _ in groups(rom):
        for entry in json.loads((SCRIPT / f"{name}.json").read_text("utf-8")):
            try:
                texts[int(entry["id"], 16)] = codec.encode(entry["en"] or entry["jp"])
            except ValueError as error:
                raise ValueError(f"script/{name}.json {entry['id']}: {error}") from None
    return texts


FOX = "The quick brown fox jumps over the lazy dog"


def marker(slot, jp, limit):
    """English for a text that has none yet: its table slot and a filler, line by line, with the codes that move or wait."""
    lines = []
    for i, line in enumerate(jp.split("\\n")):
        codes = "".join(re.findall(r"\{(?:choice|page|usable|normal|hi)\}", line))
        lines.append(codes + (f"({slot:02X}) {FOX}" if i == 0 else f"{i + 1}. {FOX[:20]}")[:limit])  # [25] would be a raw byte
    return "\\n".join(lines) if jp else ""


def english(rom, marked=False):
    """{file name: [bytes per table slot]} for engine.apply; marked: markers instead of all English."""
    from engine import CODEC, STORY  # engine.py takes its names from here
    texts = {}
    for name, _, _ in groups(rom):
        entries = json.loads((SCRIPT / f"{name}.json").read_text("utf-8"))
        font = "story" if name in STORY else "menu"
        slots = {}
        for entry in entries:
            for slot in entry["slots"]:
                en = entry["en"] if not marked else ""
                try:
                    slots[slot] = CODEC[font].encode(en or marker(entry["slots"][0], entry["jp"], 34 if font == "story" else 48))
                except ValueError as error:
                    raise ValueError(f"script/{name}.json {entry['id']}: {error}") from None
        texts[name] = [slots[i] for i in range(len(slots))]
    return texts


if __name__ == "__main__":
    if sys.argv[1:] not in (["extract"], ["extract", "--force"]):
        sys.exit(__doc__)
    from build import ROM  # here only: build.py imports this module
    SCRIPT.mkdir(exist_ok=True)
    for name, entries in extract(ROM.read_bytes()).items():
        path = SCRIPT / f"{name}.json"
        if path.exists() and "--force" not in sys.argv:
            print(f"kept  {path.name}")
            continue
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
        print(f"wrote {path.name}: {len(entries)}")
