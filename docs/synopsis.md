# Synopsis - Genjuu Ryodan

A turn-based strategy game on hexes (Axela, 1998). There is no dialogue: a storyteller introduces each of the 33 campaign
maps, five openings divide the kingdoms, one ending closes it. The hero is named by the player ({player}) and never speaks
except in the last introduction. Every fact below is from the extracted script.

## Story
scripts: openings.json map_names.json scenario.json ending.json

- **Before:** the Death Emperor Skull Kaiser comes out of Niflgap, a dead volcano in the far north, with an army of the dead.
  Beloborg, the human empire of the north, invades its neighbours "to protect the world of men" and ruins Earthling. The old
  king dies on a nameless isle in the south and leaves everything to his young prince, King {player}.
- **Earthling (maps 0-5):** the isles, the Ring of Baldar, the Narling Valley, then Earthling Castle, the king's birthplace.
  Setup: the occupation force has grown strangely weak. Payoff: opening 4 (Beloborg was being bled by Skull Kaiser in the north).
- **Noatun, the fairies (6-12):** fairies see humans as enemies. The king saves Grinhild, the queen's daughter, from Dagon's
  flying corps above the Falls of Ishtar; she guides him to the palace in the sky; queen Cornouaille revives the old alliance.
- **Dagon, the demon beasts (13-19):** no true nation, only strong and weak. The king looks for the Dragon King to unite them,
  gives up, and is met by the Dragon King's heirs. Reveal (opening 3): the Dragon King had long left this world. The army of
  humans, fairies and beasts now earns the name Genjuu Ryodan; before that it is "the Earthling expeditionary force".
- **Beloborg (20-25):** the plains, the graves, the capital Drachenstein, the last stand of the Dragon Knights.
- **Gargamun, the dead (26-32):** the Gate of Death, ice, Necromancers, the Great Abyss (the caldera of Niflgap), the city of
  the dead, the duel with Skull Kaiser. "The miracle has already begun."
- **Ending:** Gargamun is burned, the smoke tells the world the war is over; the king lives past a hundred.
- Scenario 21-23 (hex) are stubs the game never draws: only the name of the map.

## Units and battle terms
scripts: units.json units_stats_screen.json unit_descriptions.json movement_types.json movement_descriptions.json attacks.json attack_effects.json attack_ranges.json skills.json status.json

The unit names exist twice (short, stats screen) and return inside the descriptions; they must agree.

## Handbook and interface
scripts: tutorial.json windows.json commands.json kingdoms.json terrain.json music_names.json label_*.json

Mana is the money (it summons and resupplies units), Manaliths are the crystals that give it, and Magic
(マリョク) is the mana a side gains every turn. A turn is a day.
