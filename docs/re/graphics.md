# Graphics text

All tiles are raw in the ROM. The transfer table at $81:80ED lists every screen block: 113 entries of 6 bytes, source
(24-bit), VRAM page (high byte of the word address), size (**verified**: the DMA log of every toured screen matches it).
Sources in $7E are maps built in WRAM.

## Survey

Sources: a tour of boot, title, save slots, name entry, mode select, intro, world map, map info, battle map, command
menu, summon list, unit list, stats screen, controls, settings, tutorial and occupation scene, plus the static sweep of
the data banks $A0-$FF (`tiles.py sweep`, 4bpp, with 2bpp for the banks that looked like text). "Seen" = on screen in the
tour; "warp" = found by the sweep, then seen on the named scene of `tools/debug/scenes.lua`.

"English" = the label of `tools/gfx.py` that redraws it (`preview` draws them all) and the scene it was checked on, cold boot.

| Block | Size, format | Japanese in it | Screen | Found | English |
|---|---|---|---|---|---|
| $BE:8000 | 2000, 4bpp to mode 7 | 幻獣旅団 logo | title | seen, source proven by overwriting it | **kept Japanese** (D5: no official English logo); the kana between the kanji now read Genjuu Ryodan |
| $CF:8C20 | 1000, 2bpp | げんじゅうりょだん (PUSH START and ©1998 AXELA are English) | title | seen | `title`: title |
| $B9:8000 | 3C00, 4bpp | つづきをする, きろくをうつす, あたらしくはじめる, きろくをけす; ルール説明 board | save slots, mode select | seen | `slot_*`: save_slots; `board_rules`: mode_select |
| $B9:8000 | same block | 召喚できるユニット, 味方にする, しゅつげき, きろく, ユニットの性能 | army screen between maps | warp: army | `army_*`: army, army_save |
| $BD:BFA0 | 2000, 4bpp | 幻獣旅団 board | mode select | seen | `board_story_*`: mode_select |
| $BD:BFA0 | same block | 幻獣旅団 外伝, フリープレイ boards | mode select once unlocked | warp: mode_select_all | `board_free`, `board_side`: mode_select_all, gaiden, free_play |
| $CF:AAA0 | 400, 2bpp | ひらがな, カタカナ, もどる, おわり, 決定, 取消 | name entry | seen, source proven by overwriting it | `name_a`, `name_b`, `name_entry()`: name_entry, name_buttons |
| $B5:C000 | 4000, 2bpp | menu font; also the name-entry kana grid | everywhere | seen, source proven by overwriting it | `asm/`, `name_entry()`: name_typed; small マナ and 日: `price_list`: map_summon, `days_out`: the_end_board1 |
| $CF:91E0 | 500, 2bpp | のこり, ユニット, マナリス, マナ, マリョク | map info | seen | `info_*`: map_info00 |
| $B7:FBE0 | 400, 2bpp | クリア日数 beside "MAP" and digits | battle result | warp: win | `days`: win |
| $C3:E600 | 1800, 4bpp | しょうかん, ぜんほきゅう, インフォ, ユニット, きろく, おわり | battle map commands | seen | `summon` .. `end`, `day` (日 is here): map_menu, map_day2 |
| $C4:8000 | 1800, 4bpp | マナ, マリョク, 日; status letters 眠 ゆ 石 | battle map | seen | `mana`, `magic`: map_menu; `mark_*`: no scene shows them, a charmed unit gets a heart instead (map_marks) |
| $C4:F040 | 1400, 4bpp | 召喚ユニット, 消費マナ, 生存 | battle result | warp: win | `summoned`, `survivors`, `spent`: win, draw |
| $C2:B960 | 1C00, 2bpp | 16x16 glyphs of the unit names | stats screen | seen | drawn by `asm/names.asm`, `price`: unit_stats |
| $A9:DEE0 | 2000, 4bpp | 未行動, 状態, ユニット, 眠 ゆ 石 | unit list, battle scene | seen | `list_*`: map_units_status; `mark_*` as above |
| $B3:8000 | 4800, 4bpp | 操作方法, all button captions, きろく, カスタマ, settings (アニメ, ヘックス, ミュージック, ステレオ, モノラル, スピード, はやい...), きろくして中断します | controls and settings | seen | `controls`, `key_*`, `button_*`, `set_*`, `value_*`, `stop_*`: controls, settings, controls_save |
| $C9:8000 | 1000, 4bpp | 勝ち!!, 引き分け, 負け... | battle result | warp: win, draw | `win`, `draw`, `lose`: win, draw |
| $FB:A340, B640, BFC0, C940, D2C0 | 380 each, 4bpp sprites | speech bubbles 説 and 得 (persuade), large and small | a unit takes a Manalith or stronghold; the title's demo | seen, found by the phase 6 review | `bubble_*`, JOIN, US!: capture_soldier, capture_warrior, capture_mermaid, capture_elf, capture_corps |
| $F6:FC40, $FB:99C0, ACC0 | 380 each, 4bpp sprites | speech bubbles マナ and クレ (give me mana) | the same scene | warp: capture_* | `bubble_*`, MANA, GIVE: capture_orc, capture_birdman, capture_fishman |
| $A9:DEE0 | same block as the unit list, tiles 76-77 | フルヤ above a crystal | none known: no screen map has the two tiles | second sweep | `list_unused`: cleared |
| $AA:DEC0 | 2000, 4bpp | about 30 terrain names in katakana on map cells (ミチ, ヤマ, ヌマ ...) | leftover test map, transfer record 06 | second sweep; warp: test_map | **kept Japanese**: loaded only at $80:A8E2, by step 01 of screen 06, and no code found that goes to that step |

Not in need of work, already English: AXELA and Crea-Tech logos, SOUND TEST ($CE:F580), GAME OVER ($A8:E000),
CONGRATULATIONS / YOU ARE PERFECT ($C7:F400), The End ($C8:9000 area), staff roll ($A1:8000).

## Notes

- A map button that lights up (save slots, Save/Setup) gets the high bytes of its cells rewritten: bit 8 of its tile numbers
  must stay (`page` in `gfx.py`). The battle-result block ended with its bank, so it moved to $B5:E000 to have spare tiles.
- Name entry: mode 7 map $82:DE36 (32 bytes a row), codes of its cells $82:E316 (10 a row; FC-FF = buttons, jump table
  $81:AC92), tiles from $B5:C000 (now $B5:F400), typed letters $81:AA43.
- On the stats screen, とくしゅ and けいほこう come from the menu font, not from tiles.
- The status bar of the battle map has two maps, $CF:A4E0 (commands) and $CF:A0E0 (unit panel), with the same mana and magic
  cells: `copies` in `gfx.py`. Solid tiles of its block $C4:8000 are where the game draws numbers, so empty cells use tile 010.
- Menu labels and the font share VRAM on most screens, so check `vramfind.py --others` before reusing a tile.
- Banks $80-$9F hold no tiles in the sweep: code, tables, screen maps and what looks like sound samples (**guess**).
- Chapter openings, map names and scenario text are drawn from strings with the story font (text.md), not from tiles.
- Second sweep, after the phase 6 review found the bubbles that the first one missed (greyscale hides colours 1 and 4 side by
  side): all banks $A0-$FF as 4bpp in 15 contrasting colours, plus 2bpp for the banks that looked like noise, read by eye.
  Beyond the table, unit sprites, battle backgrounds and map tiles carry no Japanese; the badge on the small unit icons is a
  Latin E. A search for the tiles of the bubbles finds the eight copies and no other.
- Capture scene: screen 04 step 03. $82:FCD3 lists the 12 units with a capture animation; Ghost and Skeleton (Shatter) have no
  bubbles, Balloon Corps and Canoe Corps share a copy.
- The screens the first tour missed (army, battle result, unlocked modes, world map, game over, ending, staff roll, sound
  test, BATTLE TEST) were reached by warp in phase 2 (`work/states/<scene>.png`): no Japanese tiles beyond the table.
- The transfer table is not the only way in: `JSR $1E26` copies straight from ROM ($82:D539-$82:D5D3 for the board after The
  End: $B6:BFC0 its frame, $CF:F684 the letters of YOU ARE GOOD/SUPER PLAYER!!, both English). The たびだちから on that board
  is menu-font text (text.md, tilemap labels).
