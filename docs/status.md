# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Last build: the unedited original (2026-12-25).
- **Done:** phase 0 (setup): wiring, Mesen (MesenCE qa-3) and asar 1.91, smoke route to the save-slot menu. Doctor passes, the guard
  blocks the in-session canary, and Enter = Start works in the Mesen window (keys in `tools/emu-config/`).
- **Next:** phase 1: look for earlier patches, then encoding, pointers, compression, graphics-text survey into `docs/re/`.
- **Open bugs:** none.
- **Waiting on the user:** nothing.

## Known so far

- LoROM, 4 MB, SlowROM, 32 KB SRAM, header title ゲンジュウリョダン. Axela, 1998 (Nintendo Power).
- Boot: Axela and Cyber-Tech logos, zooming logo, title. Start at frame 900 finishes the title, a second Start opens the
  save-slot menu (つづきをする, きろくをうつす, あたらしくはじめる, きろくをけす). A new game goes on to a kana name entry.
