# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Last build: identical to the original (2026-12-25), smoke passes.
- **Done:** phase 0 (setup): wiring, Mesen (MesenCE qa-3) and asar 1.91, smoke route to the save-slot menu. Doctor passes, the guard
  blocks the in-session canary, and Enter = Start works in the Mesen window (keys in `tools/emu-config/`).
- **Done:** phase 1 (recon): no earlier patch found; encoding, control codes, pointer and name tables, free-space candidates in
  `docs/re/text.md`; tile-drawn Japanese (15 blocks) in `docs/re/graphics.md`; `tests/test_recon.py` proves the tables.
- **Done:** phase 2 (debug tool), `tools/debug/`: `warp.lua` + `scenes.lua` reach any screen from a cold boot; `scenes.tsv` proves 103
  scenes (all 37 battle maps, every menu, results, both boards after The End); `view.py` shows every string id in the game's own
  box; `save.py` edits saves. `check.py` runs all of it (about 4 minutes). How the game's screens work: `docs/re/screens.md`.
- **Done:** phase 3 (identity build): `tools/textrom.py` takes out every string, name field, tilemap label and the name-entry prompt
  as raw bytes keyed by CPU address, and packs them back with new pointers; `build.py` runs on it, plus `bps.py`'s checksum.
  `tests/test_identity.py` proves the ROM comes back byte-identical and that moved strings keep their table slots.
- **Done:** phase 4 (extract): `tools/script.py extract` wrote all text to `script/*.json` (25 files, one per table; it skips files
  that exist, `--force` loses the English). `build.py` packs `en`, or `jp` where `en` is empty. `tests/test_script.py` proves
  that the Japanese encodes back to the original bytes and that the text ranges have no gap.
- **Next:** phase 5: decide the English font for both engines (neither has Latin letters), add an encoder for `en` in `script.py`
  (it still uses the Japanese tables), relocate strings, then build with `[id]` markers and measure every box.
- **For phase 5:** `label_name_entry_bottom` holds the lower halves of `label_name_entry`: derive it in the build. `attack_ranges`
  is "(1)", "(2-3)" and needs no translation. The B3 dash in `kingdoms` 02 decodes as `－`: read it as ー. Entries have no
  `box`/`max` yet. Glyph codes built by code (`LDA #tile`) were not searched: the marker build shows them as leftover Japanese.
- **Limits of the packer:** strings stay between their table and its original end, fields keep their width; longer English needs
  relocation (phase 5). Graphics are raw tiles, so the build doesn't touch them yet; the skill's `tiles.py` codec was run once over
  the 15 surveyed blocks and gave the same bytes back.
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
