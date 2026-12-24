# Genjuu Ryodan (Super Famicom) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `python -X utf8 tools/skill.py <script>.py ARGS` runs one of its scripts from any shell; never paste a `plugins/cache/<hash>` path.
Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.

## Commands (run from repo root)
- Setup (once per clone): `git config core.hooksPath tools/hooks`; `python -X utf8 tools/skill.py fetch_emu.py mesen`; the same with `asar`; copy `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`
- Build:    `python -X utf8 tools/build.py` -> build/genjuu-ryodan_en.sfc (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py` (tests; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/genjuu-ryodan_en.sfc --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/skill.py emu.py build/genjuu-ryodan_en.sfc --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='win'" --frames 1300 --sheet` (scenes: `tools/debug/scenes.lua`, proof and frames: `scenes.tsv`); never ask the user to play to a scene
- Strings:  `python -X utf8 tools/debug/view.py window 13 --to 19` shows string ids in the game's own boxes; `--all` for every id
- Marker:   `python -X utf8 tools/build.py --marker` -> build/marker.sfc (every text shows its slot); pass it to `view.py` with `--rom`
- Fit:      `python -X utf8 tools/fit.py` (every English line against its box in `docs/boxes.tsv`; `--budgets` lists pixels and lines)
- Flashes:  `python -X utf8 tools/debug/demo.py` (plays the demo battle, 30 s; after engine changes)
- Saves:    `python -X utf8 tools/debug/save.py --help` (edit a battery save)
- States:   `python -X utf8 tools/debug/check.py` rebuilds `work/states/`, boots the edited saves, shows every string (after engine, font or graphics changes)
- Tour:     `python -X utf8 tools/tour.py [NAME..]` (every scene and string as sheets, finds Japanese left on the screen, logs text coverage; `--jp` = the original, once), then `python -X utf8 tools/debug/ring.py` (same scenes, font cells used up in another order), `qa_gate.py init`, `vqa.py` (`docs/status.md`)
- Replays:  `python -X utf8 tools/debug/replays.py` (the playtesters' button logs again on this build, with the tour's checks; 20 min, in the background; after engine changes)
- Centred:  `python -X utf8 tools/debug/centre.py` (one-line boxes and Yes/No buttons in the tour's shots, by `inkbox.py`)
- Release:  `python -X utf8 tools/release.py --version X.Y` (written in phase 9; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Genjuu Ryodan (Japan) (NP).sfc` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). LoROM, 4 MB, 32 KB SRAM.
- Emulator: this repo's own copy in `tools/mesen/` (MesenCE qa-3; gitignored; URL in its `SOURCE.txt`; key map in `tools/emu-config/`). Assembler: `tools/asar/` (1.91).
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/*.json` (format and extractor: `tools/script.py`). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
