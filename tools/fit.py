"""fit.py: the width gate. Every text group has a measured box (docs/boxes.tsv) and every English line fits it.

    python -X utf8 tools/fit.py              check; exit 1 and a list when something does not fit
    python -X utf8 tools/fit.py --budgets    group, pixels, lines, spare pixels of the widest line

docs/boxes.tsv is the skill's boxes.py format; the third column is "PIXELSxLINES" (x0 = any number of lines). Each window is
a group of its own (window_<id>): its pixels must equal what the engine gives it (FRAMES in engine.py). A string shown in
several fields has the budget of the smallest."""
import json
import re
import subprocess
import sys
from pathlib import Path

import build
import engine
from skill import SKILL
from textscan import off

ROOT = Path(__file__).resolve().parents[1]
BOXES = ROOT / "docs" / "boxes.tsv"
TEXT = ROOT / "work" / "fit" / "text.tsv"
DERIVED = {"label_name_entry_bottom"}  # built from another label, never translated
FREE_CELLS = 24  # `inner` in asm/windows.asm: a line that stands outside a frame
TOKEN = re.compile(r"\{(\w+)(?::(\w+))?\}|\[[0-9A-F]{2}\]|.", re.S)


def boxes():
    """{group: (pixels, lines, shot)}"""
    found = {}
    for line in BOXES.read_text("utf-8").splitlines():
        if line and not line.startswith("#"):
            group, _, size, shot, *_ = line.split("\t")
            found[group] = *(int(n) for n in size.split("x")), shot
    return found


def rows():
    """(id, group, entry) of every string."""
    for path in sorted((ROOT / "script").glob("*.json")):
        if path.stem in DERIVED:
            continue
        for entry in json.loads(path.read_text("utf-8")):
            if path.stem != "windows":  # the priests of the buildings only appear in the scene of a capture
                group = "units_priests" if path.stem == "units" and entry["slots"][0] >= 0x4C else path.stem
                yield f"{path.stem}/{entry['id']}", group, entry
                continue
            for slot in entry["slots"]:
                yield f"windows/{entry['id']}", f"window_{slot:02X}", entry


def window_pixels(rom):
    """{group: pixels from the start of the text to the frame}, from the records the engine writes."""
    out = bytearray(rom)
    engine.windows(rom, out)
    found = {}
    for i in range(0x3F):
        at = off(0x85C5F1) + 6 * i
        cell, step, row = int.from_bytes(out[at + 2:at + 4], "little") - 0x2F12, out[at + 4], out[at + 5]
        found[f"window_{i:02X}"] = 8 * (row // 4 - cell % row // 4 - 1 if step == 4 else FREE_CELLS)
    return found


class Ruler:
    def __init__(self, budgets):
        widest = dict.fromkeys((engine.POINTERS[t] for t in engine.NAME_TYPES), 0)
        for _, group, entry in rows():
            if group not in widest:
                continue
            text = entry["en"] or None
            size = self.name(text) if text else budgets.get(group, (0,))[0]
            widest[group] = max(widest[group], size if entry["jp"] else 0)
        self.names = [widest[engine.POINTERS[t]] for t in engine.NAME_TYPES]
        letter = max(engine.ADVANCE["menu"].values())
        self.player = {"menu": max(6 * letter, self.names[6]), "story": max(6 * 8, engine.width("Earthling", "story"))}

    @staticmethod
    def name(text):
        return sum(8 if t.group()[0] == "[" else engine.ADVANCE["menu"][engine.CODES[t.group()]] for t in TOKEN.finditer(text))

    def line(self, text, font="menu"):
        """Pixels from the start of the line to the end of its last letter; a variable counts as its widest value."""
        advance, x, end = engine.ADVANCE[font], 0, 0
        gap = None  # empty pixels a change of colour just left: a space right after it only fills them up (`colour`)
        for token in TOKEN.finditer(text):
            code, arg = token.group(1), token.group(2) or ""
            if token.group() == " " and gap is not None:
                x += max(0, advance[0x20] - gap)
            elif code in ("hi", "normal"):
                gap = -x % 8
                x += gap
                continue
            elif code == "goto":
                x = int(arg, 16) * 8
            elif code in ("name", "namepad"):
                x += self.names[int(arg[:2], 16)]
            elif code in ("num", "numpad"):
                x += ((int(arg[:2], 16) & 0x7F) + 1) * advance[engine.CODES["0"]]
            elif code == "days":
                x += 3 * advance[engine.CODES["0"]]
            elif code in ("str", "center", "player"):
                x += self.player[font]
            elif code == "glyph" or token.group()[0] == "[" and len(token.group()) == 4:
                x += 8
            elif not code:
                x += advance[engine.CODES[token.group()]]
            gap, end = None, max(end, x)
        return end

    def lines(self, group, text):
        """(pixels, line) of each line."""
        font = "story" if group in engine.STORY or group == "units_stats_screen" else "menu"
        for line in text.split("\\n"):
            yield self.line(line, font), line


def check(budgets, found=rows, ruler=None):
    ruler, errors = ruler or Ruler(budgets), []
    for id_, group, entry in found():
        if group not in budgets or not entry["en"]:
            continue  # boxes.py names a group without a row
        pixels, most, _ = budgets[group]
        lines = list(ruler.lines(group, entry["en"]))
        errors += [f"{id_}: {size} px, {group} has {pixels}: {line}" for size, line in lines if size > pixels]
        if most and len(lines) > most and "{page}" not in entry["en"]:
            errors.append(f"{id_}: {len(lines)} lines, {group} has {most}")
    return errors


def main():
    budgets = boxes()
    if sys.argv[1:] == ["--budgets"]:
        ruler, spare = Ruler(budgets), {}
        for _, group, entry in rows():
            for size, _ in ruler.lines(group, entry["en"]):
                spare[group] = min(spare.get(group, 1 << 16), budgets[group][0] - size)
        for group, (pixels, lines, _) in budgets.items():
            print(group, pixels, lines or "any", spare[group], sep="\t")
        return 0
    if sys.argv[1:]:
        sys.exit(__doc__)
    errors = [f"{group}: docs/boxes.tsv says {budgets[group][0]} px, the engine gives it {pixels}"
              for group, pixels in window_pixels(build.ROM.read_bytes()).items() if group in budgets and budgets[group][0] != pixels]
    errors += check(budgets)
    TEXT.parent.mkdir(parents=True, exist_ok=True)
    TEXT.write_text("".join(f"{id_}\t{group}\t{e['jp']}\t{e['en']}\n" for id_, group, e in rows()), "utf-8", newline="\n")
    gate = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "boxes.py"), str(TEXT), str(BOXES),
                           "--root", str(ROOT)])
    print("\n".join(errors) if errors else "every English line fits its box")
    return bool(errors) or gate.returncode


if __name__ == "__main__":
    sys.exit(main())
