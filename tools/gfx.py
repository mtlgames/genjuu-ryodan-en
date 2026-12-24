"""gfx.py: English for the Japanese drawn as tiles (survey: docs/re/graphics.md). engine.py calls apply() on the ROM.

    python -X utf8 tools/gfx.py hist            colour numbers of each original label, to choose `ink`
    python -X utf8 tools/gfx.py preview OUT.png  every label, Japanese over English (needs Pillow; colours are not the game's)

A label is a rectangle of tilemap cells. Its picture is put together from the original tiles, the Japanese (colours `ink`) is
cleared, the English is drawn, and the result is cut into tiles again. Those go into tiles that only Japanese labels used, and
the map cells point to them. Labels without a map (`tiles`) are drawn by code from fixed tile numbers: they change in place."""
import sys
from collections import Counter
from pathlib import Path

FONTS = {}


def off(address):
    return (address >> 16 & 0x7F) * 0x8000 + (address & 0x7FFF)


# --- letters 4 pixels wide (own work), for captions that have 8 pixels of height: rows from the top of the capitals down
SMALL = {k: v.split("/") for k, v in {
    "A": ".##./#..#/#..#/####/#..#/#..#", "D": "###./#..#/#..#/#..#/#..#/###.", "M": "#...#/##.##/#.#.#/#...#/#...#/#...#",
    "R": "###./#..#/###./#.#./#..#/#..#", "U": "#..#/#..#/#..#/#..#/#..#/.##.",
    "a": "/.../.###/#..#/#..#/.###", "c": "/.../.##/#../#../.##", "e": "/.../.##./####/#.../.###",
    "g": "/.../.###/#..#/#..#/.###/...#/###.", "h": "#.../#.../###./#..#/#..#/#..#", "i": "#/./#/#/#/#", "l": "#/#/#/#/#/#",
    "n": "/.../###./#..#/#..#/#..#", "p": "/.../###./#..#/#..#/###./#.../#...", "s": "/.../.##/#../..#/##.",
    "t": ".#./.#./###/.#./.#./..#", "u": "/.../#..#/#..#/#..#/.###", "y": "/.../#..#/#..#/#..#/.###/...#/###.",
    ":": "././#/././#", " ": "..",
}.items()}
# "Mana" in the 16 pixels of the original マナ, and "Magic" for the status bar
TINY = {k: v.split("/") for k, v in {
    "M": "#..#/####/####/#..#/#..#/#..#", "a": "//.##/#.#/#.#/.##", "n": "//##./#.#/#.#/#.#",
    "g": "//.##/#.#/#.#/.##/..#/##.", "i": "#//#/#/#/#", "c": "//.##/#../#../.##",
}.items()}
# marks on a unit, 8x8: no English word fits (D4 allows no "SL"), so a picture: z z, a heart, a boulder
ICONS = {k: v.split("/") for k, v in {
    "sleep": "####/..#./.#..###/####.#./....###", "charm": ".##.##./#######/#######/.#####./..###../...#...",
    "stone": "..###../.#####./##.####/#######/#######/.#####.",
}.items()}
# capitals 5 and 4 pixels high, for the speech bubbles of the capture scene
CAPS5 = {k: v.split("/") for k, v in {
    "A": ".#./#.#/###/#.#/#.#", "I": "#/#/#/#/#", "J": "..#/..#/..#/#.#/.#.", "M": "#...#/##.##/#.#.#/#...#/#...#",
    "N": "#..#/##.#/#.##/#..#/#..#", "O": "###/#.#/#.#/#.#/###", "S": "###/#../###/..#/###", "U": "#.#/#.#/#.#/#.#/###",
    "!": "#/#/#/./#",
}.items()}
CAPS4 = {k: v.split("/") for k, v in {
    "A": ".#./#.#/###/#.#", "E": "###/##./#../###", "G": "###/#../#.#/###", "I": "#/#/#/#", "J": "..#/..#/#.#/.#.",
    "M": "#..#/####/####/#..#", "N": "#..#/##.#/#.##/#..#", "O": "###/#.#/#.#/###", "V": "#.#/#.#/#.#/.#.", " ": "",
}.items()}
PIXEL = {"small": SMALL, "tiny": TINY, "caps5": CAPS5, "caps4": CAPS4}


def glyph(font, char):
    """(advance, [(x, y)]) with y = 0 at the top of the 16-pixel line, or of the capitals in the small fonts."""
    if font in PIXEL:
        rows = PIXEL[font][char]
        return max(map(len, rows)) + 1, [(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "#"]
    if font not in FONTS:
        import engine  # engine imports this module too
        found = engine.glyphs(font)
        FONTS[font] = {c: (engine.SPACE_WIDTH[font], b"") if c == " " else engine.trim(r) if font == "story" else (w, r)
                       for c, (w, r) in found.items()}
    advance, rows = FONTS[font][char]
    return advance, [(x, y) for y, row in enumerate(rows) for x in range(8) if row << x & 0x80]


def words():
    """{(size, words): rows} of fonts/display.txt."""
    if "display" not in FONTS:
        found = FONTS["display"] = {}
        for line in (Path(__file__).resolve().parents[1] / "fonts/display.txt").read_text("utf-8").splitlines():
            if line[0].isdigit():
                size, text = line.split(" ", 1)
                rows = found[int(size), text] = []
            else:
                rows.append(line)
    return FONTS["display"]


def lettering(text, font, bold=0, track=0, thin=()):
    """(width, {(x, y)}) of one line; `bold` repeats every stroke that many pixels to the right, the letters at the places
    `thin` lose their middle column. A number as font = that size of the display words."""
    pen, ink = 0, set()
    if font == "icons" or isinstance(font, int):
        rows = ICONS[text] if font == "icons" else words()[font, text]
        return len(rows[0]), {(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "#"}
    for i, char in enumerate(text):
        advance, dots = glyph(font, char)
        if i in thin:
            advance, dots = advance - 1, [(x - (x > 2), y) for x, y in dots if x != 2]
        ink |= {(pen + x + b, y) for x, y in dots for b in range(bold + 1)}
        pen += advance + bold + track
    return max(x for x, _ in ink) + 1, ink


# --- tiles
def decode(data, bpp):
    """8 rows of 8 colour numbers."""
    planes = [(p // 2 * 16 + p % 2, 1 << p) for p in range(bpp)]
    return [[sum(v for at, v in planes if data[at + 2 * y] << x & 0x80) for x in range(8)] for y in range(8)]


def encode(rows, bpp):
    out = bytearray(8 * bpp)
    for y, row in enumerate(rows):
        for x, v in enumerate(row):
            for p in range(bpp):
                if v >> p & 1:
                    out[p // 2 * 16 + p % 2 + 2 * y] |= 0x80 >> x
    return bytes(out)


BLANK = [[0] * 8] * 8  # a cell of another block, always an empty one


class Block:
    """Tiles at `address` in the ROM; the maps call its first one `base`. `source` = (original address, its tiles, transfer
    record): the block moved to free ROM, to fill the rest of the VRAM that the game reserves for it."""
    def __init__(self, address, count, bpp, base=0, spare=(), source=None):
        self.address, self.count, self.bpp, self.base, self.spare, self.source = address, count, bpp, base, spare, source

    def __contains__(self, number):
        return 0 <= number - self.base < self.count

    def at(self, number):
        return off(self.address) + (number - self.base) * 8 * self.bpp

    def tile(self, rom, number):
        return rom[self.at(number):self.at(number) + 8 * self.bpp]


BLOCKS = {
    "army": Block(0xB98000, 0x1E0, 4, spare=(0x29, 0x5A, 0x6A, 0xA7, *range(0xB4, 0xB8), *range(0x155, 0x15C), 0x161, 0x165,
                                             *range(0x168, 0x16C), 0x171, *range(0x177, 0x17C))),
    "settings": Block(0xB38000, 0x240, 4, spare=(0x81, 0x8E, 0x8F, 0x91, 0x9E, 0x9F, 0xAE, 0xAF, 0xB5, 0xC5, 0xE1,
                                                     *range(0xF3, 0xF6), *range(0x103, 0x106), *range(0x114, 0x11B),
                                                     0x12C, 0x12E, 0x12F, 0x177, 0x17F, 0x181, 0x18B, *range(0x1A7, 0x1AA),
                                                     *range(0x1AC, 0x1B0), *range(0x1BC, 0x1C0), *range(0x1C1, 0x1CA), *range(0x229, 0x230),
                                                     *range(0x239, 0x240))),
    "commands": Block(0xC3E600, 0xC0, 4),
    "battle": Block(0xC48000, 0xC0, 4, 0x100),
    # the original ends with its bank: from tile 7E on the transfer reads nothing
    "result": Block(0xB5E000, 0xA0, 4, spare=range(0x80, 0xA0), source=(0xC4F040, 0x7E, 0x81825B)),
    "units": Block(0xA9DEE0, 0x100, 4, spare=(*range(0x62, 0x68), 0x72, 0x73, *range(0x81, 0x84), 0x9B, 0x9F, 0xAB, 0xAF, 0xBE, 0xBF)),
    "info": Block(0xCF91E0, 0x50, 2, 0x280),
    "clear": Block(0xB7FBE0, 0x40, 2, 0xC0),
    "banners": Block(0xC98000, 0x80, 4),
    "title": Block(0xCF8C20, 0x80, 4),
    "boards": Block(0xBDBFA0, 0x100, 4, 0x100),
    "price": Block(0xC2D200, 0x12, 2),  # beside the digits of the unit-name font
    "price_list": Block(0xB5C6E0, 0x12, 2),  # menu font
    "days_out": Block(0xB5DCC0, 0x11, 2),  # menu font, 日
    "name": Block(0xCFAAA0, 0x40, 2, 0xC0, spare=(*range(0xE3, 0xE8), *range(0xF3, 0xF8))),
}
# speech bubbles of the capture scene, one copy for every unit that can capture: 16x16 sprites side by side, two puffs
# without text in the middle
JOIN_US = 0xFBA340, 0xFBB640, 0xFBBFC0, 0xFBC940, 0xFBD2C0  # 説 得, large and small
GIVE_MANA = 0xF6FC40, 0xFB99C0, 0xFBACC0  # マナ クレ
BLOCKS |= {f"bubbles_{at:06X}": Block(at, 0x1C, 4) for at in JOIN_US + GIVE_MANA}


def cells(base, row, column, width, height=2):
    """Map addresses of a rectangle; base = the map's first cell."""
    return [[base + 0x40 * (row + r) + 2 * (column + c) for c in range(width)] for r in range(height)]


def label(block, base, row, column, width, text, height=2, **how):
    return {"block": block, "cells": cells(base, row, column, width, height), "base": base, "text": text, **how}


# how: font, bold, track, ink (colours of the Japanese), color (of the English, default ink[0]), paper (colour under the ink;
# "diagonal" = a gradient that runs along x + y, "row" = a painted background), x (default: centred; negative: from the right edge), y, keep (rows from
# here down stay as they are), top (rows above it too), only (x range that is cleared), line (y, colour, from, to: an underline to draw),
# copies (other maps with the same cells: only cells equal to the original's change), page (the game lights the button up by
# writing the high bytes of its cells: bit 8 of the tile numbers has to stay), limit (from this tile on the map shows another
# block), look (attributes for cells that were blank), plain (colour, map word: a cell of that colour alone is that word, whose
# tile belongs to another block; tiles that look the same in this block may be ones the game draws numbers into)
MENU = {"ink": (6,), "paper": 2, "x": 0}
SLOT = {"ink": (3, 4), "bold": 1, "page": 0}
CAPTION = {"copies": (0xCCE000, 0xCF8620), "keep": 14}
SETTING = {"ink": (15,), "paper": 13, "x": 0}
BUTTON = {"ink": (3, 4), "font": "story", "bold": 2, "track": -1, "paper": "diagonal", "page": 1}
COMMAND = {"ink": (7,)}
HUD = {"ink": (15, 4), "font": "tiny", "y": 0, "paper": "row", "plain": (1, 0x2010), "look": 0x3000,
       "copies": (0xCFA0E0,)}  # the map with the unit panel
INFO = {"ink": (3,), "font": "small", "x": 4, "y": 5}  # clear of the flag: no room for the colons of the Japanese
RING = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)]
WOOD = {"paper": 2, "face": (0xC, 0xC, 0xD, 0xE, 0xF), "rim": (0xA, ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (2, 2)))}
BOARD = {"block": "boards", **WOOD}
RESULT = {"block": "banners", "paper": 0}
BROWN = {"face": (0xB, 0xA, 9), "rim": (6, RING)}


def tiles(first, width, height):
    return [[first + 16 * y + x for x in range(width)] for y in range(height)]


LABELS = {
    # army screen and save slots
    "army_title": label("army", 0xCDA000, 2, 8, 11, "Summon List", bold=1, ink=(1,), paper="diagonal"),
    "army_recruit": label("army", 0xCDA800, 18, 4, 7, "Recruit", **MENU),
    "army_deploy": label("army", 0xCDA800, 20, 4, 7, "Deploy", **MENU),
    "army_save": label("army", 0xCDA800, 22, 4, 7, "Save", **MENU),
    "army_stats": label("army", 0xCDA800, 24, 4, 7, "Unit Stats", **MENU),
    "slot_continue": label("army", 0xCD9800, 21, 5, 10, "Continue", **SLOT),
    "slot_copy": label("army", 0xCD9800, 21, 17, 10, "Copy Save", **SLOT),
    "slot_new": label("army", 0xCD9800, 25, 5, 10, "New Game", **SLOT),
    "slot_erase": label("army", 0xCD9800, 25, 17, 10, "Erase Save", x=9, **SLOT),  # clear of the cursor
    # controls, settings, "save and stop"
    "controls": label("settings", 0xCCE800, 2, 10, 12, "Controls", 3, ink=(1,), font="story", bold=2, y=4,
                      copies=(0xCCE000, 0xCF8620)),
    "key_l": label("settings", 0xCCE800, 6, 0, 12, "Cursor to Castle", ink=(5, 6), x=7, line=(14, 15, 7, 16), y=0, **CAPTION),
    "key_y": label("settings", 0xCCE800, 6, 14, 3, "Map", ink=(3,), x=0, y=0, **CAPTION),
    "key_r": label("settings", 0xCCE800, 6, 21, 7, "Next Unit", ink=(5, 6), x=0, y=0, **CAPTION),
    "key_x": label("settings", 0xCCE800, 9, 22, 7, "Menu", ink=(7,), x=-1, y=0, **CAPTION),
    "key_a": label("settings", 0xCCE800, 13, 26, 2, "OK", ink=(9,), x=0, y=0, **CAPTION),
    "key_b": label("settings", 0xCCE800, 16, 24, 5, "Cancel", ink=(11,), x=0, line=(14, 15, 16, 34), y=0, **CAPTION),
    "key_pad": label("settings", 0xCCE800, 16, 0, 9, "Move Cursor", ink=(5, 6), x=7, line=(14, 15, 7, 16), y=0, **CAPTION),
    "key_select": label("settings", 0xCCE800, 19, 3, 8, "View Stats", ink=(5,), x=0, line=(14, 5, 0, 24), y=0, **CAPTION),
    "key_start": label("settings", 0xCCE800, 19, 20, 6, "Controls", ink=(5, 6, 15), x=0, line=(14, 15, 32, 44), y=0, **CAPTION),
    "button_save": label("settings", 0xCCD800, 24, 4, 6, "Save", 3, **BUTTON),
    "button_setup": label("settings", 0xCCD800, 24, 13, 6, "Setup", 3, **BUTTON),
    "set_anime": label("settings", 0xCCE000, 11, 10, 8, "Animation", **SETTING),
    "set_hex": label("settings", 0xCCE000, 13, 10, 8, "Hex Grid", **SETTING),
    "set_music": label("settings", 0xCCE000, 15, 10, 8, "Music", **SETTING),
    "set_speed": label("settings", 0xCCE000, 17, 10, 8, "Speed", **SETTING),
    "stop_1": label("settings", 0xCF8620, 11, 11, 11, "Save the game", x=0, ink=(15,), paper=13),
    "stop_2": label("settings", 0xCF8620, 13, 11, 11, "and quit?", x=0, ink=(15,), paper=13),
    "stop_yes": label("settings", 0xCF8620, 16, 10, 4, "Yes", x=11, ink=(15,), paper=13),
    "stop_no": label("settings", 0xCF8620, 16, 17, 4, "No", x=14, ink=(15,), paper=13),
    # battle map
    "summon": label("commands", 0xCFA2A0, 1, 2, 6, "Summon", **COMMAND),
    "resupply": label("commands", 0xCFA2A0, 1, 8, 6, "Resupply\nAll", font="small", y=2, pitch=8, **COMMAND),
    "info": label("commands", 0xCFA2A0, 1, 14, 6, "Info", **COMMAND),
    "units": label("commands", 0xCFA2A0, 4, 2, 6, "Units", **COMMAND),
    "save": label("commands", 0xCFA2A0, 4, 8, 6, "Save", **COMMAND),
    "end": label("commands", 0xCFA2A0, 4, 14, 6, "End", **COMMAND),
    # between a number of five digits and the frame with the name of the unit under the cursor, which hides what is further left
    "mana": label("battle", 0xCFA4E0, 4, 23, 4, "Mana", 1, x=8, **HUD),
    "magic": label("battle", 0xCFA4E0, 5, 23, 4, "Magic", 1, x=8, **HUD),
    # 1日 = "Day 1"; the second map is the one with the unit panel
    "day": label("commands", 0xCFA2A0, 2, 26, 2, "Day", 1, ink=(15,), font="small", x=2, y=0, look=0x2800, copies=(0xCF9EA0,)),
    "day_after": label("commands", 0xCFA2A0, 2, 30, 1, "", 1, ink=(15,), copies=(0xCF9EA0,)),
    **{block: {"block": block, "tiles": tiles(0, 2, 2), "text": "Mana", "font": "tiny", "ink": ink, "x": 0, "y": 9}
       for block, ink in (("price", (1,)), ("price_list", (3,)))},
    "days_out": {"block": "days_out", "tiles": [[0], [0x10]], "text": "", "ink": (1, 2, 3)},  # after "Days Out 99"
    # marks on a unit: asleep, charmed, turned to stone
    **{f"mark_{block}_{text}": {"block": block, "tiles": [[first + i]], "text": text, "font": "icons", "ink": (15,), "x": 0}
       for block, first in (("battle", 0x162), ("units", 0x0A)) for i, text in enumerate(ICONS)},
    # map info
    "info_left": label("info", 0xCCC000, 4, 14, 4, "Left", ink=(3,)),
    **{f"info_{name}{side}": label("info", 0xCCC000, row, column, 5, text, thin=thin, **INFO)
       for side, column in enumerate((4, 23)) for name, row, text, thin in (("units", 4, "Units", ()), ("stones", 6, "Manaliths", (2,)))},
    **{f"info_{name}{side}": label("info", 0xCCC000, row, column, 4, text, 1, y=0, font="small", ink=(3,), x=2)
       for side, column in enumerate((2, 21)) for name, row, text in (("mana", 8, "Mana"), ("magic", 9, "Magic"))},
    **{f"set_{i}": label("settings", 0xCCE000, row, 18, 4, text, **{**SETTING, "thin": thin})
       for i, (row, text, thin) in enumerate(((11, "ON", ()), (13, "ON", ()), (15, "Stereo", (0, 5)), (17, "Fast", ())))},
    # the values the settings screen writes itself: 4 cells of the upper row, the lower one is $10 tiles further on
    **{f"value_{i}": {"block": "settings", "table": 0x81E08A + 8 * i, "text": text, "thin": thin, **SETTING}
       for i, (text, thin) in enumerate((("ON", ()), ("OFF", ()), ("Stereo", (0, 5)), ("Mono", ()), ("Fast", ()), ("Slow", ())))},
    # battle result
    "summoned": label("result", 0xCD8800, 8, 12, 8, "Summoned", ink=(5,), y=-3),
    "survivors": label("result", 0xCD8800, 10, 12, 8, "Survivors", ink=(5,), y=-3),
    "spent": label("result", 0xCD8800, 12, 12, 8, "Mana Spent", ink=(5,), y=-3),
    "days": {"block": "clear", "tiles": [[0xEB, 0xEC, 0xED, 0xEE, 0xEF], [0xFB, 0xFC, 0xFD, 0xFE, 0xFF]], "text": "Days", "x": 0,
             "ink": (1,)},
    "win": {"tiles": tiles(0, 9, 3), "text": "WIN!!", "font": 26, "face": (2, 3, 4, 5), "rim": (1, RING), **RESULT},
    "draw": {"tiles": [[*range(r + 9, r + 16), *side] for r, side in ((0, (0x30, 0x31)), (16, (0x40, 0x41)), (32, (0x32, 0x33)))],
             "text": "Draw", "font": 26, **BROWN, **RESULT},
    "draw_rest": {"tiles": [[0x42, 0x43]], "text": "", **BROWN, **RESULT},
    "lose": {"tiles": tiles(0x34, 4, 2), "text": "Lose", "font": "menu", "bold": 1, **BROWN, **RESULT},
    # title: the kana between the kanji of the logo; mode select
    "title": {"block": "title", "tiles": tiles(0, 14, 2), "text": "Genjuu Ryodan", "font": 16, "x": 0, "paper": 0, "face": (1, 1, 2),
              "rim": (3, ((1, 0),))},
    "board_story_1": {"tiles": tiles(0x1A0, 12, 5), "text": "Genjuu", "font": 28, "x": 6, "y": 11, **BOARD},  # clear of the cursor
    "board_story_2": {"tiles": [[*range(0x10C + r, 0x110 + r), *range(0x15C + r, 0x160 + r), *range(0x1AC + r, 0x1B0 + r)]
                                for r in range(0, 0x50, 0x10)], "text": "Ryodan", "font": 28, "y": 1, "x": 1, **BOARD},
    "board_story_rest": {"tiles": [[*range(0x1F0, 0x1FD)]], "text": "", **BOARD},
    "board_free": {"tiles": tiles(0x160, 12, 4), "text": "Free Play", "font": 22, **BOARD},
    "board_side": {"tiles": tiles(0x110, 12, 5), "text": "Side Story", "font": 20, **BOARD},
    "name_a": label("name", 0xCFA6A0, 5, 24, 3, "OK", ink=(3,), x=-1),
    "name_b": label("name", 0xCFA6A0, 7, 24, 3, "Back", ink=(3,), x=-1),
    "board_rules": label("army", 0xCCF000, 10, 17, 12, "Tutorial", 5, font=22, page=0, limit=0x100, **WOOD),
    # unit list
    "list_units": label("units", 0xCCB800, 2, 15, 8, "Units:", x=-1, ink=(15,)),
    "list_ready": label("units", 0xCCB800, 4, 15, 8, "Yet to Act:", x=-1, ink=(15,)),
    "list_status": label("units", 0xCCB800, 6, 26, 5, "Status", x=0, ink=(15,)),
    "list_unused": {"block": "units", "tiles": [[0x76, 0x77]], "text": "", "ink": (7,)},  # フルヤ, on no known screen
    # capture scene: sprite 0 and 1 are the large bubbles, 4 and 5 the small ones
    **{f"bubble_{at:06X}_{i}": {"block": f"bubbles_{at:06X}", "tiles": tiles(2 * i, 2, 2), "text": text, "font": font, "x": x, "y": y,
                                "top": 3 + i // 4, "keep": 13, "only": (3 + i // 5, 12 - (i > 1)), "ink": (4, 3), "paper": 1, **how}
       for sets, texts in ((JOIN_US, ((0, "JO\nIN", "caps5", 4, 2, {"pitch": 6}), (1, "US!", "caps5", 3, 5, {}),
                                      (4, "JO\nIN", "caps4", 4, 4, {"pitch": 5}), (5, "US", "caps5", 4, 6, {}))),
                           (GIVE_MANA, ((0, "MA\nNA", "caps5", 3, 2, {"pitch": 6}), (1, "GI\nVE", "caps4", 4, 3, {"pitch": 5}),
                                        (4, "MA\nNA", "caps4", 3, 4, {"pitch": 5}), (5, " GI\nVE", "caps4", 4, 3, {"pitch": 5}))))
       for at in sets for i, text, font, x, y, how in texts},
}


def picture(rom, block, spec, maps=True):
    """The label's colour numbers, row by row."""
    rows = []
    if "table" in spec:
        return [[spec["paper"]] * 32 for _ in range(16)]
    for line in spec["cells"] if maps else spec["tiles"]:
        tiles = []
        for cell in line:
            word = int.from_bytes(rom[off(cell):off(cell) + 2], "little") if maps else cell
            other = [[spec["plain"][0]] * 8] * 8 if "plain" in spec else BLANK
            pixels = decode(block.tile(rom, word & 0x3FF), block.bpp) if word & 0x3FF in block else other
            if word & 0x4000:
                pixels = [row[::-1] for row in pixels]
            tiles.append(pixels[::-1] if word & 0x8000 else pixels)
        rows += [[v for tile in tiles for v in tile[y]] for y in range(8)]
    return rows


def poster(old, spec):
    """Display lettering on plain `paper`: `face` = its colours from top to bottom, `rim` = (colour, places it is drawn at)."""
    height, width = len(old), len(old[0])
    new = [[spec["paper"]] * width for _ in range(height)]
    if not spec["text"]:
        return new
    w, dots = lettering(spec["text"], spec["font"], spec.get("bold", 0))
    top, bottom = min(y for _, y in dots), max(y for _, y in dots)
    x0, y0 = spec.get("x", (width - w) // 2), spec.get("y", (height - bottom + top - 1) // 2) - top
    color, places = spec["rim"]
    for x, y in dots:
        for dx, dy in places:
            assert 0 <= x0 + x + dx < width and 0 <= y0 + y + dy < height, f"{spec['text']!r} does not fit"
            new[y0 + y + dy][x0 + x + dx] = color
    face = spec["face"]
    for x, y in dots:
        step = 2 * (y - top) * len(face) // (bottom - top + 1)  # every second band mixes two colours
        new[y0 + y][x0 + x] = face[min(len(face) - 1, (step + (step & (x + y) & 1)) // 2)]
    return new


def redraw(old, spec):
    if "face" in spec:
        return poster(old, spec)
    height, width = len(old), len(old[0])
    ink, paper = spec["ink"], spec.get("paper", 0)
    x0, x1 = spec.get("only", (0, width))
    floor = spec.get("keep", height)
    new = [row[:] for row in old]
    for y in range(spec.get("top", 0), floor):
        for x in range(x0, x1):
            if old[y][x] in ink:
                new[y][x] = near(old, ink, x, y, paper == "diagonal") if isinstance(paper, str) else paper
    lines = spec["text"].split("\n")
    font = spec.get("font", "menu")
    pitch = spec.get("pitch", 8)
    for n, text in enumerate(lines):
        w, dots = lettering(text, font, spec.get("bold", 0), spec.get("track", 0), spec.get("thin", ())) if text else (0, ())
        x = spec.get("x", (width - w) // 2)
        x = width - w + x + 1 if x < 0 else x
        y = spec.get("y", (height - 16) // 2 if font in ("menu", "story") else 1) + n * pitch
        assert x >= 0 and x + w <= width, f"{text!r}: {w} pixels from {x}, the label has {width}"
        for dx, dy in dots:
            new[y + dy][x + dx] = spec.get("color", ink[0])
    if "line" in spec:
        y, color, a, b = spec["line"]
        new[y][a:b] = [color] * (b - a)
    return new


def near(old, ink, x, y, diagonal):
    """The closest colour that is not ink, on the diagonal or in the row."""
    for d in range(1, 24):
        for s in (d, -d):
            row = y - s * diagonal
            if 0 <= row < len(old) and 0 <= x + s < len(old[0]) and old[row][x + s] not in ink:
                return old[row][x + s]
    raise ValueError(f"no paper near {x},{y}")


def cut(new, bpp):
    return [[encode([row[x:x + 8] for row in new[y:y + 8]], bpp) for x in range(0, len(new[0]), 8)] for y in range(0, len(new), 8)]


def moved(rom):
    """The ROM with the blocks that have a `source` at their new address."""
    rom = bytearray(rom)
    for block in BLOCKS.values():
        if block.source:
            address, tiles, record = block.source
            assert rom[off(record):off(record) + 3] == address.to_bytes(3, "little"), f"{record:06X} does not load {address:06X}"
            size, at = 8 * block.bpp, block.at(block.base)
            rom[at:at + block.count * size] = rom[off(address):off(address) + tiles * size].ljust(block.count * size, b"\0")
    return bytes(rom)


def apply(rom, out):
    rom = moved(rom)
    for block in BLOCKS.values():
        if block.source:
            start, end, record = block.at(block.base), block.at(block.base + block.count), off(block.source[2])
            out[start:end], out[record:record + 3] = rom[start:end], block.address.to_bytes(3, "little")
    name_entry(out)
    word = lambda at: int.from_bytes(rom[off(at):off(at) + 2], "little")
    for name, block in BLOCKS.items():
        mapped = sorted((s for s in LABELS.values() if s["block"] == name and "cells" in s), key=lambda s: "page" not in s)
        fixed = [s for s in LABELS.values() if s["block"] == name and "tiles" in s]
        held = {t & 0x3FF for s in fixed for line in s["tiles"] for t in line}
        used = {word(c) & 0x3FF for s in mapped for line in s["cells"] for c in line if word(c) & 0x3FF in block}
        tabled = [s for s in LABELS.values() if s["block"] == name and "table" in s]
        used |= {(word(s["table"] + 2 * c) & 0x3FF) + low for s in tabled for c in range(4) for low in (0, 16)}
        # one-coloured tiles serve the rest of the screen too, and so do the tiles that a map shows beside its labels
        inside = {c - s["base"] + base for s in mapped for line in s["cells"] for c in line for base in (s["base"], *s.get("copies", ()))}
        beside = {word(base + i) & 0x3FF for s in mapped for base in (s["base"], *s.get("copies", ()))
                  for i in range(0, 0x600, 2) if base + i not in inside and word(base + i) & 0x3FF < s.get("limit", 0x400)}
        used = {t for t in used - beside if len(set(block.tile(rom, t))) > 1} | set(block.spare)
        pool = sorted(used - held)
        known = {block.tile(rom, block.base + i): block.base + i for i in reversed(range(block.count))
                 if block.base + i not in used and block.base + i not in held}
        for s in fixed:
            for line, tiles in zip(s["tiles"], cut(redraw(picture(rom, block, s, False), s), block.bpp)):
                for number, data in zip(line, tiles):
                    out[block.at(number):block.at(number) + len(data)] = data
        for s in tabled:
            for c, pair in enumerate(zip(*cut(redraw(picture(rom, block, s), s), block.bpp))):
                top = next((t for t in range(block.base, block.base + block.count - 16)
                            if known.get(pair[0]) == t and known.get(pair[1]) == t + 16), None)
                if top is None:
                    top = next((t for t in pool if t + 16 in pool), None)
                    if top is None:
                        raise ValueError(f"{name}: no pair of tiles left for {s['text']!r}")
                    for t, data in zip((top, top + 16), pair):
                        pool.remove(t)
                        out[block.at(t):block.at(t) + len(data)] = data
                        known[data] = t
                at = off(s["table"] + 2 * c)
                out[at:at + 2] = (top | word(s["table"] + 2 * c) & 0xFC00).to_bytes(2, "little")
        for s in mapped:
            for line, tiles in zip(s["cells"], cut(redraw(picture(rom, block, s), s), block.bpp)):
                for cell, data in zip(line, tiles):
                    if word(cell) & 0x3FF not in block and not any(data):
                        continue
                    page = s.get("page")
                    plain = "plain" in s and data == encode([[s["plain"][0]] * 8] * 8, block.bpp)
                    if plain:
                        pass
                    elif data not in known or page not in (None, known[data] >> 8):
                        fit = [t for t in pool if page in (None, t >> 8)]
                        if not fit:
                            raise ValueError(f"{name}: no tile left for {s['text']!r}")
                        known[data] = fit[0]
                        pool.remove(fit[0])
                        at = block.at(known[data])
                        out[at:at + len(data)] = data
                    # flips belong to the old tile; a blank cell takes the attributes of its neighbours' text
                    look = s.get("look") or word(cell) & 0x3C00 or max(word(c) & 0x3C00 for c in line)
                    new = (s["plain"][1] if plain else known[data] | look).to_bytes(2, "little")
                    base = s.get("base")
                    for at in [cell, *(cell - base + copy for copy in s.get("copies", ()))]:
                        if word(at) == word(cell):
                            out[off(at):off(at) + 2] = new
        for t in pool:  # nothing of the Japanese stays behind
            out[block.at(t):block.at(t) + 8 * block.bpp] = bytes(8 * block.bpp)


# --- name entry: a mode 7 map of 8x16 cells under a cursor of 10 columns
GRID = ["ABCDEabcde", "FGHIJfghij", "KLMNOklmno", "PQRSTpqrst", "UVWXYuvwxy", "Z-.'&z!?,:", "0123456789"]
GRID_COLUMNS = (5, 7, 9, 11, 13, 18, 20, 22, 24, 26)
GRID_BUTTONS = ((5, 4, "Space", 0x20), (10, 4, "Clear", 0xFD), (18, 3, "Back", 0xFE), (24, 3, "End", 0xFF))  # column, cells, code
GRID_TILES, GRID_MAP, GRID_CODES = 0xB5F400, 0x82DE36, 0x82E316  # names.asm sends the game to the tiles, and names FD


def name_entry(out):
    from engine import CODES
    page, free = bytearray(0xC00), iter([t for row in range(0, 0xC0, 0x20) for t in range(row, row + 16)][1:])

    def draw(text, column, row, width):
        w, dots = lettering(text, "menu")
        image = [[0] * 8 * width for _ in range(16)]
        for x, y in dots:  # taller and two rows thick: the perspective leaves out up to every second row
            for row_y in (max(0, y - 3) * 4 // 3, max(0, y - 3) * 4 // 3 + 1):
                if row_y < 16:
                    image[row_y][x + (8 * width - w) // 2] = 3
        for i, pair in enumerate(zip(*cut(image, 2))):
            tile = next(free)
            for low, data in enumerate(pair):
                page[(tile + 16 * low) * 16:(tile + 16 * low) * 16 + 16] = data
                out[off(GRID_MAP) + 32 * (row + low) + column + i] = tile + 16 * low

    out[off(GRID_MAP) + 32 * 10:off(GRID_MAP) + 32 * 39] = bytes(32 * 29)
    codes = [code for *_, code in GRID_BUTTONS] + [0] * 6
    for column, width, text, _ in GRID_BUTTONS:
        draw(text, column, 10, width)
    for i, line in enumerate(GRID):
        for column, char in zip(GRID_COLUMNS, line):
            draw(char, column, 13 + 3 * i, 1)
            codes.append(CODES[char])
    out[off(GRID_CODES):off(GRID_CODES) + 100] = bytes(codes).ljust(100, b"\0")
    out[off(GRID_TILES):off(GRID_TILES) + len(page)] = page


def main(command, *args):
    import build
    rom = moved(build.ROM.read_bytes())
    if command == "hist":
        for name, s in LABELS.items():
            if "table" in s:
                continue
            old = picture(rom, BLOCKS[s["block"]], s, "cells" in s)
            print(name, len(old[0]), "x", len(old), dict(Counter(v for row in old for v in row).most_common()))
        return
    from PIL import Image
    shades = [(24, 24, 48), (90, 90, 90), (150, 150, 150), (255, 255, 255), (200, 60, 60), (60, 160, 60), (80, 80, 200), (200, 180, 60),
              (170, 90, 170), (90, 170, 170), (220, 140, 80), (120, 60, 30), (190, 220, 160), (110, 130, 220), (240, 190, 210), (250, 250, 160)]
    pictures = [(old, redraw(old, s)) for s in LABELS.values() for old in [picture(rom, BLOCKS[s["block"]], s, "cells" in s)]]
    columns, zoom, pad = 3, 3, 4
    places, x, y, tall = [], 0, 0, 0
    for i, (old, _) in enumerate(pictures):
        if i % columns == 0 and i:
            x, y, tall = 0, y + tall, 0
        places.append((x, y))
        x, tall = x + 132, max(tall, 2 * len(old) + pad)
    image = Image.new("RGB", (132 * columns, y + tall), (0, 0, 0))
    for (x0, y0), pair in zip(places, pictures):
        for n, rows in enumerate(pair):
            for dy, row in enumerate(rows):
                for dx, v in enumerate(row):
                    image.putpixel((x0 + dx, y0 + n * (len(rows) + 1) + dy), shades[v])
    image.resize((image.width * zoom, image.height * zoom), 0).save(args[0])


if __name__ == "__main__":
    if sys.argv[1:2] not in (["hist"], ["preview"]) or len(sys.argv) != 2 + (sys.argv[1] == "preview"):
        sys.exit(__doc__)
    main(*sys.argv[1:])
