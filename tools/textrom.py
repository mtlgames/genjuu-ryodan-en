"""textrom.py: take every text out of the ROM and put it back (layout: docs/re/text.md).

unpack(rom) gives {CPU address: bytes}: strings without their closing 00, fixed-width fields without their padding.
pack(rom, texts) lays the strings out again in address order, rewrites the pointer tables and pads the fields; rom is
always the original, because its pointers say which table slots share a string."""
from textscan import decode, off

# pointer table, count, record size, engine, end of the strings (they start right after the table)
TABLES = [
    (0x82A0F3, 36, 2, "story", 0x82BF80), (0x82BF80, 5, 2, "story", 0x82C67C), (0x82C8CE, 37, 2, "story", 0x82CA50),
    (0x82CAA4, 31, 2, "story", 0x82CBEA), (0x82D979, 1, 2, "story", 0x82DB74), (0x859968, 76, 2, "menu", 0x85B2A4),
    (0x85B2A4, 35, 2, "menu", 0x85B654), (0x85B654, 26, 2, "menu", 0x85BCEA), (0x85BCEA, 16, 2, "menu", 0x85C099),
    (0x85C5F1, 63, 6, "menu", 0x85CBFC),
]
# address, width in bytes, count
FIELDS = [
    (0x848BF7, 5, 13), (0x848C38, 8, 118), (0x848587, 4, 6), (0x8483BE, 4, 12), (0x8483EE, 8, 16), (0x84859F, 8, 82),
    (0x8484AA, 8, 6), (0x84846E, 5, 12), (0x84882F, 8, 76), (0x848A8F, 4, 90),
    (0x81EF88, 14, 1), (0x81EF96, 14, 1), (0x82D74D, 14, 1),  # labels stored as tilemap words
    (0xCFA7B4, 22, 1), (0xCFA7F4, 24, 1),  # name-entry prompt, top and bottom row
    (0x81DAA7, 4, 1),  # inside the code: the word before the special skill
    (0x80ECBE, 8, 1),  # inside the code: the line above the units that joined on this map
]


def pointers(rom, table, count, size):
    """The CPU address each slot of the table names."""
    at = off(table)
    return [table & 0xFF0000 | int.from_bytes(rom[at + i * size:at + i * size + 2], "little") for i in range(count)]


def unpack(rom):
    texts = {}
    for table, count, size, font, _ in TABLES:
        for start in sorted(set(pointers(rom, table, count, size))):
            texts[start] = rom[off(start):decode(rom, off(start), font)[1] - 1]
    for first, width, count in FIELDS:
        for at in range(first, first + width * count, width):
            raw = rom[off(at):off(at) + width]
            texts[at] = raw if count == 1 else raw.rstrip(b"\0")  # a lone label is tilemap words: 00 is half a word
    return texts


def pack(rom, texts):
    out = bytearray(rom)
    for table, count, size, _, end in TABLES:
        slots = pointers(rom, table, count, size)
        first = at = table + count * size
        out[off(first):off(end)] = bytes(end - first)  # nothing of the original may survive by accident
        moved = {}
        for start in sorted(set(slots)):
            raw = texts[start] + b"\0"
            if at + len(raw) > end:
                raise ValueError(f"table {table:06X}: {start:06X} ends {at + len(raw) - end} bytes past {end:06X}")
            out[off(at):off(at) + len(raw)] = raw
            moved[start] = at
            at += len(raw)
        for i, start in enumerate(slots):
            out[off(table) + i * size:off(table) + i * size + 2] = (moved[start] & 0xFFFF).to_bytes(2, "little")
    for first, width, count in FIELDS:
        for at in range(first, first + width * count, width):
            if len(texts[at]) > width:
                raise ValueError(f"field {at:06X}: {len(texts[at])} bytes, room for {width}")
            out[off(at):off(at) + width] = texts[at].ljust(width, b"\0")
    return bytes(out)
