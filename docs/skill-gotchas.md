# Gotchas for the skill

One line each: the reference file it belongs in, then the fact.

- emulator-qa.md §Debug tool: a main loop copied to WRAM can still be hooked with `L.on_exec` at its WRAM address; warping at the
  first dispatch after boot instead of the idle title saved 640 frames per scene.
- emulator-qa.md §Debug tool: a string viewer needs no register writes in Mesen: patch the `LDA #id` operand with
  `emu.write(L.rom_off(a), v, emu.memType.snesPrgRom)`; the change lives only in the emulator's memory.
- emulator-qa.md §Debug tool: `L.shot(name)` writes the name as given: add `.png` yourself or `sheet.py` finds nothing.
- emulator-qa.md §Debug tool: the computer's turn runs through the same screen states as the player's, so a warp step keyed on the
  state alone fires in the wrong turn; key it on the day or the side too.
- graphics.md §Survey: a transfer table doesn't list copies made by a direct call to the copy routine; list those callers too.
- graphics.md §Survey: a greyscale sweep hides lettering drawn in neighbouring colour numbers (speech bubbles in the sprite banks);
  sweep in 15 contrasting colours, and look at the sprite banks too, not only at the ones that look like text.
- translation.md §Review: `qa_gate.py verdict` turns an `ok` report into `issue` when the reviewer writes anything after "None." under
  Critical or Important; ask for "None." alone, and read the report when verdict and assessment differ.
- graphics.md §Edit and re-import: a screen can keep two maps that show the same label tiles; after a redraw that moves the label,
  look at every state of the screen, or the second map shows the new tiles in the old order. Search the ROM for the label's map words.
- platform-snes.md §Engine patching: tile 0 (or the map's fill tile) of a font area fills every empty cell: never draw into it.
- pipeline.md §Recon: short labels can be ready-made tilemap words in the code banks; scan for font tile numbers with one
  attribute as well as for character codes.
- pipeline.md §Extract: `tbl.py` escapes a kanji the font has twice (one-byte and two-byte) as `[XX][YY]`, which hides Japanese
  from the lint: list the code the game's text uses first, and test that no `[XX]` is left in the script.
