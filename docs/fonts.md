# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/menu.txt` | Ark Pixel 12px proportional, latin (https://github.com/TakWolf/ark-pixel-font, 2026.11.10) | OFL 1.1, `fonts/ark-pixel-OFL.txt` | yes, as rendered glyphs | menus, windows, names, tutorial | rasterised by `tools/makefont.py`; W redrawn 7 pixels wide |
| `fonts/story.txt` | DotGothic16 (https://github.com/fontworks-fonts/DotGothic16, 1.100) | OFL 1.1, `fonts/DotGothic16-OFL.txt` | yes, as rendered glyphs | story, map and music titles, unit name on the stats screen | rasterised by `tools/makefont.py`; the build trims the letters to their own width |
| `fonts/display.txt` | Almendra Bold (https://github.com/google/fonts/tree/main/ofl/almendra, by Ana Sanfelippo) | OFL 1.1, `fonts/Almendra-OFL.txt` | yes, as rendered words | title, mode boards, WIN/Draw banners | the words rasterised by `tools/makefont.py display`; colours and shadow by `tools/gfx.py` |
