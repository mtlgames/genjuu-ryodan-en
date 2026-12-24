"""ring.py: do the texts depend on where the English engine starts giving out its cells? About a minute per start.

    python -X utf8 tools/debug/ring.py [START..]     default 60 C8 (hex cell codes)

The warps enter every screen with the engine fresh from boot; a player arrives after other screens have used up cells, and
then the letters land on other rows of the font. Runs every scene of the tour with the start moved, and fails when letters
and graphics meet (tour.lua), an engine counter is not 0, or a picture differs from the tour's (run tools/tour.py first).
Scenes that move are compared by the counters only."""
import os
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import build
import tour
from tour import QA, pool

ENGINE = re.compile(r"ENGINE clip (\d+) overflow (\d+) letters over graphics (\d+)")


def picture(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(int)


def main():
    starts = [int(a, 16) for a in sys.argv[1:]] or [0x60, 0xC8]
    rows = {f"{start:02X}_{row[0]}": (start, group, row) for start in starts for group, group_rows in tour.scenes().items()
            for row in (group_rows[:1] if group in tour.SMALL else group_rows)}  # all maps draw their texts the same way
    notes = []

    def run(name):
        start, group, row = rows[name]
        out = QA / "ring" / name
        failed, log = tour.emulate(build.OUT, out, *row, False, ["--var", f"RING={start}"])
        counters = ENGINE.search(log)
        if failed or not counters or set(counters.groups()) != {"0"}:
            notes.append(f"{name}: {'not reached' if failed else counters and counters[0]}")
            return 1
        if row[0] in tour.FILMS:
            return 0
        first = QA / "cover" / group / (row[0] if group in tour.SMALL else "") / "final.png"
        # The run is a few cycles off: gradients and palette cycles move by a step (9 of 255 at most), the cursor blinks (60 pixels)
        changed = int((abs(picture(out / "final.png") - picture(first)) > 16).any(axis=2).sum())
        if changed > 80:
            notes.append(f"{name}: {changed} pixels differ from {first.relative_to(ROOT).as_posix()}")
        return int(changed > 80)

    os.environ.setdefault("EMU_SLOTS", str(pool.MAX_WORKERS))  # as tour.py
    pool.run_pool(list(rows), run, workers=pool.MAX_WORKERS, cost=lambda n: rows[n][2][3])
    notes = sorted(set(notes))  # the pool tries a failed run twice
    print("\n".join(notes))
    print(f"{len(rows) - len(notes)}/{len(rows)} the same with the cells starting at {', '.join(f'{s:02X}' for s in starts)}")
    sys.exit(bool(notes))


if __name__ == "__main__":
    main()
