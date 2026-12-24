"""build.py: check the dump and write build/genjuu-ryodan_en.sfc.

    python -X utf8 tools/build.py            English text; a text without English shows its [slot] and a filler
    python -X utf8 tools/build.py --marker   build/marker.sfc: markers everywhere, to measure the boxes

engine.py puts the text of script/*.json, the fonts and the English engine (asm/) into the ROM, then the header checksum is
rewritten."""
import json
import re
import sys
from pathlib import Path

import bps
import check_rom
import engine
import script
from textscan import off

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Genjuu Ryodan (Japan) (NP).sfc"
OUT = ROOT / "build" / "genjuu-ryodan_en.sfc"
MARKER = ROOT / "build" / "marker.sfc"


def build(marked=False):
    rom = ROM.read_bytes()
    return bps.snes_checksum(engine.apply(rom, script.english(rom, marked)))[0]


def lists(new):
    """build/strings.tsv (id, address in this ROM) and build/text.tsv (id, group, jp, en), for textcover.py and qa_gate.py."""
    layout = dict(re.findall(r"^!(\w+) = \$(\w+)$", (engine.GEN / "layout.asm").read_text("utf-8"), re.M))
    place = {group: (table, 0) for table, group in engine.POINTERS.items()} | {
        label: ("LABEL_PTRS", i) for i, label in enumerate([*engine.LABELS, *engine.SLOT_LABELS])}
    texts = [(e["id"], path.stem, e["slots"][0], e["jp"], e["en"]) for path in sorted(script.SCRIPT.glob("*.json"))
             for e in json.loads(path.read_text("utf-8")) if e["en"]]
    texts += [(f"slot_{en.strip()}", en, 0, "", en) for en in engine.SLOT_LABELS]
    strings = []
    for key, group, slot, _, _ in texts:
        if group in place:  # units_stats_screen repeats the names of units
            table, first = place[group]
            at = off(engine.TABLES_AT & 0xFF0000 | int(layout[table], 16)) + 3 * (first + slot)
            strings.append(f"{key}\t{int.from_bytes(new[at:at + 3], 'little'):06X}\n")
    (OUT.parent / "strings.tsv").write_text("".join(strings), "utf-8", newline="\n")
    (OUT.parent / "text.tsv").write_text("id\tgroup\tjp\ten\n" + "".join(f"{k}\t{g}\t{jp}\t{en}\n" for k, g, _, jp, en in texts),
                                         "utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--marker"]):
        sys.exit(__doc__)
    check_rom.check()
    out = MARKER if sys.argv[1:] else OUT
    out.parent.mkdir(exist_ok=True)
    out.unlink(missing_ok=True)  # a failed build must not leave a stale ROM behind
    out.write_bytes(build(bool(sys.argv[1:])))
    if out == OUT:
        lists(out.read_bytes())
    print(f"wrote {out.relative_to(ROOT)}")
