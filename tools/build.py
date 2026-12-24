"""build.py: check the dump and write build/genjuu-ryodan_en.sfc.

    python -X utf8 tools/build.py            English text; a text without English shows its [slot] and a filler
    python -X utf8 tools/build.py --marker   build/marker.sfc: markers everywhere, to measure the boxes

engine.py puts the text of script/*.json, the fonts and the English engine (asm/) into the ROM, then the header checksum is
rewritten."""
import sys
from pathlib import Path

import bps
import check_rom
import engine
import script

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Genjuu Ryodan (Japan) (NP).sfc"
OUT = ROOT / "build" / "genjuu-ryodan_en.sfc"
MARKER = ROOT / "build" / "marker.sfc"


def build(marked=False):
    rom = ROM.read_bytes()
    return bps.snes_checksum(engine.apply(rom, script.english(rom, marked)))[0]


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--marker"]):
        sys.exit(__doc__)
    check_rom.check()
    out = MARKER if sys.argv[1:] else OUT
    out.parent.mkdir(exist_ok=True)
    out.unlink(missing_ok=True)  # a failed build must not leave a stale ROM behind
    out.write_bytes(build(bool(sys.argv[1:])))
    print(f"wrote {out.relative_to(ROOT)}")
