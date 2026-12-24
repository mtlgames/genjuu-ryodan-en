"""storyfont.py: the 16x16 story font as a labelled sheet.

    python -X utf8 tools/storyfont.py OUT.png [HEX_OFFSET] [ROWS] [ZOOM] [FIRST_CODE]

Glyphs sit eight to a $200-byte row: 32 bytes of top half, the bottom half $100 further on. $A0:8000 is the kana set
(offset 100000), $AE:8000 the kanji set (170000). Needs Pillow (recon only)."""
import sys

from PIL import Image, ImageDraw

from build import ROM


def glyph(data, base, code):
    top = base + (code >> 3) * 0x200 + (code & 7) * 0x20
    rows = [[0] * 16 for _ in range(16)]
    for half in (0, 1):
        for col in (0, 1):
            tile = top + half * 0x100 + col * 0x10
            for y in range(8):
                a, b = data[tile + y * 2], data[tile + y * 2 + 1]
                for x in range(8):
                    rows[half * 8 + y][col * 8 + x] = (a >> (7 - x) & 1) | (b >> (7 - x) & 1) << 1
    return rows


def main(out, offset="170000", rows="32", zoom="2", first="0"):
    data, base, rows, zoom = ROM.read_bytes(), int(offset, 16), int(rows), int(zoom)
    first = int(first, 16)
    cell = 16 * zoom + 6
    img = Image.new("RGB", (16 * cell, rows * (cell + 11)), (40, 40, 90))
    draw = ImageDraw.Draw(img)
    shades = [(0, 0, 0), (110, 110, 110), (180, 180, 180), (255, 255, 255)]
    for n in range(rows * 16):
        x0, y0 = n % 16 * cell + 3, n // 16 * (cell + 11) + 11
        draw.text((x0, y0 - 11), f"{first + n:03X}", fill=(255, 220, 0))
        for y, row in enumerate(glyph(data, base, first + n)):
            for x, v in enumerate(row):
                draw.rectangle((x0 + x * zoom, y0 + y * zoom, x0 + x * zoom + zoom - 1, y0 + y * zoom + zoom - 1),
                               fill=shades[v])
    img.save(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:])
