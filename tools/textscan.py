"""textscan.py: recon helpers over the ROM with tbl/jp.tbl (reads only).

    python -X utf8 tools/textscan.py dump 85C76B 85CBE0      decode a CPU range, one string per line
    python -X utf8 tools/textscan.py table 82A0F3 36 [story]  decode the strings a 16-bit pointer table names
    python -X utf8 tools/textscan.py sweep [MIN]             every likely Japanese run in the ROM, by offset

"story" picks the 16x16 story font's kanji pages and control codes instead of the menu font's. dump knows the argument counts of the control codes (docs/re/text.md); sweep is a heuristic: runs of MIN (default 5)
or more letters whose neighbours are mostly kana pairs seen in the text of bank $85."""
import sys
from collections import Counter
from pathlib import Path

TBL_DIR = Path(__file__).resolve().parents[1] / "tbl"
# \s: the space notation of the skill's tbl.py
TBL = {int(a, 16): " " if b == r"\s" else b for a, b in
       (line.split("=", 1) for line in (TBL_DIR / "jp.tbl").read_text("utf-8").splitlines() if line)}
KANJI = {"menu": {}, "story": {}}  # two-byte code -> kanji
for line in (TBL_DIR / "kanji.txt").read_text("utf-8").splitlines():
    if not line.startswith("#"):
        font, first, glyphs = line.split(" ")
        KANJI[font].update((int(first, 16) + i, g) for i, g in enumerate(glyphs))
KANJI["menu"].update({c - page: g for c, g in KANJI["menu"].items() for page in (0x100, 0x200)})  # F2-F4: same page
ARGS = {"menu": {0xF5: 2, 0xF6: 3, 0xFA: 3, 0xFB: 2, 0xFC: 3, 0xFD: 3, 0xFE: 2}, "story": {}}


def off(cpu):
    return (cpu & 0x7F0000) >> 1 | cpu & 0x7FFF


def cpu(offset):
    return (offset >> 15 | 0x80) << 16 | offset & 0x7FFF | 0x8000


def decode(data, at, font="menu"):
    """(text, offset after the 00 that ends the string)."""
    out = []
    while data[at]:
        c = data[at]
        if c < 0xF0:
            out.append(TBL.get(c, f"[{c:02X}]"))
            at += 1
        elif 0xF2 <= c <= 0xF4:
            out.append(KANJI[font].get(c << 8 | data[at + 1], f"[{c:02X}{data[at + 1]:02X}]"))
            at += 2
        else:
            n = 1 + ARGS[font].get(c, 0)
            out.append("/" if c == 0xFF else "<" + data[at:at + n].hex().upper() + ">")
            at += n
    return "".join(out), at + 1


def dump(data, lo, hi):
    at = off(lo)
    while at < off(hi):
        text, end = decode(data, at)
        print(f"{cpu(at):06X} {text}")
        at = end


def table(data, at, count, font):
    for i in range(count):
        ptr = at & 0xFF0000 | data[off(at) + i * 2] | data[off(at) + i * 2 + 1] << 8
        print(f"{i:02X} {ptr:06X} {decode(data, off(ptr), font)[0]}")


def sweep(data, least):
    known = data[off(0x85C76B):off(0x85CBE0)] + data[off(0x859A00):off(0x85B000)]
    pairs = Counter(zip(known, known[1:]))
    letters = {c for c in TBL if c not in (0x34, 0x40, 0x41, 0x43, 0x45, 0x3E, 0x3F)}
    at, n = 0, len(data)
    while at < n:
        end = at
        while end < n and data[end] in TBL:
            end += 1
        run = data[at:end]
        if sum(c in letters for c in run) >= least and len(set(run)) > least // 2:
            good = sum(pairs[p] > 0 for p in zip(run, run[1:])) / (len(run) - 1)
            if good >= 0.6:
                print(f"{cpu(at):06X} {good:.2f} {''.join(TBL[c] for c in run)}")
        at = max(end, at + 1)


if __name__ == "__main__":
    from build import ROM  # here only: build.py imports this module through textrom.py
    rom = ROM.read_bytes()
    if sys.argv[1:2] == ["dump"] and len(sys.argv) == 4:
        dump(rom, int(sys.argv[2], 16), int(sys.argv[3], 16))
    elif sys.argv[1:2] == ["table"] and len(sys.argv) > 3:
        table(rom, int(sys.argv[2], 16), int(sys.argv[3], 0), sys.argv[4] if len(sys.argv) > 4 else "menu")
    elif sys.argv[1:2] == ["sweep"]:
        sweep(rom, int(sys.argv[2]) if len(sys.argv) > 2 else 5)
    else:
        sys.exit(__doc__)
