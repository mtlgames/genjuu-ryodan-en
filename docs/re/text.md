# Text

Nothing is compressed. All Japanese text sits in banks $82, $84 and $85 as one-byte codes, ended by `00`.
File offset = `(bank & 7F) * 8000 + (addr & 7FFF)`. `tools/textscan.py` decodes all of it; `tests/test_recon.py` proves
that the strings of every pointer table fill their range with no gap and no unknown code, which also proves the argument
counts below (**verified**). `tools/textrom.py` holds the layout of all of it and packs it back (`tests/test_identity.py`).
`tools/script.py` turns it into `script/*.json` and back (`tests/test_script.py`: byte-exact, no gap, no unit, attack,
command, kingdom, movement or terrain name of 4 letters or more stored anywhere else).

## Two engines, two fonts

| | Menu text | Story text |
|---|---|---|
| Used for | windows, menus, descriptions, tutorial, all names | scenario, map names, music names, ending |
| Glyphs | 8x16, 2bpp, $B5:C000 (page 1) and $B5:E000 (page 2, kanji) | 16x16, 2bpp, $A0:8000 (codes 000-1FF) and $AE:8000 (200-334) |
| Drawing | tilemap words written to a WRAM map ($85:C26C, $85:C289, one glyph `$85:C5CC`) | glyphs copied into a WRAM tile buffer at $7E:B000 (`$82:9E3F` to `$82:9FFE`), then sent to VRAM |
| Glyph of code c | top tile `(c >> 4) * 32 + (c & 15)`, bottom tile +16 | `(c >> 3) * 200 + (c & 7) * 20` (hex), bottom half +100 |
| Line | set per window: see the record table | centred, up to 16 glyphs |

- Tables: `tbl/jp.tbl` (one-byte codes, both fonts), `tbl/kanji.txt` (two-byte kanji per font). **Verified:** on-screen
  sentences match the decoded strings (intro, map 1 scenario, mode select, soldier description), and the kanji
  were corrected from context over the whole script. Kanji that no string uses are only read from the glyph.
- `C0`-`C4` in the menu font are the tiny "ユニットすう" label; in the story font `C0` is ♯.
- Codes E0-EF exist only in the menu font. The story font holds kana, digits and kanji; neither font has Latin letters
  apart from R and X (E8, E9), so English needs new glyphs in both.

## Control codes

| Code | Menu engine (jump table $85:C308) | Story engine (jump table $82:9E96) |
|---|---|---|
| 00 | end | end |
| F0 | highlight colour ($0800) | - |
| F1 | wait for a page (sets $08EB = 3) | - |
| F2 F3 F4 + 1 byte | kanji: page 2 of the font, all three alike | kanji: 3xx, 2xx, 1xx |
| F5 + ptr16 | insert the string at WRAM ptr, 8 letters at most (`F5CB0A` = player's name) | - |
| F6 + type + ptr16 | insert a name from the name tables, trimmed | - |
| F7 | next line one tile row down (the はい/いいえ line) | - |
| F8 | normal colour ($0400) | - |
| F9 | colour from the flags at $0950 (usable or not) | - |
| FA + digits + ptr16 | number, blanks squeezed out | - |
| FB + ptr16 | one glyph code read from ptr | insert the player's name ($0ACB), no argument |
| FC + digits + ptr16 | number, padded; bit 7 of digits drops the padding | - |
| FD + type + ptr16 | insert a name, keeping its padded width | - |
| FE + ptr16 | string from ptr centred in 8 cells | day count ($0A87), no argument |
| FF | next line (two tile rows) | next line |

`-` = null handler: never use it there.

## Tables

16-bit pointers unless noted; the strings follow the table in the same bank. "Reader" is the instruction that indexes it.

| Table | Count | Strings | Engine | Holds | Reader |
|---|---|---|---|---|---|
| $82:A0F3 | 36 | A13B-BF80 | story | scenario before each map (21-23 are stubs) | $82:9DF4 |
| $82:BF80 | 5 | BF8A-C67C | story | chapter openings | $82:9DFB |
| $82:C8CE | 37 | C918-CA50 | story | map names | $82:C89B |
| $82:CAA4 | 31 | CAE2-CBEA | story | music names (sound test) | $82:CA5B |
| $82:D979 | 1 | D97B-DB74 | story | ending | guess: code before it, no direct reference found |
| $85:9968 | 76 | 9A00-B2A4 | menu | unit descriptions (some shared) | $85:C273 |
| $85:B2A4 | 35 | B2EA-B654 | menu | attack effects | $85:C250 |
| $85:B654 | 26 | B688-BCEA | menu | tutorial | $85:C0CB |
| $85:BCEA | 16 | BD0A-C099 | menu | movement types | $85:C23A |
| $85:C5F1 | 63 | C76B-CBFC | menu | windows and messages | $85:C298 |

The $85:C5F1 records are 6 bytes: string pointer, WRAM address of the first cell, step between glyphs in bytes (4 or 2),
window row length in bytes. So the window width is data, but the window frame is drawn elsewhere. 22 `JSL $85:C289`
callers.

### Name tables (bank $84, fixed width, padded with 00)

`FD`/`F6` pick a type; widths are at $84:8572, addresses at $84:8579. Fields are read by index, so a wider field means
patching the readers.

| Type | Address | Width x count | Holds |
|---|---|---|---|
| 0 | $84:8BF7 | 5 x 13 | commands |
| 1 | $84:8C38 | 8 x 118 | attacks |
| 2 | $84:8587 | 4 x 6 | status |
| 3 | $84:83BE | 4 x 12 | attack ranges "(1)", "(2-3)" in tiles the screen loads over F0-F8 ($81:DA3D); index from $83:C263; no Japanese |
| - | $84:83EE | 8 x 16 | movement types ($81:DA50) |
| 5 | $84:859F | 8 x 82 | units, then the priests |
| 6 | $84:84AA | 8 x 6 | kingdoms |
| - | $84:846E | 5 x 12 | special skills, stats screen ($81:D980) |
| - | $84:882F | 8 x 76 | unit names again, for the stats screen, as codes into the 16x16 font $C2:B960 ($81:D9EE, `tools/bignames.py`) |
| - | $84:8A8F | 4 x 90 | terrain ($80:AD9B, $81:BA48) |

- The three copies of the unit names (short, stats screen, descriptions) must agree.
- The name-entry prompt "なまえをいれてください。" is a ready-made tilemap at $CF:A7B4 (upper halves) and $CF:A7F4 (lower halves); the kana grid under it is a mode 7 map
  at $82:DE36 (rows of $20 bytes).
- Player name: WRAM $0ACB, 6 letters on the entry screen.

### Tilemap labels

Three labels are stored as menu-font tilemap words (top tile + attribute; the code adds $10 for the bottom row), so no string
scan sees them. Each is 7 words, copied by its own loop (`CPX #$000E`), found on screen by warping:

| Address | Label | Screen (scene) |
|---|---|---|
| $81:EF88 | 最短クリア日数 | world map header (world_map_won) |
| $81:EF96 | たびだちから | world map, day count ($81:EF34 loop; seen in a loaded save) |
| $82:D74D | たびだちから | the board after The End (the_end_board1) |

A sweep of banks $80-$87 and $CF for runs of 4 or more kana in this form gives no other readable label. It can't see labels
made of kanji only, or in the data banks: `jp_left.py` and the phase-8 screenshots have to catch those.

## Free space (candidates, not proven)

The ROM is already 4 MB. Runs of 00 or FF at bank ends of $200 bytes or more add up to about 55 KB: the largest are
$84:E095 (1F6B), $99:E4EB (1B15), $92:ECB5 (134B), $8F:EF14 (10EC), $91:EF71 (108F). Fill one with a trap byte and tour
the game before using it. The Japanese text itself is about 25 KB.

## Coverage

`textscan.py sweep 5` over the whole ROM gives no readable Japanese outside the ranges above; the 676 other hits are code,
maps and tiles (read by eye for banks $80-$87 and for every hit scoring 0.85 or more). It cannot see tilemap text such as
the name-entry prompt, or strings under 5 letters.

## Shared WRAM code

The game copies ROM $80:816A onward to $00:1C00 at boot and calls it there from every bank ($1C6F, $1CC3 multiply,
$1D52 number to digits, $1E3E queue a transfer, $1EAB). Patch the ROM source, not the WRAM address.
