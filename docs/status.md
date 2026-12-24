# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, done; phase 6 (translate) is next. Last build: English engine with filler text
  (2026-12-25), smoke passes.
- **Done:** phase 0 (setup): wiring, Mesen (MesenCE qa-3) and asar 1.91, smoke route to the save-slot menu. Doctor passes, the guard
  blocks the in-session canary, and Enter = Start works in the Mesen window (keys in `tools/emu-config/`).
- **Done:** phase 1 (recon): no earlier patch found; encoding, control codes, pointer and name tables, free-space candidates in
  `docs/re/text.md`; tile-drawn Japanese (15 blocks) in `docs/re/graphics.md`; `tests/test_recon.py` proves the tables.
- **Done:** phase 2 (debug tool), `tools/debug/`: `warp.lua` + `scenes.lua` reach any screen from a cold boot; `scenes.tsv` proves 107
  scenes (all 37 battle maps, every menu, results, both boards after The End); `view.py` shows every string id in the game's own
  box; `save.py` edits saves. `check.py` runs all of it (about 4 minutes). How the game's screens work: `docs/re/screens.md`.
- **Done:** phase 3 (identity build): `tools/textrom.py` takes out every string, name field, tilemap label and the name-entry prompt
  as raw bytes keyed by CPU address, and packs them back with new pointers; `build.py` runs on it, plus `bps.py`'s checksum.
  `tests/test_identity.py` proves the ROM comes back byte-identical and that moved strings keep their table slots.
- **Done:** phase 4 (extract): `tools/script.py extract` wrote all text to `script/*.json` (25 files, one per table; it skips files
  that exist, `--force` loses the English). `tests/test_script.py` proves
  that the Japanese encodes back to the original bytes and that the text ranges have no gap.
- **Done:** phase 5 (engine): proportional English in both text engines (`tools/engine.py`, `asm/`; how it works:
  `docs/re/english-engine.md`; fonts: `docs/fonts.md`). Windows are up to 26 cells wide, text is relocated, variables and names
  are drawn at their real width. The marker build shows every string id, the demo battle plays without flashing frames, and
  `docs/boxes.tsv` has pixels, lines and a shot for all 87 text groups; `tools/fit.py` checks `en` against it.
- **Next:** phase 6: fill `glossary.md` (still the template), then translate `script/*.json` to the budgets of `fit.py --budgets`.
- **For phase 6:** `{goto:nn}` puts the pen on cell nn: use it for columns and for "No" on the choice bar. Tight fields: terrain and
  status 40 px, commands and kingdoms 56, units, attacks and movement types 64; unit names on the stats screen 18 letters.
  `attack_ranges` is "(1)", "(2-3)": copy the codes. `label_name_entry_bottom` stays empty. The B3 dash in `kingdoms` 02 decodes
  as `－`: read it as ー. A text without `en` shows its slot and a filler in the normal build.
- **For the graphics phase:** still Japanese, all tiles: the kana grid of the name entry (its codes have to become letters too),
  the battle map's command buttons, マナ, マリョク and 日, the unit list's and result screen's labels, settings, buttons, banners.
- **Speed:** a text takes longer to draw than in Japanese; with the oversized markers the demo battle runs about 4% longer.
- **Not covered by the debug tool:** the scenario stubs of maps 33-35 (the game never draws them), battles between two pads.
- **Still guesses:** the free WRAM of the engine (seeded and toured, not proven for battles between two pads), the code that reads the ending string at $82:D979, the meaning of the map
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
