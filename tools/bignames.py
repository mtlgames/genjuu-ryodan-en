"""bignames.py: the unit names of the stats screen ($84:882F, 8 codes each) drawn in their own 16x16 font ($C2:B960).

    python -X utf8 tools/bignames.py OUT.png [COUNT]

Code c is the 2bpp glyph whose top-left tile is (c & 0xF0 | c & 7) * 2; 00 ends a name ($81:D9EE). Needs Pillow."""
import sys

from PIL import Image, ImageDraw

from build import ROM

FONT, NAMES = 0x213960, 0x20000 + 0x082F


def tile(data, n):
    at = FONT + n * 16
    return [[(data[at + y * 2] >> (7 - x) & 1) | (data[at + y * 2 + 1] >> (7 - x) & 1) << 1 for x in range(8)]
            for y in range(8)]


def main(out, count="88"):
    data, count, cols = ROM.read_bytes(), int(count), 5
    img = Image.new("L", (cols * 160, (count + cols - 1) // cols * 18), 60)
    draw = ImageDraw.Draw(img)
    for i in range(count):
        x0, y0 = i % cols * 160, i // cols * 18
        draw.text((x0, y0 + 2), f"{i:02X}", fill=200)
        for k, code in enumerate(data[NAMES + i * 8:NAMES + i * 8 + 8]):
            if not code:
                break
            top = (code & 0xF0 | code & 7) * 2
            for n, (dx, dy) in {top: (0, 0), top + 1: (8, 0), top + 16: (0, 8), top + 17: (8, 8)}.items():
                for y, row in enumerate(tile(data, n)):
                    for x, v in enumerate(row):
                        img.putpixel((x0 + 16 + k * 16 + dx + x, y0 + dy + y), v * 85)
    img.resize((img.width * 2, img.height * 2), 0).save(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:])
