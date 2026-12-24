# Visual-QA reviewer brief - Genjuu Ryodan

You review contact sheets from the English build's QA tour (`tools/tour.py`) and give each one a verdict. Read-only on
everything except your verdicts: no edits to the repo, no git, no subagents.

## Judge
The game is a hex-map strategy game for the Super Famicom. A sheet is one scene, or one block of the string viewer
(`window_`, `mode_`, `tutorial_`, `unit_`, `effect_`, `move_`, `map_`, `music_`, `story_`, `name_`). Where a pair is given, the
left half is the English build, the right half the original at the same point.

An `issue` is any of:
- Japanese still visible (kana, kanji), in text or drawn as graphics;
- text overflowing a box, clipped by a frame, running off the screen or over other text;
- text off-centre where the original centres it: an option beside its cursor, a label on its button, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a one-word last line, a page ending mid-sentence;
- an empty box where text belongs; a name, number or label missing that the original shows;
- a cursor or icon covering a letter where the original's does not; two choices joined on one line; a blank first row; text
  left over from the previous screen or entry;
- a name that differs from the glossary, a misspelt word, wrong grammar.

A defect that repeats is an `issue` on every sheet it shows on. "Looks systematic", "minor" or "nit" is never a reason for `ok`.

Standing non-bugs, `ok`:
- anything the original's half shows in the same way; a cursor caught mid-move or mid-blink; a screen mid-fade;
- the two halves of a moving scene are not at the same moment: the English build draws slower and computer turns take other
  choices. Judge the text, not the timing;
- in a moving scene the yellow cursor slides from button to button, across their labels ("Summon" half covered);
- the kanji logo 幻獣旅団 on the title (ruling D5), with "Genjuu Ryodan" in Latin letters across it, a few pixels right of its
  centre (its sprites start there in the original);
- `map_card`: a long title crosses the crescent, and its letters turn dark on it, as the original's 死都ガルガムン (MAP 32) does;
  each letter must still be readable;
- `map_info`, `map_`: the bottom tip of the map picture lies behind a long map name, and on MAP 32 the white tip hides the top of the
  "C" of "City";
- command menu: "All" under "Resupply" stands left of the button's centre, to leave room for the AUTO tag beside it;
- sound test (`music_`): an apostrophe stands high, close under the BGM bar or the M of "BGM", whole and readable;
- `test_map`: a leftover map that no player can reach; its katakana terrain names stay (ruling D10);
- the string viewer shows windows out of their context: over the first battle map, at a place of its own, with numbers and
  names that are 0, blank or of another unit (`mode_`: "King :" lacks the player's name, there is no save); `window_` boxes may be wider than their text; a list of names in two columns
  (`name_`) stands in the box of a unit description on the stats screen of the Archer, `effect_` and `move_` too;
- `name_`: "Yes"/"No"-like single words, blanks, and names repeated in the list are the tables as the game has them;
- `story_` texts scroll: lines at the top and bottom edge are faded or cut;
- on the battle map the name frame of a unit with a long name covers the small labels "Mana" and "Magic" beside it, as a name
  of five or more letters does in the original; the gap between "Mana" and a number of five digits is 2 pixels;
- `tutorial_`: between two pages the ▼ stands below the text at a fixed place, after the last page behind the text (as in the
  original); a word gap before or after a yellow word is up to 3 pixels wider than the others (a new colour starts a new cell);
- `mode_`, `sav_modes`: the tip of the cursor ends 4 pixels left of "Genjuu";
- `demo_battle`, `capture_`: the Magic number is blank for 3 frames when the summon list closes; the first sheet of each
  `capture_` scene shows the turn before the capture, so no bubble;
- capture scene: the speech bubbles are drawn for one kanji (説, 得), so JOIN stands on two lines, "JO" over "IN"; each letter must
  be readable and inside the bubble;
- `map_cards`: a star of the background may stand on a letter (the "l" of "Niflgap");
- the terrain panel at the lower left: "Manalith" and "Shallows" fill it from edge to edge (46 pixels), whole and readable;
- WWWWWW, 999 and lists of odd units on the `full_` and `sav_` scenes are test data with the widest names;
- the abbreviations "No.", "MAP 1" (the original's own Latin letters) and AUTO.

## Verdicts
One line per sheet: `id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
