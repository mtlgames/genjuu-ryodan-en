# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 are the owner's standing answers, given with the unattended run's prompt.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-25 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-25 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-25 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-25 | Abbreviations | engine work first (default), abbreviate | Not asked; the skill's default: engine work first, full names and terms |
| D5 | 2026-12-25 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); the original Japanese logo stays only if it has no official English version |
| D6 | 2026-12-25 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through every checkpoint |
| D7 | 2026-12-25 | Existing saves or savestates | - | None: build the debug tool |
| D8 | 2026-12-25 | Review agent | - | `claude:claude-opus-5-6:high` through the skill's `review_agent.py` |
| D9 | 2026-12-25 | Publishing | - | Phases are committed and pushed to main; no GitHub release and no change of the repo's visibility: the run ends at a verified release zip (replaced by D12) |
| D10 | 2026-12-25 | Leftover test map with katakana terrain names (`docs/re/graphics.md`, $AA:DEC0) | redraw, keep | Not asked; kept Japanese: no code goes to that screen, so no player sees it |
| D11 | 2026-12-25 | Status marks 眠 ゆ 石 (8x8 tiles, on no known screen) | abbreviate (SL, CH, ST), pictures | Not asked; pictures (z z, heart, boulder): no English word fits 8 pixels and D4 allows no abbreviation |
| D12 | 2026-12-25 | Publish and clean up | - | User instructed to publish v1.0 (make repo public, create GitHub release with v1.0 zip) and run `tools/clean.py --yes` |
