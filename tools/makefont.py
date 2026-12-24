"""makefont.py: rasterise a pixel font into fonts/*.txt, the glyph files the build reads (sources and licences: docs/fonts.md).

    python -X utf8 tools/makefont.py menu  ark-pixel-12px-proportional-latin.ttf
    python -X utf8 tools/makefont.py story DotGothic16-Regular.ttf
    python -X utf8 tools/makefont.py display Almendra-Bold.ttf      whole words for gfx.py: WORDS

Run once per font; it overwrites the file, so hand-drawn glyphs belong in OWN. Needs Pillow."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTS = Path(__file__).resolve().parents[1] / "fonts"
CHARS = [chr(c) for c in range(0x20, 0x7B) if c != 0x60] + list("“”’…—–")  # the ones engine.CODES has
SIZE = {"menu": (12, 0), "story": (16, -4)}  # pixels, rows to move down
OWN = {("menu", "W"): ["#.....#"] * 2 + ["#..#..#"] * 3 + ["#.#.#.#"] * 2 + [".#...#."] * 2}  # 9 wide in the font, a letter has 8

WORDS = [(28, "Genjuu"), (28, "Ryodan"), (22, "Free Play"), (20, "Side Story"), (22, "Tutorial"), (26, "WIN!!"), (26, "Draw"),
         (16, "Genjuu Ryodan")]


def display(path):
    """`SIZE WORD`, then the rows of the word's picture without empty edges."""
    out = []
    for size, word in WORDS:
        font = ImageFont.truetype(path, size)
        image = Image.new("1", (round(font.getlength(word)) + 8, 2 * size))
        draw = ImageDraw.Draw(image)
        draw.fontmode = "1"
        draw.text((4, 4), word, fill=1, font=font)
        image = image.crop(image.getbbox())
        out += [f"{size} {word}"] + ["".join(".#"[image.getpixel((x, y)) > 0] for x in range(image.width)) for y in range(image.height)]
    (FONTS / "display.txt").write_text("\n".join(out) + "\n", "utf-8", newline="\n")


def glyph(font, dy, char):
    image = Image.new("1", (16, 16))
    draw = ImageDraw.Draw(image)
    draw.fontmode = "1"
    draw.text((0, dy), char, fill=1, font=font)
    return ["".join(".#"[image.getpixel((x, y)) > 0] for x in range(8)) for y in range(16)]


def main(name, path):
    size, dy = SIZE[name]
    font, out = ImageFont.truetype(path, size), []
    for char in CHARS:
        rows, width = glyph(font, dy, char), min(8, round(font.getlength(char)))
        if (name, char) in OWN:
            rows = ["." * 8] * 4 + [row.ljust(8, ".") for row in OWN[name, char]] + ["." * 8] * 3
        out += [f"{ord(char):04X} {width} {char}", *rows]
    (FONTS / f"{name}.txt").write_text("\n".join(out) + "\n", "utf-8", newline="\n")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in (*SIZE, "display"):
        sys.exit(__doc__)
    display(sys.argv[2]) if sys.argv[1] == "display" else main(*sys.argv[1:])
