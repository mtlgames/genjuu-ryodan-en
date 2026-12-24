# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Last build: the unedited original (2026-12-25).
- **Done:** phase 0 (setup): wiring, Mesen (MesenCE qa-3) and asar 1.91, smoke route to the save-slot menu. Doctor passes, the guard
  blocks the in-session canary, and Enter = Start works in the Mesen window (keys in `tools/emu-config/`).
- **Done:** phase 1 (recon): no earlier patch found; encoding, control codes, pointer and name tables, free-space candidates in
  `docs/re/text.md`; tile-drawn Japanese (15 blocks) in `docs/re/graphics.md`; `tests/test_recon.py` proves the tables.
- **Next:** phase 2: `tools/debug/warp.lua` and `scenes.tsv`. Warp first to the screens the tour never reached (list at the end of
  `docs/re/graphics.md`): army screen, battle result, unlocked modes, map picker, game over, ending, staff roll, sound test.
- **Still guesses:** free space (needs a trap-byte tour), the code that reads the ending string at $82:D979.
- **Open bugs:** none.
- **Waiting on the user:** nothing.

## Known so far

- LoROM, 4 MB, SlowROM, 32 KB SRAM, header title ゲンジュウリョダン. Axela, 1998 (Nintendo Power).
- Text and graphics are uncompressed. Two engines with separate fonts (8x16 menu, 16x16 story); neither font has Latin letters.
- Unit names exist three times (short, stats screen in its own glyph set, inside descriptions) and must agree.
- Boot: Axela and Cyber-Tech logos, zooming logo, title. Start at frame 900 finishes the title, a second Start opens the
  save-slot menu (つづきをする, きろくをうつす, あたらしくはじめる, きろくをけす). A new game goes on to a kana name entry.
