"""centre.py: inkbox.py over the tour's shots (work/qa/cover) of the one-line boxes and of the two buttons of every choice.

    python -X utf8 tools/debug/centre.py        after tools/tour.py; exit 1 when a text is more than 3 pixels off or a shot is missing
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SCRIPTS

ONE = (0x06, 0x07, 0x0A, 0x0E, 0x0F, 0x10, 0x11, 0x13, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F, 0x21, 0x2F, 0x36,
       0x37, 0x3B)
CHOICE = 0x03, 0x14, 0x20, 0x25, 0x26, 0x33, 0x35, 0x38, 0x39


def rectangles(shot, choice):
    im = np.asarray(Image.open(shot).convert("RGB")).astype(int)
    body = abs(im - (99, 74, 132)).sum(-1) < 30
    body[172:] = False  # the status bar has boxes of the same colour
    rows = np.nonzero(body.sum(1) > 40)[0]
    cols = np.nonzero(body[rows].sum(0) > 5)[0]
    top, bottom, left, right = rows[0], rows[-1], cols[0], cols[-1]
    if not choice:
        return [(left + 1, top + 5, right - left - 1, 18)]
    y = bottom - 11
    line = [x for x in range(left + 20, right - 20) if not body[y - 1:y + 10, x].any()]  # between the buttons
    return [(left + 1, y, line[0] - left - 2, 10), (line[-1] + 1, y, right - line[-1] - 1, 10)]


bad = []
for w in ONE + CHOICE:
    shot = next((ROOT / "work/qa/cover").glob(f"window_*/window_{w:03d}_00.png"), None)
    if not shot:
        bad.append(f"window {w:02X}: no shot, run tools/tour.py")
        continue
    boxes = [",".join(map(str, r)) for r in rectangles(shot, w in CHOICE)]
    run = subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS, "inkbox.py")), str(shot), *boxes, "--tol", "3"],
                         capture_output=True, text=True)
    if run.returncode:
        bad.append(f"window {w:02X}: {(run.stdout + run.stderr).strip()}")
print("\n".join(bad) or f"{len(ONE + CHOICE)} boxes centred")
sys.exit(bool(bad))
