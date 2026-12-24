"""replays.py: play the logged playtests (tools/routes/play_*.txt) again on the current build, side by side, with the checks of
tour.lua on: letters over graphics, cells reused, names cut. A whole playthrough reaches states no warp does. About 20 minutes.

    python -X utf8 tools/debug/replays.py [NAME..]     work/qa/replay/<name>/log.txt and a shot every 600 frames

A changed text can shift a press, so a replay may leave the tester's path: the checks still hold on whatever it shows.
The routes come from `play.py SESSION --route`; the saves they start from are in work/saves/."""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import build
import tour
from tour import QA, pool

SAVES = {"new": None, "side": "stress_full", **{f"ch{n}": f"ch{n}" for n in range(1, 6)}}  # what each session booted with


def main():
    names, bad = sys.argv[1:] or list(SAVES), []

    def run(name):
        route = f"tools/routes/play_{name}.txt"
        frames = sum(int(line.split()[0]) for line in (ROOT / route).read_text("utf-8").splitlines() if line.strip())
        out = QA / "replay" / name
        out.mkdir(parents=True, exist_ok=True)
        args = ["--route", route, "--frames", str(frames), "--shot-every", "600", "--timeout", "2400"]
        if name != "new":  # the others played with the cheat
            args += ["--script", "tools/debug/playtest.lua"]
        if SAVES[name]:
            args += ["--sav", f"work/saves/{SAVES[name]}.srm"]
        code = pool.run_cmd([sys.executable, "-X", "utf8", str(Path(tour.SCRIPTS, "emu.py")), str(build.OUT), "--out", str(out), *args,
                             "--script", "tools/debug/tour.lua"], out / "emu.log", 2500)
        counters = re.search(tour.ENGINE, (out / "log.txt").read_text("utf-8", "replace"))
        if code or not counters or set(counters.groups()) != {"0"}:
            bad.append(name)
        print(f"{name}: {frames} frames, exit {code}, {counters and counters[0]}", flush=True)
        return 0  # no second try: the same presses give the same result

    os.environ.setdefault("EMU_SLOTS", str(pool.MAX_WORKERS))  # as tour.py
    pool.run_pool(names, run, workers=len(SAVES))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
