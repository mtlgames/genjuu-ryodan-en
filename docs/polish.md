# Polish list (Minors of the story pass; phase 7 ticks each: fixed, or `waived: reason`)

Suggested lines are not measured: run `fit.py` after each. A changed text re-opens its chapter in `work/qa/story/manifest.tsv`.

## Story
- [ ] `82AE9C` - "his men" forgets the fairies in the army - `King {player} pressed his troops\nto capture the Manalith`
- [ ] `82C401` - "its heirs" is far from "the Dragon King" - `who had defeated\nthe Dragon King's heirs,`
- [ ] `82AAD4` - "she said" reads as the queen speaking, not Grinhild - `The way into the palace,\nGrinhild said, lay beyond`
- [ ] `82A2D1` - "That was his plan..." is chatty - `Such was his plan...`
- [ ] `82BAF0` - "behind his back" suggests secrecy - `could already be heard\nbehind him...`
- [ ] `82BE37` - lost echo of "all living things" - `All you living things!\nMake this miracle\ncomplete!`
- [ ] `82CA1A` - "Gargamun, Dead City", but "city of the dead" in `82BCFA` and `82D97B` - `Gargamun, City of the Dead` if it fits

## Units and battle terms
- [ ] `85A610` - Elf Hero is a person, not "it" - `Their long-range Longbow is a\nterror to flyers and ground units\nalike. With Ninja Walk they go\nanywhere. The best ranged anti-air\nunit.`
- [ ] `848DD0` - "Reload" is "resupply" everywhere else - `Resupply`
- [ ] `859D1C` - "Cure friendly units'..." reads as an order - `They cure friendly units' status\nailments with Water Words. Their\nPrayer is weak as attack magic, but\nlays to rest undead units that would\nrise again, such as the Skeleton.`
- [ ] `859BD7` - "guardian spirits" reads literally among real ghosts - `Earthling's guardian angels, so to\nspeak: a fast ground unit that beats\nthe Knight in attack and movement.\nTheir God Aura spell cures the\nstatus ailments of friendly units.`
- [ ] `85AAE7` - the wink of 手も足も出ない is lost (optional) - `A giant beast of the water with\nmonstrous attack power: the\nstrongest water unit. But with no\nanti-air attack, it can't lay a fin\non flyers.`

## Handbook and interface
- [ ] `85CB5F` - "Story Mode", but the board reads Genjuu Ryodan - `Play the maps you have cleared in\nGenjuu Ryodan in many ways.`
- [ ] `85B6FA` - "a magic power called Mana" one page before "Magic" is defined - `To summon a unit, you need a\nmystic power called {hi}Mana{normal}.`
- [ ] `85C7F9`, `85C92E`, `85CB29` - an order, then a doubt - first lines `Ending your turn.` / `Saving the game.` / `Erasing Save {numpad:00FA08}.`
- [ ] `85C964` - "wants" clashes with plural-looking unit names ("Tentacles wants to fight") - `{name:05A00A}\nwould like to fight\nat your side!`
- [x] `848AEB` - "Hellgate" and the map "The Gate of Death" are one place - waived: "Death Gate" is 57 px, the panel has 47
- [x] `85C886` - "Already supplied!" beside "Resupply" - waived: "Already resupplied!" needs a second line, window_10 has one
- [x] `81EF88` - "Best Days" for the fewest days to clear - waived: "Fewest Days" is 66 px, the field has 56

## Graphics and engine (Minors of the phase 6 review)
- [ ] unit panel on the battle map - the name frame hides the start of "Mana:" and "Magic:" even for short names ("Soldier" leaves "na:"); the Japanese へいし hid nothing - move the labels or the frame
- [ ] `mark_*` in `tools/gfx.py` - SL / CH / ST are abbreviations (D4) in cells one tile wide that no known scene shows - icons, or an exception in `docs/decisions.md`
- [ ] stats screen, unit name in the large font - uneven gaps, "Kni ght", "Sol di er" (scenes unit_stats, map_summon_stats) - check how `tools/engine.py` advances narrow letters
- [ ] `info_stones` in `tools/gfx.py` - "Manaliths" has no colon, "Units:", "Mana:" and "Magic:" beside it do - add it if it fits, else drop all four
