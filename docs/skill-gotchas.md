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
- emulator-qa.md §Screen tour: Japanese left on the screen can be found in the shots themselves: match the upper and lower half of
  every letter of the original font (64-bit ink masks) at every pixel, one colour at a time (numpy, 0.15 s a shot; `japanese()` in
  `tools/tour.py`). No tilemap needed, so mid-frame splits don't matter; 0 false alarms on 154 scenes, 91 of 113 original
  scenes found. It would have caught the save-slot name five phases earlier.
- emulator-qa.md §Stress saves: boot the load screen with a real save early: warps with an empty save never draw a used slot.
- platform-snes.md §Engine patching: a VWF that hands out font cells from a ring looks right in every warp from boot, and breaks when a
  player arrives with the ring elsewhere (screens lay graphics over font rows). Repeat the tour with other ring starts and compare
  the pictures (`tools/debug/ring.py` here), and count row uploads over graphics in a DMA probe (`tools/debug/tour.lua`).
- emulator-qa.md §Visual QA: a warp whose proof byte is a loading step gives a shot in mid-fade, and the reviewer passes it as a fade:
  the proof has to be the screen's idle step.
- pipeline.md §Release: `docs/release/` is ignored by the template's `release/` rule; the zip's README needs another folder.
- platform-snes.md §Engine patching: after hooking the letter loops, list every "code to tile" loop of the ROM again and tick each one off.
- pipeline.md §Extract: `tbl.py` escapes a kanji the font has twice (one-byte and two-byte) as `[XX][YY]`, which hides Japanese
  from the lint: list the code the game's text uses first, and test that no `[XX]` is left in the script.
