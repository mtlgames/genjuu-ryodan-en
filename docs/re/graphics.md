# Graphics text

All tiles are raw in the ROM. The transfer table at $81:80ED lists every screen block: 113 entries of 6 bytes, source
(24-bit), VRAM page (high byte of the word address), size (**verified**: the DMA log of every toured screen matches it).
Sources in $7E are maps built in WRAM.

## Survey

Sources: a tour of boot, title, save slots, name entry, mode select, intro, world map, map info, battle map, command
menu, summon list, unit list, stats screen, controls, settings, tutorial and occupation scene, plus the static sweep of
the data banks $A0-$FF (`tiles.py sweep`, 4bpp, with 2bpp for the banks that looked like text). "Seen" = on screen in the
tour; "warp" = found by the sweep, then seen on the named scene of `tools/debug/scenes.lua`.

| Block | Size, format | Japanese in it | Screen | Found |
|---|---|---|---|---|
| $BE:8000 | 2000, 4bpp to mode 7 | 幻獣旅団 logo | title | seen, source proven by overwriting it |
| $CF:8C20 | 1000, 2bpp | げんじゅうりょだん (PUSH START and ©1998 AXELA are English) | title | seen |
| $B9:8000 | 3C00, 4bpp | つづきをする, きろくをうつす, あたらしくはじめる, きろくをけす; ルール説明 board | save slots, mode select | seen |
| $B9:8000 | same block | 召喚できるユニット, 味方にする, しゅつげき, きろく, ユニットの性能 | army screen between maps | warp: army |
| $BD:BFA0 | 2000, 4bpp | 幻獣旅団 board | mode select | seen |
| $BD:BFA0 | same block | 幻獣旅団 外伝, フリープレイ boards | mode select once unlocked | warp: mode_select_all |
| $CF:AAA0 | 400, 2bpp | ひらがな, カタカナ, もどる, おわり, 決定, 取消 | name entry | seen, source proven by overwriting it |
| $B5:C000 | 4000, 2bpp | menu font; also the name-entry kana grid | everywhere | seen, source proven by overwriting it |
| $CF:91E0 | 500, 2bpp | のこり, ユニット, マナリス, マナ, マリョク | map info | seen |
| $B7:FBE0 | 400, 2bpp | クリア日数 beside "MAP" and digits | battle result | warp: win |
| $C3:E600 | 1800, 4bpp | しょうかん, ぜんほきゅう, インフォ, ユニット, きろく, おわり | battle map commands | seen |
| $C4:8000 | 1800, 4bpp | マナ, マリョク, 日; status letters 眠 ゆ 石 | battle map | seen |
| $C4:F040 | 1400, 4bpp | 召喚ユニット, 消費マナ, 生存 | battle result | warp: win |
| $C2:B960 | 1C00, 2bpp | 16x16 glyphs of the unit names | stats screen | seen |
| $A9:DEE0 | 2000, 4bpp | 未行動, 状態, ユニット, 眠 ゆ 石 | unit list, battle scene | seen |
| $B3:8000 | 4800, 4bpp | 操作方法, all button captions, きろく, カスタマ, settings (アニメ, ヘックス, ミュージック, ステレオ, モノラル, スピード, はやい...), きろくして中断します | controls and settings | seen |
| $C9:8000 | 1000, 4bpp | 勝ち!!, 引き分け, 負け... | battle result | warp: win, draw |

Not in need of work, already English: AXELA and Crea-Tech logos, SOUND TEST ($CE:F580), GAME OVER ($A8:E000),
CONGRATULATIONS / YOU ARE PERFECT ($C7:F400), The End ($C8:9000 area), staff roll ($A1:8000).

## Notes

- On the stats screen, とくしゅ and けいほこう come from the menu font, not from tiles.
- Menu labels and the font share VRAM on most screens, so check `vramfind.py --others` before reusing a tile.
- Banks $80-$9F hold no tiles in the sweep: code, tables, screen maps and what looks like sound samples (**guess**).
- Chapter openings, map names and scenario text are drawn from strings with the story font (text.md), not from tiles.
- Unit sprites, battle backgrounds and map tiles ($A2-$B8, $C0-$C8, $E0-$FE) carry no lettering in the sweep.
- The screens the first tour missed (army, battle result, unlocked modes, world map, game over, ending, staff roll, sound
  test, BATTLE TEST) were reached by warp in phase 2 (`work/states/<scene>.png`): no Japanese tiles beyond the table.
- The transfer table is not the only way in: `JSR $1E26` copies straight from ROM ($82:D539-$82:D5D3 for the board after The
  End: $B6:BFC0 its frame, $CF:F684 the letters of YOU ARE GOOD/SUPER PLAYER!!, both English). The たびだちから on that board
  is menu-font text (text.md, tilemap labels).
