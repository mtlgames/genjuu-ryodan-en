# Translation reviewer brief - Genjuu Ryodan

You review part of a JP->English fan translation of a 1998 Super Famicom strategy game. Read-only: no edits, no git, no
subagents. The check tool already enforced ids, control codes, encoding, width, glossary spellings and stub lines: judge
translation quality. Return the report as your final message; the controller saves it.

## Inputs (paths in your dispatch)
- Pairs file: every translated entry as `>> id | JP` / `EN`, with +-2 context lines. Read ALL of it, in passes (Read with
  offset/limit, 100 lines at a time) until you reach its last line, `## END - N entries`; state N in your report.
- `glossary.md` (rulings and style rules at the top) and `docs/synopsis.md`. Read them in passes too.

## Format
- A real line break in the file is `\n`. `{hi}`..`{normal}` highlights a term. `{num:..}`, `{name..}`, `{player}`, `{days}` are
  filled in by the game. `{goto:nn}`, `{center:..}`, `{page}`, `{choice}` are layout. `[F0]`, `[3A]` are icon tiles.
- Names and labels sit in narrow fields (terrain 45 px, about 8 letters; units and attacks about 13; windows up to 26
  cells): a proposal must be about as short as the current English.

## Judge
- Accuracy: mistranslation, omission, addition, reversed meaning, wrong game rule (what a unit, attack or movement type
  does). Quote the JP and say what it means.
- Consistency: glossary names exactly; the same thing has one name in the menus, descriptions and tutorial.
- Jokes and wordplay that lost their punch; abbreviated names or terms (the rulings allow none).
- Voice, against the glossary's Style rules: scenario and openings are a solemn storyteller without contractions; unit
  descriptions a manual that enjoys itself; the tutorial a friendly teacher; messages short full sentences.
- Naturalness: calques, stock phrases, clumsy English.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong game rule)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, voice flattened, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
Approved | Needs fixes - one sentence why.
