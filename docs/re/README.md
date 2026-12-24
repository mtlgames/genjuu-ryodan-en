# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | Encoding, the two text engines and fonts, control codes, pointer and name tables, free space | verified, except free space and the ending's reader |
| [graphics.md](graphics.md) | Transfer table, survey of Japanese drawn as tiles | verified for toured screens; the rest from the static sweep |
| [screens.md](screens.md) | Main loop, screen and step numbers, WRAM, save layout, window calls | verified through the debug tool |
| [english-engine.md](english-engine.md) | The proportional text engine of the patch, its hooks and what the NMI allows | verified in the marker build |

No earlier translation was found (web search, 2026-12-25). tcrf.net and its subdomains were not opened, by project rule.
