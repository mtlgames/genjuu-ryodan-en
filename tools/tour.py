"""tour.py: shoot every scene and every string of the build for the visual QA (phase 8), about 3 minutes.

    python -X utf8 tools/tour.py [NAME..]        the build: work/qa/tour/<name>/sheet*.png, logs in work/qa/cover/<name>/
    python -X utf8 tools/tour.py --jp [NAME..]   the original, for the reviewers' pairs: work/qa/tour_jp (once)
    python -X utf8 tools/tour.py --list

Names: the scenes of tools/debug/scenes.tsv and tour.tsv (battle_maps and map_cards hold one scene per map), and the blocks of the string
viewer (window_000 ..). Each run also checks what no picture shows: a letter of the original menu font still on the screen,
an engine that ran out of cells, cut a name or sent letters over a screen's graphics. Exit 1 on any of them, or when a scene is not reached."""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools" / "debug"))
import numpy as np
from PIL import Image

import build
import engine
import view
from skill import SCRIPTS
from textscan import off

sys.path.append(SCRIPTS)
import pool

QA = ROOT / "work" / "qa"
WARP, PROBE = "tools/debug/warp.lua", "tools/debug/tour.lua"
ENGINE = r"ENGINE clip (\d+) overflow (\d+) letters over graphics (\d+) cells reused (\d+)"  # tour.lua's last line
COVER = str(Path(SCRIPTS, "lua", "probes", "textcover.lua"))
# scenes that move: a shot every N frames from frame A on, not only the last one
FILMS = {"demo_battle": (400, 120), "ending": (900, 100), "ending_text": (100, 200), "staff_roll": (500, 200), "the_end": (2200, 100),
         "win": (700, 60), "lose": (300, 30), "computers": (3100, 60), "pads_battle": (3200, 60)}
FILMS |= {f"capture_{k}": (1000, 80) for k in ("soldier", "warrior", "mermaid", "elf", "orc", "corps", "birdman", "fishman", "ghost",
                                                "skeleton")}
SMALL = "battle_maps", "map_cards"  # groups: one scene per map
PAIRED = "window", "mode"  # viewer kinds that the original shows with one shot per id too


def scenes():
    """{group: [(scene, address, value, frames)]} from scenes.tsv and tour.tsv."""
    found = {}
    lines = [line for f in ("scenes.tsv", "tour.tsv") for line in (ROOT / "tools" / "debug" / f).read_text("utf-8").splitlines()]
    for line in lines:
        if line and not line.startswith("#"):
            name, proof, frames = line.split("\t")
            group = next((g for g in SMALL if re.fullmatch(g[:-1] + r"\d+", name)), name)
            found.setdefault(group, []).append((name, *proof.split("="), int(frames)))
    return found


def blocks():
    return {f"{kind}_{i:03d}": (kind, i, min(i + step, n) - 1) for kind, (n, step) in view.KINDS.items() for i in range(0, n, step)}


def ranges():
    """The build's text for textcover.lua, one range per stretch of strings less than $400 apart."""
    at = sorted(int(line.split("\t")[1], 16) for line in (ROOT / "build" / "strings.tsv").read_text("utf-8").splitlines())
    found = [[at[0], at[0]]]
    for a in at:
        if a - found[-1][1] > 0x400:
            found.append([a, a])
        found[-1][1] = a
    return ",".join(f"{a:06X}-{b:06X}" for a, b in found)


def shape(tile):
    """An 8x8 2bpp tile as 64 bits, 1 = ink."""
    return int.from_bytes(bytes(a | b for a, b in zip(tile[::2], tile[1::2])), "big")


def shape(tile):
    """An 8x8 2bpp tile as 64 bits, 1 = ink."""
    return int.from_bytes(bytes(a | b for a, b in zip(tile[::2], tile[1::2])), "big")


def kana(rom, new):
    """{upper half of a letter: its lower halves}, as shapes, of the Japanese in the original fonts: the menu cells the engine
    draws in, all of page 2, and the left and right halves of the 16x16 story letters. A letter counts from 20 pixels on."""
    def half(address):
        return shape(rom[off(address):off(address) + 16])
    menu = [0xB5C000 + 16 * ((c >> 4) * 32 + (c & 15)) for c in engine.POOL]
    letters = {*menu, *(0xB5E000 + 16 * (row * 32 + x) for row in range(16) for x in range(16))}
    letters |= {first + 512 * row + 16 * x for first, rows in ((0xA08000, 64), (0xAE8000, 38)) for row in range(rows) for x in range(16)}
    latin = {shape(new[at:at + 16]) for at in range(off(engine.FONT), off(engine.FONT) + 0x2000, 16)} - {0}
    found = {}
    for at in letters:
        top, bottom = half(at), half(at + 0x100)
        if top and bottom and top not in latin and top.bit_count() + bottom.bit_count() >= 20:
            found.setdefault(top, set()).add(bottom)
    return found


def japanese(shot, letters):
    """Pixels where a Japanese letter stands, in one colour, whatever layer drew it."""
    rgb = np.asarray(Image.open(shot).convert("RGB")).astype(np.uint32)
    picture = rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2]
    tops, found = np.array(sorted(letters), np.uint64), []
    for colour, count in zip(*np.unique(picture, return_counts=True)):
        if count < 20 or count > picture.size // 4:  # the ground is no ink
            continue
        ink = (picture == colour).astype(np.uint64)
        rows = sum(ink[:, x:x + ink.shape[1] - 7] << np.uint64(7 - x) for x in range(8))
        cells = sum(rows[y:y + rows.shape[0] - 7] << np.uint64(56 - 8 * y) for y in range(8))
        found += [(int(x), int(y)) for y, x in zip(*np.nonzero(np.isin(cells[:-8], tops)))
                  if int(cells[y + 8, x]) in letters[int(cells[y, x])]]
    return found


def emulate(rom, out, scene, address, value, frames, jp, extra=()):
    args = [*extra,"--script", WARP, "--var", f"SCENE='{scene}'", "--var", f"SCENE_FLAG=0x{address}", "--var", f"SCENE_VAL=0x{value}",
            "--frames", str(frames)]
    if scene.startswith("sav_"):
        args += ["--sav", f"work/saves/{'base' if scene == 'sav_battle' else 'stress_full'}.srm"]
    if scene in FILMS:
        args += ["--shot-every", str(FILMS[scene][1])]
    if not jp:
        args += ["--script", PROBE, "--script", COVER, "--var", f"RANGES='{ranges()}'"]
    out.mkdir(parents=True, exist_ok=True)
    code = pool.run_cmd([sys.executable, "-X", "utf8", str(Path(SCRIPTS, "emu.py")), str(rom), "--out", str(out), *args],
                        out / "emu.log", 240)
    log = (out / "log.txt").read_text("utf-8", "replace") if (out / "log.txt").is_file() else ""
    marks = re.findall(r"SCENE_(OK|FAIL)", log)
    return code or (0 if marks and marks[-1] == "OK" else 1), log


def shots(out, scene):
    if scene not in FILMS:
        return [out / "final.png"]
    film = [p for p in sorted(out.glob("f0*.png")) if int(p.stem[1:]) >= FILMS[scene][0]]
    return [p for p in film if Image.open(p).convert("RGB").getbbox()] or film  # a black shot is a fade


def sheet(out, tiles, *layout):
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("sheet*.png"):
        old.unlink()
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS, "sheet.py")), *map(str, tiles), *layout, "--out",
                    str(out / "sheet.png")], check=True, stdout=subprocess.DEVNULL)


def tour_scene(group, rows, jp, rom, tiles, notes):
    runs, code = QA / ("cover_jp" if jp else "cover") / group, 0
    pictures = []
    for row in rows:
        out = runs / row[0] if group in SMALL else runs
        shutil.rmtree(out, ignore_errors=True)  # the shots of a longer film would stay
        failed, log = emulate(rom, out, *row, jp)
        code = code or failed
        if failed:
            notes.append(f"{row[0]}: not reached, see {out / 'emu.log'}")
        elif not jp:
            clip, overflow, over, reused = map(int, re.search(ENGINE, log).groups())
            left = [f"{p.name} {at}" for p in shots(out, row[0]) for at in japanese(p, tiles)]
            if clip or overflow or over or reused or left:
                notes.append(f"{row[0]}: cut {clip}, out of cells {overflow}, letters over graphics {over}, cells reused {reused}, Japanese letters {len(left)} {left[:4]}")
        pictures += shots(out, row[0])
    if not jp:
        shutil.copy(ROOT / "build" / "strings.tsv", runs)
    layout = ["--zoom", "2", "--cols", "1", "--max", "3"]  # vqa.py puts the original beside it: wider sheets get shrunk
    if group in FILMS:
        layout += ["--changed", "0.02"]
    if pictures:
        sheet(QA / ("tour_jp" if jp else "tour") / group, pictures, *layout)
    return code


def tour_block(name, block, jp, rom, tiles, notes):
    runs = QA / ("cover_jp" if jp else "cover") / name
    shutil.rmtree(runs, ignore_errors=True)
    extra = () if jp else ("--script", COVER, "--var", f"RANGES='{ranges()}'")
    ok, line, _ = view.run(str(rom), *block, runs, extra)
    if not ok:
        notes.append(line)
        return 1
    pictures = sorted(runs.glob(f"{block[0]}_*.png"))
    if not jp:
        shutil.copy(ROOT / "build" / "strings.tsv", runs)
    if block[0] == "story":  # it scrolls a quarter of the screen between two shots
        pictures = pictures[::2]
    left = [] if jp else [f"{p.name} {at}" for p in pictures for at in japanese(p, tiles)]
    if left:
        notes.append(f"{name}: Japanese letters {len(left)} {left[:4]}")
    layout = ["--zoom", "2", "--cols", "1", "--max", "2"] if block[0] in PAIRED else \
        ["--div", "1", "--cols", "3", "--max", "9"] if block[0] in ("story", "music", "map") else ["--zoom", "2", "--cols", "2", "--max", "4"]
    if pictures:
        sheet(QA / ("tour_jp" if jp else "tour") / name, pictures, *layout)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--jp", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--jobs", type=int, default=pool.MAX_WORKERS)
    a = ap.parse_args()
    os.environ.setdefault("EMU_SLOTS", str(a.jobs))  # emu.py allows half the cores otherwise
    groups, viewer = scenes(), blocks()
    if a.jp:
        viewer = {name: b for name, b in viewer.items() if b[0] in PAIRED}
    names = a.names or [*groups, *viewer]
    if a.list or set(names) - {*groups, *viewer}:
        print(*groups, *viewer)
        sys.exit(not a.list)
    rom, notes = build.ROM if a.jp else build.OUT, []
    tiles = kana(build.ROM.read_bytes(), build.OUT.read_bytes())

    def run(name):
        if name in groups:
            return tour_scene(name, groups[name], a.jp, rom, tiles, notes)
        return tour_block(name, viewer[name], a.jp, rom, tiles, notes)

    done = pool.run_pool(names, run, workers=a.jobs, cost=lambda n: sum(r[3] for r in groups.get(n, [])))
    print("\n".join(sorted(set(notes))))
    bad = [n for n, state in done.items() if state.startswith("FAIL")]
    print(f"{rom.name}: {len(done) - len(bad)}/{len(done)} toured; failed: {bad or 'none'}")
    sys.exit(bool(bad or notes))


if __name__ == "__main__":
    main()
