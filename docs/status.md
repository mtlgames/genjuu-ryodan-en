# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. Last build: the unedited original (2026-12-25).
- **Done:** phase 0 (setup): wiring, Mesen (MesenCE qa-3) and asar 1.91, smoke route to the save-slot menu. Doctor passes, the guard
  blocks the in-session canary, and Enter = Start works in the Mesen window (keys in `tools/emu-config/`).
- **Done:** phase 1 (recon): no earlier patch found; encoding, control codes, pointer and name tables, free-space candidates in
  `docs/re/text.md`; tile-drawn Japanese (15 blocks) in `docs/re/graphics.md`; `tests/test_recon.py` proves the tables.
- **Done:** phase 2 (debug tool), `tools/debug/`: `warp.lua` + `scenes.lua` reach any screen from a cold boot; `scenes.tsv` proves 103
  scenes (all 37 battle maps, every menu, results, both boards after The End); `view.py` shows every string id in the game's own
  box; `save.py` edits saves. `check.py` runs all of it (about 4 minutes). How the game's screens work: `docs/re/screens.md`.
- **Next:** phase 3: a test that unpacking and repacking with no edits gives the original ROM, then phase 4 (extract). The extractor
  also needs the three tilemap labels (`docs/re/text.md`, Tilemap labels) and the name-entry prompt.
- **Not covered by the debug tool:** the scenario stubs of maps 33-35 (the game never draws them), battles between two pads.
- **Still guesses:** free space (needs a trap-byte tour), the code that reads the ending string at $82:D979, the meaning of the map
  flag bits.
- **Open bugs:** none.
- **Waiting on the user:** nothing.

## Known so far

- LoROM, 4 MB, SlowROM, 32 KB SRAM, header title ゲンジュウリョダン. Axela, 1998 (Nintendo Power).
- Text and graphics are uncompressed. Two engines with separate fonts (8x16 menu, 16x16 story); neither font has Latin letters.
- Unit names exist three times (short, stats screen in its own glyph set, inside descriptions) and must agree.
- Boot: Axela and Cyber-Tech logos, zooming logo, title. Start at frame 900 finishes the title, a second Start opens the
  save-slot menu (つづきをする, きろくをうつす, あたらしくはじめる, きろくをけす). A new game goes on to a kana name entry.
- The game keeps a BATTLE TEST menu (scene `battle_test`): any two units, attacks and terrains, good for checking battle labels.
