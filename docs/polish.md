# Polish list (Minors of the reviews; phase 7 ticked each: fixed, or `waived: reason`)

Suggested lines are not measured: run `fit.py` after each. A changed text re-opens its chapter in `work/qa/story/manifest.tsv`.

## Story
- [x] `82AE9C` - "his men" forgets the fairies in the army - fixed: "his troops"
- [x] `82C401` - "its heirs" is far from "the Dragon King" - fixed
- [x] `82AAD4` - "she said" reads as the queen speaking, not Grinhild - fixed
- [x] `82A2D1` - "That was his plan..." is chatty - fixed: "Such was his plan..."
- [x] `82BAF0` - "behind his back" suggests secrecy - fixed: "behind him..."
- [x] `82BE37` - lost echo of "all living things" - fixed: "All living things!"
- [x] `82CA1A` - "Gargamun, Dead City", but "city of the dead" in `82BCFA` and `82D97B` - waived: "Gargamun, City of the Dead" is 186 px, the
  narrowest place of a map name has 148

## Units and battle terms
- [x] `85A610` - Elf Hero is a person, not "it" - fixed
- [x] `848DD0` - "Reload" is "resupply" everywhere else - waived: the Japanese has another word here too (たまこめ, not ほきゅう)
- [x] `859D1C` - "Cure friendly units'..." reads as an order - fixed
- [x] `859BD7` - "guardian spirits" reads literally among real ghosts - fixed: "guardian angels, so to speak"
- [x] `85AAE7` - the wink of 手も足も出ない is lost - fixed: "it can't lay a fin on flyers"

## Handbook and interface
- [x] `85CB5F` - "Story Mode", but the board reads Genjuu Ryodan - fixed
- [x] `85B6FA` - "a magic power called Mana" one page before "Magic" is defined - fixed: "mystic power"
- [x] `85C7F9`, `85C92E`, `85CB29` - an order, then a doubt - fixed: "Ending your turn." and so on
- [x] `85C964` - "wants" clashes with plural-looking unit names - fixed: "would like to fight"
- [x] `848AEB` - "Hellgate" and the map "The Gate of Death" are one place - waived: "Death Gate" is 57 px, the panel has 47
- [x] `85C886` - "Already supplied!" beside "Resupply" - fixed: "Already resupplied!", its window is one cell wider
- [x] `81EF88` - "Best Days" for the fewest days to clear - waived: "Fewest Days" is 66 px, the field has 56

## Rounds after the polish pass
- [x] 17 more Minors of the next two story-pass rounds - fixed
- [x] `82C4FD` "begun to tire", `82BE37` "Make this miracle complete!", `85A2F4` first sentence without a verb, `85AB3A` comparison with
  the Priest - waived: taste, the meaning is right; each further round only brought new ones of this kind
- [x] `85B348` - "floating units", while descriptions say flyers - waived: the Japanese says 浮遊, not 飛行, here

## Graphics and engine
- [x] unit panel on the battle map, the name frame hides "Mana:" and "Magic:" - fixed for names of up to 5 cells (Soldier, Knight): the
  labels moved next to the numbers, without a colon. A longer name still covers them, like a name of 5 or more letters in the Japanese
- [x] `mark_*` in `tools/gfx.py`, SL / CH / ST are abbreviations - fixed: z z, a heart and a boulder (D11)
- [x] stats screen, uneven gaps in the unit name - fixed: `stats_name` in `asm/names.asm` draws it proportionally
- [x] `info_stones` in `tools/gfx.py`, "Manaliths" has no colon - fixed

## Phase 6 review, round 2, and phase 7 review
- [x] `bubble_*_1`, the capture scene says "USI": two pixels of 得 are left in the bubble - fixed; `test_bubbles_are_cleared` finds such pixels
- [x] `bubble_*`, MANA comes before GIVE - waived: MANA is legible only in the first bubble. The second one is narrower at the top, there
  the M runs into the outline and reads "WA" (tried on screen); the units that say it may talk roughly (クレ)
- [x] `bubble_*_5`, the E of the small GIVE runs into the outline - fixed: one pixel up
- [x] D10, the test map stays Japanese by the agent's own choice - waived: listed for the owner in `docs/status.md`, to name in the final report
- [x] `docs/status.md`, "15 blocks" - fixed
- [x] `magic`, the name frame cuts the M beside "Soldier" - fixed: one pixel to the right, whole in `map_unit`
- [x] `85CB5F` - "in many ways" could belong to "cleared" - waived: taste, it is the caption of the Free Play board, where only the right reading makes sense
- [x] `tests/test_insert.py`, no write log - waived: the build overwrites its own writes on purpose; the reason stands in the test
- [x] `tests/test_insert.py`, only the starts of the tables were searched for readers - fixed: every moved string
- [x] `bubble_*`, JOIN on two lines, "JO" / "IN" - waived: the bubble holds one 16-pixel kanji, four letters in a row do not fit
- [x] `title`, "Genjuu Ryodan" a few pixels right of the centre - waived: its sprites start there in the original, their place was not found
- [x] terrain panel, "Manalith" from edge to edge - waived: 45 px in a panel of 46, the name of the thing the game is about

## Phase 9, playtest of the release candidate
- [x] unit panel, a piece of a long name's frame stays over the Mana and Magic numbers when the cursor leaves the unit - fixed: the game
  cleared 10 columns (`$80:AFAB`), the frame has up to 12
- [x] unit panel, the frame of "Falcon Knight" is a cell wider than the name - fixed. A frame of 9 or 10 cells still covers the first
  digits of the numbers while the cursor is on the unit - waived: the original's 8-letter names cut the first digit too
- [x] letters of other texts in the summon list, info sheets, terrain and unit names, the tutorial and the name entry - fixed: a font cell
  is not given out while a map on the screen shows it (`docs/re/english-engine.md`)
- [x] `85C99E` - "Part with this unit?" also stands for two units - fixed: "the rest"
- [x] `85C92E` - "Saving the game. Are you sure?" reads like a warning - fixed: "Do you want to save the game?"
- [x] `82A13B` - "to his still young prince / and his ill-fated life" joins the wrong words - fixed: a comma
- [x] `82A917` - present tense in the narration - fixed: "never forgave those who trespassed"
- [x] `82B497` - "Catapult corps" - fixed: "Corps", as in the unit names
- [x] `85C980` - "Birdman / and others want to" has no article - waived: the name is a variable, "a" or "the" is wrong for half of them
- [x] battle scene, the marks of a status cover the first letters of a 10-cell name (Dragon Knight) - waived: three marks and their counts
  are one block of the original, 8 pixels wider than the heart they replace; only the longest names reach it
- [x] map info, "Manaliths" is 2 pixels from a number of two digits - waived: 36 px between the flag and the number, the word takes all of them
- [x] tutorial, a wide gap after a yellow word - waived: a colour change starts a new cell, up to 7 pixels
- [x] `85A9E9`, `85AE3D`, `82B669` - an unclear "It", a sentence hard to follow, a manual's word in the story - fixed
- [x] `82BF6A` - the stub of map 26 has another name than the map - waived: the Japanese has both, and it is never drawn
- [x] `859BD7` - "guardian angels ... a fast ground unit" mixes one and many - waived: every corps is both in the manual
- [x] `82BE37`, `82B497`, `82CA1A`, `85AB3A`, `848D80`, `85A54C` - other wordings from the last story review - waived: taste, no error; the
  earlier rounds passed these lines, and "City of the Dead" and "Forest Spanking" do not fit their fields
- [x] The End, the board after a whole game said "ats Fly D" instead of "Days Out" (found by `replays.py`, no warp shows it) - fixed: the
  screen loads its font by itself, so its label now clears the cells of the screens before; `tools/debug/used.lua` repeats the state
