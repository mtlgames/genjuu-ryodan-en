"""transfers.py: the game's screen-load transfer table at $81:80ED, and which records land on the menu font.

    python -X utf8 tools/debug/transfers.py [ROM]

Record: source, 3 bytes; VRAM page; size, 2 bytes. A record that writes over the font page of its screen ("over") takes
cells away from the pool of the English engine (font_load in asm/main.asm)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from build import OUT
from textscan import off

COUNT = (0x8392 - 0x80ED) // 6 + 1


def records(rom):
    raw = rom[off(0x8180ED):]
    return [(int.from_bytes(raw[i:i + 3], "little"), raw[i + 3], int.from_bytes(raw[i + 4:i + 6], "little"))
            for i in range(0, 6 * COUNT, 6)]


if __name__ == "__main__":
    for i, (source, page, size) in enumerate(records(Path(sys.argv[1] if sys.argv[1:] else OUT).read_bytes())):
        print(f"{i:02X} {source:06X} -> {page:02X}00 {size:04X}")
