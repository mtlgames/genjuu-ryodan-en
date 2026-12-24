"""check.py: rebuild the state library and prove the debug tool on the current build (about 4 minutes).

    python -X utf8 tools/debug/check.py [extra scene_states.py arguments, such as --resume]

1. every scene of scenes.tsv from a cold boot: work/states/<scene>.mss and .png; 2. the edited saves of save.py load to the
world map; 3. the string viewer shows every string id. Exit 1 when any of them fails."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROM = "build/genjuu-ryodan_en.sfc"
# title, save slots, first slot, story board, continue
LOAD_ROUTE = "760 -;6 start;160 -;6 a;200 -;6 a;200 -;6 a;200 -;6 a;200 -;6 a;250 -"

if __name__ == "__main__":
    steps = [
        ["tools/debug/save.py", "cases"],
        ["tools/skill.py", "scene_states.py", "regen", "tools/debug/scenes.tsv", "--rom", ROM, "--warp", "tools/debug/warp.lua",
         "--out", "work/states", "--jobs", "8", "--sav-cases", "work/saves/stress_*.srm", "--sav-route", LOAD_ROUTE,
         "--sav-flag", "7E0045=06", *sys.argv[1:]],
        ["tools/debug/view.py", "--all"],
    ]
    sys.exit(any([subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT).returncode for step in steps]))
