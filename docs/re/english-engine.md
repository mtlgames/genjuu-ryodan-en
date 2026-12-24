# English text engine

Built in phase 5 by `tools/engine.py` (fonts, tables, text, window frames) and `asm/` (code). **Verified** = seen in the marker
build (`build.py --marker`) through `view.py --all`, the scenes of `scenes.tsv` and the demo battle.

## What the original does (verified by disassembly)

- The main loop waits for `$5D` to change (one NMI), runs the screen handler, copies `$72` to `$70` and loops. A slow handler
  only makes the game lag: the NMI keeps running and keeps sending queued transfers. `$5C` not 0 = forced blank, no NMI work.
- NMI $80:85A7. One queued transfer in `$65` (source `$69`-`$6B`, size `$6C`, VRAM page `$6F`), one in `$06B2`, a pair in
  `$06A6`, the window word list, the palette (`$66`, JSR $86CD), then the status bar's split (`$8618`) and all PPU registers.
- Window = a list of VRAM words. `$80:E068` writes the frame: for each cell two entries (frame layer, then text layer at
  VRAM address + $400): addresses at $7E:2D10, words at $7E:2F10, length in `$72`. Text goes into the second entry, hence
  "step 4" in the window records. The two lists are $200 bytes long, so **a window has at most 128 cells, borders included**.
- Frame tables: first column $81:973B, VRAM address $81:97B3, rows $81:982B, 60 entries each. 38-3B are window 3C in the four
  corners of the map; 35-37 are empty.
- All menu text is BG3, 2bpp, no sprites. Most screens load only page 1 of the menu font (512 tiles); both pages are present
  only on the save, mode select and stats screens. The font's VRAM page differs per screen: 1000, 2000, 5000, 6000 or 7000.
- Names outside `$85:C289` are drawn by inline loops that turn a code into a tilemap word: `(c & F0) * 2 + (c & 0F)`, + $10 for the
  lower half. Real readers:

| Table | Readers |
|---|---|
| units | $80:B149, $80:DE44, $80:EC59, $81:BA91, $81:CFE3, $81:E572, $82:ED39, $82:FD6F |
| attacks | $81:BAC1, $81:DA67, $82:ED7D |
| terrain | $80:AD9B, $81:BA48 |
| status | $81:E6B5 |
| movement types, skills, ranges, 16x16 unit names | $81:DA5A, $81:D97F, $81:DA44, $81:D9F9 |
| kingdoms | $80:A0B0, $81:EF78, $81:AD4A (default player name) |
| commands | only through `$85:C289` |

## Menu engine (`main.asm`, `windows.asm`, `names.asm`; verified)

- The page-1 font lives in a WRAM shadow ($7F:0000). The transfer records that load $B5:C000 read the shadow instead, so a
  screen load brings the current glyphs with it. Codes the game draws directly (digits, `/`, `:`, range tiles) keep their
  cells; the kana cells (`POOL` in `engine.py`) are a pool of 8x16 cells.
- Drawing shifts the letters into free pool cells and writes the tilemap words. Each cell remembers the WRAM address of the
  word that shows it: when that word no longer names the cell, the cell is free. Windows use a mirror of the text layer in
  VRAM instead (`!WINMAP`), because their word list is reused.
- The word in WRAM alone is not enough: the game fills one buffer for several maps, and VRAM shows the old text until the next
  transfer. `!SHOWN` has a byte per cell, the page of the VRAM map that shows it: `font_load` notes a tile map queued from bank 7E,
  `sent` (before the next screen handler, `$80:8199`) marks its cells and releases those it replaced; a letter replaced in a window
  is kept until the word list is sent (2). `alloc` takes a free cell, else one of an older screen (1, `purge`), else one of a text
  that is being replaced (`replaced`: the old text of a unit's info sheet may flicker), else the oldest (`!OVF`, never seen).
  Playtesters found the lack of this, no warp did: `tools/debug/replays.py` plays their button logs again on the current build.
- Changed rows of the shadow (16 cells = $200 bytes) go to VRAM at the **end** of the NMI, each only while the scanline counter
  leaves room for it. Sending them first pushed the game's register writes past the vblank.
- Some screens lay their own tiles over rows of the font (`tools/debug/transfers.py` lists the records of $81:80ED): the world map
  puts MAP and the big digits ($B7:FBE0) on codes 60-7F. `!COVER` holds those rows as bits: `font_load` sets a bit for every
  record that lands on the font, the allocator skips such rows and none of them is sent. The world map draws its labels before
  that record comes, so screen 05 with the font at $7000 keeps off rows 6, 7, E and F from the start. Without this a
  player who came through other screens saw letters instead of MAP and the digits; a warp from boot never did.
- While a text is half drawn (`!BUSY`) the NMI holds back the queued tile maps, but not the palette and not the split: without
  them the status bar's palette stays on the map for a frame.
- The window list is sent by an unrolled loop: the game's own loop manages about 210 of the 256 entries in a vblank, and the
  widened windows lost their first cells.
- The battle scene draws its names at every step of the bars. A name that still owns its cells is only shown again
  (`scene_kept`): drawing the letters each time let the NMI send a half-built palette.
- `F3 nn` = go to cell nn of the line (`{goto:nn}`), for columns. F2 and F4 (kanji) are gone.
- Stats screen: a split makes the rows of the unit's name read their tiles from VRAM $3000 (the font at $C2:B960), the rest from
  $1000 (menu font). The name is drawn in pool cells with the story letters (code + $100: that font and its widths follow the
  menu's) and copied to tiles 01-12 and 21-32 of $3000 while the screen is blanked. Tile 0 there fills every empty cell.
- Save slots ($81:A3xx-A5A8): the name is read straight from the save (`[$14]`, bank $70), and 日目 and クリア are tile numbers in
  the code, not strings; `slot_name`, `slot_day` and `slot_cleared` draw them (texts: `SLOT_LABELS` in `engine.py`).
- `~` in the English = one empty pixel, to place a text. The build centres the one-line messages of the `CENTRED` frames with it.
- A cell has one colour, so `{hi}` and `{normal}` start a new cell; a space right after them only fills the rest of the old one
  up to 4 pixels (`colour`). So write `the{hi} Fight{normal} command` and keep the comma or full stop inside the colour.
- Yes and No: the widened prompts have buttons of 7 and 8 cells; five cursor lists ($81:B1B8 on, `CHOICES`) belong to them alone
  (logged in every scene of the tour) and No's x moved with its button. The widened prompts (`PROMPTS`) are centred again; these
  lists and cursor 07 ("Resupply now / Set to Auto") move with them.
- A gap before or after a coloured word can be 7 pixels; a few `~` in the spaces before it (`tutorial`) spread it.
- Tutorial: once a scroll ends (`$08EB` back to 1, $85:C228) the line that left is blanked: the box shows its last 2 pixel rows,
  where only Latin descenders have ink (`tutorial_scrolled`).
- The unit list draws its 20 rows at once. 20 different names and their states need more than the 200 cells of the pool, so a
  row whose text an earlier row shows repeats that row's tilemap words (`list_copy`). Worst case then: 203 cells, with the 20
  widest names of the game and all five states in one list (**computed**).
- `!CLIP` and `!OVF` count cut names and cells taken while all were on screen; `tour.py` fails when either is not 0.
- Every loop of the game that turns a code into a tile (`AND #$00F0`, `ASL`) was listed again in phase 8: all are hooked or
  jumped over (the save slot's was the one missed).
- A kingdom's name is one code (01-06) that the engine draws as the whole name, so it fits the game's 8-byte name fields.

## Story engine (`story.asm`; verified)

The line buffer at $7E:B000 stays; the line is measured and drawn proportionally, centred in 256 pixels.

## How to check it

`tour.py` (counters, letters that meet graphics), then `tools/debug/ring.py` (every scene again with the cells starting elsewhere:
same picture), `view.py --all --rom build/marker.sfc` (every string shown), `demo.py --rom build/marker.sfc` (frames that flash), `fit.py`
(every text group has a measured box and every English line fits it). `tests/test_insert.py`: nothing is written outside
`tools/allowed.txt` and the hooks, every pointer slot names its English, no original code branches into a hook or reads a moved
string. A new hook or graphics block means a new line there, with its reason.
