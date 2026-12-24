# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9 (release) is done and published: `v1.0` (`release/Genjuu_Ryodan_EN_v1.0.zip`) is verified and published on GitHub (its check in `docs/status.json` exits 0,
  2026-12-25). 322 sheets of the tour judged, none open. What was accepted and why: end of `docs/polish.md`, standing non-bugs in `docs/visual-qa-brief.md`.
- **Done:** phase 0 (setup): wiring, Mesen (MesenCE qa-3) and asar 1.91, smoke route to the save-slot menu. Doctor passes, the guard
  blocks the in-session canary, and Enter = Start works in the Mesen window (keys in `tools/emu-config/`).
- **Done:** phase 1 (recon): no earlier patch found; encoding, control codes, pointer and name tables, free-space candidates in
  `docs/re/text.md`; tile-drawn Japanese in `docs/re/graphics.md`; `tests/test_recon.py` proves the tables.
- **Done:** phase 2 (debug tool), `tools/debug/`: `warp.lua` + `scenes.lua` reach any screen from a cold boot; `scenes.tsv` proves 123
  scenes (all 37 battle maps, every menu, every capture animation, results, both boards after The End); `view.py` shows every string id in the game's own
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
- **Done:** phase 6 (translate): all 752 entries (`batches.py lint`: 0 problems), reviewed per batch and per chapter
  (`work/qa/story/`); rulings in `glossary.md`, plot in `docs/synopsis.md`. All graphics text is redrawn by `tools/gfx.py` during
  the build (survey and scenes: `docs/re/graphics.md`); the kanji logo on the title stays (D5). The phase review's two Important
  findings are fixed: the speech bubbles of the capture scene (scenes `capture_*`) and the line for several recruits
  (`recruits`); all banks were swept again.
- **Done:** phase 7 (insert, fit, check): `docs/polish.md` is ticked (texts reviewed again), `tools/check.py` runs the tests, the
  text lint and the width gate. New: `tests/test_insert.py` (writes only inside `tools/allowed.txt` and the hooks, pointer slots,
  branches into hooks, readers of moved strings). The phase review's findings are fixed or waived in `docs/polish.md`
  ("USI" in the capture bubbles was the Important one).
- **Done:** phase 8 (QA in the emulator): `tools/tour.py` shows every scene and string as sheets (161 groups, none with Japanese
  left), the original beside them (`--jp`); every sheet has a verdict of the review agent (`vqa.py`, D8), `textcover.py` counts every
  string as shown, the stress saves and full lists (`sav_`, `full_`) are in the tour. Found and fixed: Japanese font in the save
  slots, unit lists of 20, prompts off-centre, the Mana label under numbers of five digits, attack names against their numbers.
- **Done:** phase 9, playtest of the release candidate: seven sessions (new game and tutorial, five stretches of the story, the side
  modes). Their findings are at the end of `docs/polish.md`; the main one, letters of other texts on the screen, was the engine
  giving out font cells that a map still showed (`docs/re/english-engine.md`). `tools/debug/replays.py` plays the seven button logs
  (`tools/routes/play_*.txt`) again with the tour's checks, `tools/debug/ring.py` the tour with the cells used up in another order.
- **Next QA round (after any change):** `tour.py [NAME..]`; `qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*sheet*.png"
  --build build/genjuu-ryodan_en.sfc`; `qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --size 21 --out-dir work/qa/chunks`;
  `vqa.py claude:claude-opus-5-6:high CHUNK.. --verdicts work/qa/verdicts --jp work/qa/tour_jp --jobs 8`; `qa_gate.py check`. Unchanged
  sheets keep their verdicts.
- **Changing a text:** write JP/EN pairs through `tools/batches.py fix`, then `batches.py lint`, `fit.py`, build. `{goto:nn}` puts the
  pen on cell nn. `label_name_entry_bottom` stays empty.
- **Next:** v1.0 is published and rebuildable/downloadable workspace files are cleaned (`tools/clean.py`). After any later change: restore tools if needed (`fetch_emu.py mesen`, `fetch_emu.py asar`), run the QA round above, then
  `tools/release.py --version X.Y` builds and checks a new zip (`release/` is not in git).
- **Speed:** a text takes longer to draw than in Japanese; with the oversized markers the demo battle runs about 4% longer.
- **Not covered by the debug tool:** the scenario stubs of maps 33-35 (the game never draws them).
- **Still guesses:** the free WRAM of the engine (seeded and toured, `pads_battle` too), the code that reads the ending string at $82:D979, the meaning of the map
  flag bits.
- **Open bugs:** none.
- **Waiting on the user:** nothing that blocks. To name in the final report: the leftover test map stays Japanese (D10, not asked).

## Known so far

- LoROM, 4 MB, SlowROM, 32 KB SRAM, header title ゲンジュウリョダン. Axela, 1998 (Nintendo Power).
- Text and graphics are uncompressed. Two engines with separate fonts (8x16 menu, 16x16 story); neither font has Latin letters.
- Unit names exist three times (short, stats screen in its own glyph set, inside descriptions) and must agree.
- Boot: Axela and Cyber-Tech logos, zooming logo, title. Start at frame 900 finishes the title, a second Start opens the
  save-slot menu (つづきをする, きろくをうつす, あたらしくはじめる, きろくをけす). A new game goes on to a kana name entry.
- The game keeps a BATTLE TEST menu (scene `battle_test`): any two units, attacks and terrains, good for checking battle labels.
