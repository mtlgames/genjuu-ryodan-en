# Story reviewer brief - Genjuu Ryodan

You read one chapter of a JP->English fan translation of a 1998 Super Famicom strategy game straight through, the way a player
meets it, judging what a review line by line can't see. Read-only: no edits, no git, no subagents. Return the report as your
final message.

## Inputs (paths in your dispatch)
- Chapter file: `>> id | speaker | JP` / `EN`. Read ALL of it before judging, in passes (Read with offset/limit, 100 lines at a
  time), until you reach its last line, `## END - N entries`. No entry has a speaker: it is all narration, manual or interface.
  In the story chapter the five openings come first, then the map names, the scenario texts in map order and the ending; the
  synopsis says where each opening belongs.
- `docs/synopsis.md` (plot, setups and payoffs) and `glossary.md` (rulings and style rules at the top).

## Judge, across the whole chapter
- Continuity: setups, callbacks and references back are kept; nothing gives a later reveal away early; a unit, attack, place or
  rule has one name and one behaviour everywhere.
- Voice: one storyteller from the first opening to the ending (solemn, past tense, no contractions); one manual writer with a
  sense of humour for the descriptions; one friendly teacher for the tutorial. Name the line where the voice drifts.
- Emotion: grief, awe and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong rule)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
