"""demo.py: play the title's demo battle and look for frames that flash (a half-sent palette or font), about 30 seconds.

    python -X utf8 tools/debug/demo.py [--rom ROM]     exit 1 and the shots when a frame flashes

A shot every 5 frames, in parallel parts. A flash = a shot that differs from both neighbours in many pixels while the
neighbours agree. The original has none; the engine had them while it drew text for longer than a frame."""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import build

FIRST, LAST, PART, STEP = 1000, 5960, 620, 5
SIZE = 128, 112
FLASH = 0.12  # share of changed pixels; a panel of the status bar coming and going is 0.09


def changed(a, b):
    return sum(ImageChops.difference(a, b).convert("L").histogram()[24:]) / (SIZE[0] * SIZE[1])


def flashes(shots):
    """Indexes of the images that differ from both neighbours while those agree."""
    found = []
    for i in range(1, len(shots) - 1):
        least = min(changed(shots[i - 1], shots[i]), changed(shots[i], shots[i + 1]))
        if least > FLASH and changed(shots[i - 1], shots[i + 1]) < least / 2:
            found.append(i)
    return found


def part(rom, first):
    out = ROOT / "work" / "qa" / "demo" / str(first)
    for old in out.glob("f0*.png"):
        old.unlink()
    last = first + PART
    done = subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "emu.py", rom, "--out", str(out), "--script",
                           "tools/debug/warp.lua", "--var", "SCENE='demo_battle'", "--frames", str(last), "--shots",
                           ",".join(map(str, range(first, last + 1, STEP)))], cwd=ROOT, capture_output=True, text=True, errors="replace")
    paths = sorted(out.glob("f0*.png"))  # not final.png
    if done.returncode or len(paths) != PART // STEP + 1:
        sys.exit(f"frames {first}-{last}: exit {done.returncode}, {len(paths)} shots\n{done.stdout[-600:]}")
    images = [Image.open(p).convert("RGB").resize(SIZE, 0) for p in paths]
    return len(paths), [paths[i] for i in flashes(images)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default=str(build.OUT))
    rom = str(Path(ap.parse_args().rom).resolve())
    with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as pool:
        results = list(pool.map(lambda first: part(rom, first), range(FIRST, LAST, PART)))
    found = [p for _, paths in results for p in paths]
    print(f"{sum(n for n, _ in results)} shots, {len(found)} flashes", *found, sep="\n")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
