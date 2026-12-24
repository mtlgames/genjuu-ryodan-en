# Genjuu Ryodan English translation

Unofficial English fan translation of **Genjuu Ryodan** (幻獣旅団, Super Famicom, Axela, 1998): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Story: openings, map introductions, ending | Translated |
| Menus, units, attacks, terrain, descriptions, tutorial, messages | Translated |
| Text drawn as graphics: boards, buttons, banners, speech bubbles | Translated |
| Title logo | Japanese logo kept, with the English name over it |
| Name entry | Latin letters |
| Staff roll | English (the game has no voiced lines) |

Known issues: none known; see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/genjuu-ryodan-en
cd genjuu-ryodan-en
# copy your dump to: rom/Genjuu Ryodan (Japan) (NP).sfc
#   (4194304 bytes, SHA-1 ea5c8080945d6923e40e4ac7bd37526e64df30a1; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/genjuu-ryodan_en.sfc
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Axela's and is included only so
the translation can be checked against it. Genjuu Ryodan is (c) Axela; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
