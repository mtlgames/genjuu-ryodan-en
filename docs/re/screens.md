# Screens, WRAM and the save

How the debug tool reaches everything. **Verified** by `tools/debug/scenes.tsv` (every scene reached from a cold boot) and
`tools/debug/view.py --all` unless a line says otherwise.

## Main loop

ROM $80:8171, run from WRAM $00:1C07. Every frame it reads `$43` (screen) and jumps through the table at $80:856B
(4 bytes: data bank, address, code bank); the screen's handler jumps through its own table by `$44` (step). Writing both
between two frames enters any screen: its first step loads everything it draws.

| $43 | Handler | Screen | First step |
|---|---|---|---|
| 00 | $81:8A14 | boot, sets up the save RAM | |
| 01 | $82:9CBF | logos | 00, title logo 01 |
| 02 | $81:9071 | title | |
| 04 | $82:E516 | battle scene (03: taking a building) | 00, 03 |
| 05 | $81:9F67 | save slots, name entry, modes, army, unit stats, controls, world map, game over... | see `scenes.lua` |
| 06 | $80:989E | battle map | 04 |
| 08 | $81:B6A9 | SOUND TEST | 00 |
| 09 | $81:B92D | BATTLE TEST, a leftover debug menu: terrain, unit, count and attack per side; A fights | 00 |
| 0A | $82:9D2D | scrolling story text | 01 |
| 0B | $82:CBEA | ending, staff roll, The End | 00 |
| 0C | $81:F94B | small windows and attack effects over a screen | |
| 0D | $85:C099 | tutorial text over the battle map, while `$4A` is not 0 | |

## WRAM

| Address | Holds |
|---|---|
| $45/$46, $08F8/$08F9 | screen and step to go to next |
| $49 | running fade; 0 = none |
| $4A | tutorial string + $80, 0 = none; $08F6/$08F7 = the screen and step it shows over |
| $93, $98 | pad: held directions, pressed buttons ($08 is A or Start) |
| $C3 | who plays the current turn: copied from $0AEB/$0AEC |
| $C7 | menu cursor; $091F = row on the name grid |
| $08E5 | music number; $08EA = story text (bit 7: scenario of a map, else chapter opening) |
| $0930 | unit shown on the stats screen |
| $0A82 | mode: 0 story, 1 gaiden, 2 free play |
| $0A85, $0A86 | maps won; unlock bits (1 gaiden, 2 free play, $40 and $80 the board after The End) |
| $0A87 | days since the start, 16-bit |
| $0A8A | units owned, 25 bytes |
| $0AA3 | per map: $01 open, $02 won, $04 set in a new game, $80 set with $02 (**guess**: bits read from the win code) |
| $0ACB | player name |
| $0ADD, $0ADE | map; day |
| $0AEB, $0AEC | who plays each side: 0 pad, 1 computer, 2 computer being watched (Start leaves), 3 title demo |
| $0AF2, $0AF6 | mana of each side |
| $0AF9 | side whose turn it is |
| $0997 | sides beaten (bit 0, bit 1); step $5A then ends the battle |
| $0D25,y / $0D76,y / $0E15,y | unit type, owner, state; y = 2 x unit, 20 units per side |

## Save RAM

$70:0600 holds a 16-byte signature; without it the game clears everything. No checksum. Slot 1 starts at $0610, slot 2 at
$4000. `tools/debug/save.py` edits it.

| Offset | Size | Holds |
|---|---|---|
| +000 | 1 | slot in use |
| +001 | 5 | copy of $0A85 |
| +006 | 25 | units, $0A8A |
| +01F | 40 | map flags, $0AA3 |
| +047 | 8 | name, $0ACB |
| +04F | 240 | best days per map, FF = none |
| +7E3 | | battle in progress, story: map, FF = none, then its state |
| +148F, +213B | | the same for gaiden and free play |

## Window calls

`LDA #frame, JSR $80:E068` draws a border and `LDA #string, JSL $85:C289` its text; the messages take both from the byte
pairs at $80:ED36. So a frame and its string are chosen separately: a wider window needs another frame number or a changed
frame. Frame tables, 60 entries each: x $81:973B, y $81:97B3, shape $81:982B.
