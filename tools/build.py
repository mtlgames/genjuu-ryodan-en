"""build.py: check the dump and write build/genjuu-ryodan_en.sfc.

    python -X utf8 tools/build.py

The text of script/*.json is packed into the ROM (English where there is some, else Japanese), then the header checksum
is rewritten. Without any English the output is the original ROM."""
from pathlib import Path

import bps
import check_rom
import script
import textrom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Genjuu Ryodan (Japan) (NP).sfc"
OUT = ROOT / "build" / "genjuu-ryodan_en.sfc"


def build():
    rom = ROM.read_bytes()
    return bps.snes_checksum(textrom.pack(rom, script.load(rom)))[0]


if __name__ == "__main__":
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    OUT.unlink(missing_ok=True)  # a failed build must not leave a stale ROM behind
    OUT.write_bytes(build())
    print(f"wrote {OUT.relative_to(ROOT)}")
