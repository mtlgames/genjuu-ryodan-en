"""engine.py: put the English text engine (asm/), its fonts and all text into the ROM. Design: docs/re/english-engine.md.

The story fonts (banks $A0 and $AE), the kanji page of the menu font and the Japanese strings are free once every reader
goes through the engine: they hold the code, the glyphs, the pointer tables and the English."""
import subprocess
from pathlib import Path

import gfx
import textrom
from script import CONTROLS, NAMES
from tbl import Table
from textscan import ARGS, off

ROOT = Path(__file__).resolve().parents[1]
ASAR = ROOT / "tools" / "asar" / "asar.exe"
GEN = ROOT / "build" / "gen"

# --- codes. Digits must stay 60-69 (the engine and the game make them by OR #$60), 01-06 are the kingdoms.
CODES = {chr(c): c for c in range(0x20, 0x60) if not chr(c).isdigit()}
CODES |= {str(i): 0x60 + i for i in range(10)} | {chr(ord("a") + i): 0x70 + i for i in range(26)}
CODES |= {c: 0x8A + i for i, c in enumerate("“”’…—–")} | {"~": 0x91}  # ~ = one empty pixel, to place a text
SPACE_WIDTH = {"menu": 4, "story": 5}
FIGURE_SPACE = 0x6B  # as wide as a digit: pads numbers

# Cells of the original font whose kana and kanji nothing draws any more: the engine shows its letters there.
# 3E 3F (small マナ) and EC (日) are drawn by code beside numbers and stay.
POOL = [c for a, b in ((0x01, 0x32), (0x37, 0x3B), (0x46, 0x5E), (0x6C, 0x7F), (0x81, 0xB2), (0xB7, 0xC4),
                       (0xC6, 0xDE), (0xE2, 0xE7), (0xEA, 0xEB), (0xED, 0xEF)) for c in range(a, b + 1)]

# --- cells of each field the engine draws outside the windows, measured with the marker build (docs/boxes.tsv)
WIDTHS = {"TERRAIN_PANEL": 6, "UNIT_PANEL": 10, "SUMMON": 13, "UNIT_COLUMN": 10, "LIST_UNIT": 10, "LIST_STATE": 5, "SCENE": 11,
          "STATS": 9, "STATS_NAME": 18, "STATS_SKILL": 13, "BEST": 6, "ARMY": 8, "RESULT": 8, "INFO": 7, "UNITS_SIDE": 8, "PROMPT": 15, "LABEL": 7,
          "SLOT_NAME": 8, "SLOT_DAY": 7}
OTHER = {"X_LIST_STATE": 6, "PROMPT_AT": 0x5F72}
# Battle scene: the hearts (2x2 tiles) in the panel maps move one cell to the right on the left side and one to the left on
# the right side, so that a name has 9 cells and may run into the heart's transparent edge. (map, column, new column)
HEARTS = [(0xCF9AA0, 12, 13), (0xCF9AA0, 18, 17), (0xCF96A0, 18, 17)]

# --- windows: {frame: (cells, windows drawn in it)}, borders included; at most 128 cells a window. The frames in the middle of
# the screen are centred again, the others grow to the right.
PROMPTS = {  # their cursors (CURSORS) move with them
    0x0C: (14, (0x02, 0x04, 0x0B)), 0x1C: (15, (0x14,)),
    0x0D: (15, (0x03, 0x35)), 0x2A: (15, (0x25,)), 0x2B: (15, (0x20, 0x39)), 0x31: (15, (0x26, 0x33)),
    0x32: (15, (0x34,)), 0x34: (15, (0x38,)),
}
FRAMES = {0x14: (10, (0x0C,)), **PROMPTS}
CENTRED = {
    0x0E: (12, (0x06,)), 0x0F: (14, (0x09, 0x0A)), 0x15: (16, (0x0D,)), 0x16: (20, (0x0E, 0x1D)), 0x17: (22, (0x0F,)),
    0x18: (15, (0x10,)), 0x19: (24, (0x11,)), 0x1A: (26, (0x12,)), 0x1B: (26, (0x13,)), 0x1D: (23, (0x15, 0x1E)),
    0x1E: (16, (0x18, 0x2F)), 0x1F: (14, (0x16,)), 0x20: (17, (0x17, 0x1F)), 0x21: (16, (0x19,)), 0x22: (10, (0x1B,)),
    0x23: (12, (0x07, 0x3B)), 0x28: (11, (0x1C,)), 0x2C: (11, (0x1C,)),0x2D: (17, (0x21,)), 0x2E: (18, (0x22,)),
    0x2F: (15, (0x30,)), 0x29: (16, (0x23, 0x24)),
}
MENU_LINES = 0x09, 0x0A  # a cursor stands before these: not centred
FRAMES |= CENTRED
FRAMES |= {f: (10, (0x00, 0x08)) for f in (*range(0x00, 0x04), *range(0x10, 0x14))} | {f: (9, (0x1A,)) for f in range(0x24, 0x28)}
FRAMES |= {f: (14, (0x3C,)) for f in range(0x38, 0x3C)}  # in each corner of the map
RIGHT = {0x39: 0x2D, 0x3B: 0x2F}  # frames at the right edge, now from column $11, and their cursor: its x list was all $A0,
RIGHT_CURSOR = 0xB2DC, 0xB152     # shared with other menus; there is one of $80
CHOICES = 0x06, 0x21, 0x26, 0x27, 0x29  # cursors of Yes and No (two x each, used by nothing else): No moved with its button
CHOICE_SHIFT = 2  # cells: 7 + 8 instead of 5 + 5
CURSORS = {0x07: 0x0C, **dict.fromkeys(CHOICES, 0x0D)}  # cursor: a frame it stands in ($07 = "Resupply now / Set to Auto")
FRAME_COUNT = 0x3C  # 35-37 are empty
START = {0x0C: 1}  # windows whose text starts in another cell than the Japanese

# --- where things go
FONT, STORY_FONT, TABLES_AT, CODE_AT, CODE_END = 0xA08000, 0xA09000, 0xA0A000, 0xA0AE00, 0xA0C800  # the last $100 stay free for viewer.lua
SPACE = [(CODE_END, 0xA10000), (0xAE8000, 0xAECD00), (0xC4F040, 0xC50000),  # C4F040: the result block that gfx.py moved to B5E000-B5FFFF
         (0x82A0F3, 0x82C67C), (0x85A800, 0x85C099), (0x85C76B, 0x85CBFC),
         (0x99E800, 0x9A0000)]  # zeros, not proven free: only the long texts of the marker build get this far
FRAMES_AT, FRAMES_END = 0x859968, 0x85A800
FONT_TRANSFERS = (0x05, 0x2C, 0x33, 0x46, 0x47)  # records of $81:80ED that load the menu font
BIG_FONT = 0xC2B960  # stats screen: the unit name's own font; its digits and マナ stand from tile $160 on

POINTERS = {
    "WINDOW_PTRS": "windows", "UNIT_PTRS": "unit_descriptions", "MOVE_PTRS": "movement_descriptions",
    "EFFECT_PTRS": "attack_effects", "TUTORIAL_PTRS": "tutorial", "UNIT_PTRS_SHORT": "units", "ATTACK_PTRS": "attacks",
    "TERRAIN_PTRS": "terrain", "STATUS_PTRS": "status", "MOVE_TYPE_PTRS": "movement_types", "SKILL_PTRS": "skills",
    "COMMAND_PTRS": "commands", "RANGE_PTRS": "attack_ranges", "KINGDOMS": "kingdoms", "OPENING_PTRS": "openings",
    "SCENARIO_PTRS": "scenario", "MAP_PTRS": "map_names", "MUSIC_PTRS": "music_names", "ENDING_PTRS": "ending",
}
NAME_TYPES = ["COMMAND_PTRS", "ATTACK_PTRS", "STATUS_PTRS", "RANGE_PTRS", "RANGE_PTRS", "UNIT_PTRS_SHORT", "KINGDOMS"]
LABELS = ["label_best_days", "label_days_world_map", "label_days_the_end", "label_name_entry", "label_skill",
          "label_units_gained"]
SLOT_LABELS = ["Day ", "Cleared"]  # save slots, after LABELS: 日目 and クリア are tile numbers in the code at $81:A561 and $81:A5C0
STORY = {NAMES[table] for table, _, _, font, _ in textrom.TABLES if font == "story"}


def english(font):
    """The codec of `en`: letters, line breaks and the control codes the engine knows."""
    controls = dict(CONTROLS[font])
    args = dict(ARGS[font])
    if font == "menu":
        controls[0xF3], args[0xF3] = "goto", 1
    return Table([f"{v:02X}={k if k != ' ' else chr(92) + 's'}" for k, v in CODES.items()] + ["FF=\\n"]
                 + [f"{c:02X}={{{n}:{args.get(c, 0)}}}" for c, n in controls.items()])


CODEC = {font: english(font) for font in ("menu", "story")}


def glyphs(name):
    """{character: (advance, 16 row bytes)} of fonts/<name>.txt."""
    lines = (ROOT / "fonts" / f"{name}.txt").read_text("utf-8").split("\n")
    found = {}
    for i in range(0, len(lines) - 1, 17):
        code, width, _ = lines[i].split(" ", 2)
        found[chr(int(code, 16))] = int(width), bytes(int(r.translate(str.maketrans(".#", "01")), 2) for r in lines[i + 1:i + 17])
    return found


def trim(rows):
    """A letter of the monospaced story font moved to the left edge, with 2 pixels after it."""
    ink = 0
    for row in rows:
        ink |= row
    if not ink:
        return 0, rows
    left = 8 - ink.bit_length()
    return min(8, 8 - left - (ink & -ink).bit_length() + 1 + 2), bytes(row << left & 0xFF for row in rows)


def font_tables(rom):
    """{engine: (256 advances, 256 * 16 rows)}"""
    out = {}
    for name in ("menu", "story"):
        widths, rows = bytearray(256), bytearray(4096)
        for char, (width, data) in glyphs(name).items():
            code = CODES[char]
            if name == "story":
                width, data = trim(data)
            widths[code] = SPACE_WIDTH[name] if char == " " else width
            rows[code * 16:code * 16 + 16] = data
        out[name] = widths, rows
        widths[CODES["~"]] = 1
    widths, rows = out["menu"]
    widths[FIGURE_SPACE] = widths[CODES["0"]]
    for code in (0x6A, 0xE0, 0xE1, *range(0xF0, 0x100)):  # glyphs the windows take from RAM ({glyph:})
        at = off(0xB5C000) + ((code >> 4) * 32 + (code & 15)) * 16
        tiles = rom[at:at + 16] + rom[at + 256:at + 272]
        widths[code], rows[code * 16:code * 16 + 16] = 8, bytes(a | b for a, b in zip(tiles[::2], tiles[1::2]))
    return out


def width(text, font="menu"):
    """Pixels of a line without control codes."""
    return sum(ADVANCE[font][CODES[c]] for c in text)


class Space:
    """Hands out free ROM; equal strings share one place."""
    def __init__(self, out):
        self.out, self.free, self.seen = out, [list(s) for s in SPACE], {}
        for start, end in [(FONT, CODE_END), *SPACE]:  # nothing of the original may survive by accident
            out[off(start):off(end - 1) + 1] = bytes(end - start)

    def put(self, raw):
        if raw not in self.seen:
            for area in self.free:
                if area[0] + len(raw) <= area[1]:
                    break
            else:
                raise ValueError("no ROM space left for the English text")
            self.out[off(area[0]):off(area[0]) + len(raw)] = raw
            self.seen[raw] = area[0]
            area[0] += len(raw)
        return self.seen[raw]


def windows(rom, out):
    """Widen the frames ($81:982B: rows of tilemap words) and the records of the windows drawn in them ($85:C5F1)."""
    word = lambda at: int.from_bytes(rom[off(at):off(at) + 2], "little")

    def words(at):  # up to the closing 0
        found = []
        while word(at):
            found.append(word(at))
            at += 2
        return found

    pack = lambda values: b"".join(v.to_bytes(2, "little") for v in [*values, 0])
    data, seen, tops = bytearray(FRAME_COUNT * 2), {}, []

    def put(raw):
        if raw not in seen:
            seen[raw] = FRAMES_AT + len(data) & 0xFFFF
            data.extend(raw)
        return seen[raw]

    for f in range(FRAME_COUNT):
        if not word(0x81982B + 2 * f):
            tops.append(0)
            continue
        rows = [words(0x810000 | row) for row in words(0x810000 | word(0x81982B + 2 * f))]
        cells = FRAMES.get(f, (len(rows[0]),))[0]
        buttons = [row for row in rows if row[4:6] in ([0x2318, 0x2320], [0x23BD, 0x2321])]
        rows = [row[:4] + [row[3]] * (cells // 2 - 5) + row[4:9] + [row[8]] * (cells - cells // 2 - 5) + row[9:] if row in buttons else
                row[:-1] + [row[-2]] * (cells - len(row)) + row[-1:] for row in rows]
        assert not buttons or cells // 2 - 5 == CHOICE_SHIFT
        if cells * len(rows) > 128:
            raise ValueError(f"frame {f:02X}: {cells} x {len(rows)} cells, the game's list holds 128")
        tops.append(put(pack([put(pack(row)) for row in rows])))
        if f in CENTRED or f in PROMPTS:
            out[off(0x81973B) + 2 * f] = (32 - cells) // 2
        if f in RIGHT:
            out[off(0x81973B) + 2 * f] = 0x11
            at, (old, new) = 0x81B006 + 4 * RIGHT[f], RIGHT_CURSOR
            assert word(at) == old and word(0x810000 | new) == 0x80
            out[off(at):off(at) + 2] = new.to_bytes(2, "little")
    for i, f in CURSORS.items():
        at = 0x810000 | word(0x81B006 + 4 * i)
        assert word(at + 2) == word(at) + 40 * (i in CHOICES) and word(0x81B008 + 4 * i) == (at & 0xFFFF) + 4, f"cursor {i:02X}"
        moved = 8 * (out[off(0x81973B) + 2 * f] - rom[off(0x81973B) + 2 * f])
        for n in (0, 1):
            out[off(at) + 2 * n:off(at) + 2 * n + 2] = (word(at + 2 * n) + moved + 8 * CHOICE_SHIFT * (n and i in CHOICES)).to_bytes(2, "little")
    data[:FRAME_COUNT * 2] = pack(tops)[:-2]
    if FRAMES_AT + len(data) > FRAMES_END:
        raise ValueError(f"the window frames take {len(data)} bytes")
    out[off(FRAMES_AT):off(FRAMES_END)] = data.ljust(FRAMES_END - FRAMES_AT, b"\0")
    assert out[off(0x80E09F):off(0x80E0A9)] == bytes.fromhex("bf2b98818517e220a981")
    out[off(0x80E0A0):off(0x80E0A3)] = FRAMES_AT.to_bytes(3, "little")
    out[off(0x80E0A8)] = FRAMES_AT >> 16

    at = off(0x85C5F1) + 6 * 0x3E + 2  # stats screen, attack values: 3 cells to the left, like the texts above them
    out[at:at + 2] = (int.from_bytes(out[at:at + 2], "little") - 6).to_bytes(2, "little")
    for cells, ids in FRAMES.values():
        for i in ids:
            at = 0x85C5F1 + 6 * i
            row, column = divmod(word(at + 2) - 0x2F12, rom[off(at) + 5])
            out[off(at) + 2:off(at) + 4] = (0x2F12 + row * cells * 4 + START.get(i, column // 4) * 4).to_bytes(2, "little")
            out[off(at) + 5] = cells * 4


def centre(rom, texts):
    """The window texts, with pixels before the one-line messages that stand alone in a frame."""
    out = bytearray(rom)
    windows(rom, out)
    texts = list(texts)
    for cells, ids in CENTRED.values():
        for i in ids:
            if i in MENU_LINES or max(texts[i]) >= 0xF0:  # several lines, values
                continue
            at = off(0x85C5F1) + 6 * i
            column = (int.from_bytes(out[at + 2:at + 4], "little") - 0x2F12) % (cells * 4) // 4
            pad = cells * 4 - 8 * column - sum(ADVANCE["menu"][c] for c in texts[i]) // 2
            texts[i] = bytes([CODES["~"]]) * pad + texts[i]
    return texts


def label_strings(texts):
    return [texts[label][0] for label in LABELS] + [CODEC["menu"].encode(s) for s in SLOT_LABELS]


def apply(rom, texts):
    """The English ROM. texts: {file name: [bytes per table slot]}"""
    out = bytearray(rom)
    space, tables, defines = Space(out), bytearray(), {}
    fonts = font_tables(rom)
    out[off(FONT):off(FONT) + 4096], out[off(STORY_FONT):off(STORY_FONT) + 4096] = fonts["menu"][1], fonts["story"][1]

    def table(name, raw):
        defines[name] = TABLES_AT + len(tables) & 0xFFFF
        tables.extend(raw)

    table("WIDTHS", fonts["menu"][0])
    table("STORY_WIDTHS", fonts["story"][0])
    table("POOL", bytes(c in POOL for c in range(256)))
    table("TILES", b"".join(((c >> 4) * 32 + (c & 15)).to_bytes(2, "little") for c in range(256)))
    texts = texts | {"windows": centre(rom, texts["windows"])}
    for name, source in [*POINTERS.items(), ("LABEL_PTRS", None)]:
        strings = texts[source] if source else label_strings(texts)
        table(name, b"".join(space.put(s + b"\0").to_bytes(3, "little") for s in strings))
    table("NAME_TABLES", b"".join(defines[t].to_bytes(2, "little") for t in NAME_TYPES))
    if TABLES_AT + len(tables) > CODE_AT:
        raise ValueError("the pointer tables run into the code")
    out[off(TABLES_AT):off(TABLES_AT) + len(tables)] = tables

    windows(rom, out)
    for i, name in enumerate(texts["map_names"]):  # title card: the scroll that centres the name (word 1 of 2)
        at = off(0x8484DC) + i * 4
        out[at:at + 2] = (sum(fonts["story"][0][c] for c in name) // 2 - 128 & 0xFFFF).to_bytes(2, "little")
    for i in range(6):  # the game copies a kingdom's name into RAM: a code the engine draws as the whole name
        out[off(0x8484AA) + i * 8:off(0x8484AA) + i * 8 + 8] = bytes([i + 1]).ljust(8, b"\0")
    for panel, old, new in HEARTS:
        for row in (2, 3):
            at = off(panel) + 64 * row
            heart = rom[at + 2 * old:at + 2 * old + 4]
            assert heart == bytes([0x16 + 16 * (row - 2), 4, 0x17 + 16 * (row - 2), 4]), f"no heart in {panel:06X}"
            out[at + 2 * old:at + 2 * old + 4] = bytes(4)
            out[at + 2 * new:at + 2 * new + 4] = heart
    for i in FONT_TRANSFERS:
        at = off(0x8180ED) + i * 6
        assert out[at:at + 3] == b"\x00\xc0\xb5", f"transfer {i:02X} does not load the menu font"
        out[at:at + 3], out[at + 4:at + 6] = b"\0\0\x7f", b"\0\x20"
    # The End loads it in two halves by itself: LDA #bank ... LDY #address
    for at, address in ((0x82D5A6, 0xC000), (0x82D5B7, 0xD000)):
        assert out[off(at) + 1] == 0xB5 and out[off(at) + 6:off(at) + 8] == address.to_bytes(2, "little")
        out[off(at) + 1], out[off(at) + 7] = 0x7F, (address >> 8) - 0xC0
    out[off(BIG_FONT):off(BIG_FONT) + 0x160 * 16] = bytes(0x160 * 16)  # stats_name (asm/names.asm) draws the letters itself
    assert defines["STORY_WIDTHS"] == defines["WIDTHS"] + 0x100 and STORY_FONT == FONT + 0x1000, "put_code relies on it"

    gfx.apply(rom, out)
    defines |= {"FONT": FONT & 0xFFFF, "STORY_FONT": STORY_FONT & 0xFFFF, "CODE_AT": CODE_AT, "CODE_END": CODE_END,
                "FONT_PAGE": 0xC000, "FONT_PAGE_BANK": 0xB5, **{f"W_{k}": v for k, v in WIDTHS.items()}, **OTHER}
    GEN.mkdir(parents=True, exist_ok=True)
    (GEN / "layout.asm").write_text("".join(f"!{k} = ${v:X}\n" for k, v in defines.items()), "utf-8", newline="\n")
    work = GEN / "engine.sfc"
    work.write_bytes(out)
    run = subprocess.run([str(ASAR), "--fix-checksum=off", "--no-title-check", str(ROOT / "asm" / "main.asm"), str(work)],
                         capture_output=True, text=True, errors="replace")
    if run.returncode:
        raise ValueError("asar: " + run.stdout + run.stderr)
    return work.read_bytes()


ADVANCE = {}
for _name in ("menu", "story"):
    ADVANCE[_name] = {CODES[c]: (w if _name == "menu" else trim(r)[0]) for c, (w, r) in glyphs(_name).items()}
    ADVANCE[_name] |= {0x20: SPACE_WIDTH[_name], CODES["~"]: 1}
