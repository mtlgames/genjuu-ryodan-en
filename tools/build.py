"""build.py: check the dump and write build/genjuu-ryodan_en.sfc.

    python -X utf8 tools/build.py

Nothing is edited yet: the output is the original ROM."""
from pathlib import Path

import check_rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Genjuu Ryodan (Japan) (NP).sfc"
OUT = ROOT / "build" / "genjuu-ryodan_en.sfc"


def build():
    return ROM.read_bytes()


if __name__ == "__main__":
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    OUT.unlink(missing_ok=True)  # a failed build must not leave a stale ROM behind
    OUT.write_bytes(build())
    print(f"wrote {OUT.relative_to(ROOT)}")
