"""fontsheet.py: the 8x16 text font as a labelled sheet, one cell per text code.

    python -X utf8 tools/fontsheet.py OUT.png [FILE] [HEX_OFFSET] [ZOOM]

Default FILE is the ROM and the offset the main font ($B5:C000). Code c is the glyph whose top tile is
(c >> 4) * 32 + (c & 15), bottom tile 16 further on. Needs Pillow (recon only; the build does not)."""
import sys

from PIL import Image, ImageDraw

from build import ROM


def glyph(data, base, code):
    """16 rows of 8 colour indices."""
    top = base + ((code >> 4) * 32 + (code & 15)) * 16
    rows = []
    for tile in (top, top + 16 * 16):
        for y in range(8):
            a, b = data[tile + y * 2], data[tile + y * 2 + 1]
            rows.append([(a >> (7 - x) & 1) | (b >> (7 - x) & 1) << 1 for x in range(8)])
    return rows


def main(out, path=ROM, offset="1AC000", zoom="4"):
    data, base, zoom = open(path, "rb").read(), int(offset, 16), int(zoom)
    cw, ch = 8 * zoom + 10, 16 * zoom + 16
    img = Image.new("RGB", (16 * cw, 16 * ch), (40, 40, 90))
    draw = ImageDraw.Draw(img)
    shades = [(0, 0, 0), (110, 110, 110), (180, 180, 180), (255, 255, 255)]
    for code in range(256):
        x0, y0 = (code & 15) * cw + 5, (code >> 4) * ch + 13
        draw.text((x0, y0 - 12), f"{code:02X}", fill=(255, 220, 0))
        for y, row in enumerate(glyph(data, base, code)):
            for x, v in enumerate(row):
                draw.rectangle((x0 + x * zoom, y0 + y * zoom, x0 + x * zoom + zoom - 1, y0 + y * zoom + zoom - 1),
                               fill=shades[v])
    img.save(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:])
