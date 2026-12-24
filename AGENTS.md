# Genjuu Ryodan (Super Famicom) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `python -X utf8 tools/skill.py <script>.py ARGS` runs one of its scripts from any shell; never paste a `plugins/cache/<hash>` path.
Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.

## Commands (run from repo root)
- Setup (once per clone): `git config core.hooksPath tools/hooks`; `python -X utf8 tools/skill.py fetch_emu.py mesen`; the same with `asar`; copy `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`
- Build:    `python -X utf8 tools/build.py` -> build/genjuu-ryodan_en.sfc (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py` (tests; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/genjuu-ryodan_en.sfc --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     not written yet (phase 2: `tools/debug/warp.lua`, `tools/debug/scenes.tsv`); never ask the user to play to a scene
- Release:  `python -X utf8 tools/release.py --version X.Y` (written in phase 9; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Genjuu Ryodan (Japan) (NP).sfc` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). LoROM, 4 MB, 32 KB SRAM.
- Emulator: this repo's own copy in `tools/mesen/` (MesenCE qa-3; gitignored; URL in its `SOURCE.txt`; key map in `tools/emu-config/`). Assembler: `tools/asar/` (1.91).
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
