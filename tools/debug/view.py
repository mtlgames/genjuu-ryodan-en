"""view.py: show strings by id in the game's own boxes (tools/debug/viewer.lua), any build.

    python -X utf8 tools/debug/view.py window 13 [--to 19]      one id or a range: prints the shots
    python -X utf8 tools/debug/view.py --all [--rom ROM]        every id of every kind; exit 1 when one is missing

Kinds, by table (docs/re/text.md): window and mode ($85:C5F1, mode = the box under the mode boards), tutorial ($85:B654),
unit ($85:9968), effect ($85:B2A4), move ($85:BCEA), map ($82:C8CE), music ($82:CAA4), story (0-4 chapter openings $82:BF80,
5-37 the scenario of map id-5, $82:A0F3), name (views of ten entries of the name tables in bank $84). Not here: the ending
(scene ending_text), window 62 (every unit view), the scenario stubs of maps 33-35 (one line each: the game's own screen
ends before it draws them). Shots: work/qa/viewer/<kind>_<first id>/."""
import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import build
import engine
from textscan import off

OUT = ROOT / "work" / "qa" / "viewer"
MODE_BOX = 0x5AEA
# kind: number of ids, ids per emulator run
KINDS = {"window": (62, 8), "mode": (62, 62), "tutorial": (26, 4), "unit": (76, 19), "effect": (35, 18), "move": (16, 16),
         "map": (37, 10), "music": (31, 16), "story": (38, 2), "name": (41, 21)}


def ids(kind, first, last):
    """The ids of the range this kind shows: window and mode share one table."""
    if kind not in ("window", "mode"):
        return set(range(first, last + 1))
    rom = build.ROM.read_bytes()
    cell = lambda i: int.from_bytes(rom[off(0x85C5F1) + 6 * i + 2:][:2], "little")
    return {i for i in range(first, last + 1) if (cell(i) == MODE_BOX) == (kind == "mode")}


def addresses():
    """The engine's tables in the last build, for viewer.lua (marker and English build share them: only the text differs)."""
    layout = dict(re.findall(r"^!(\w+) = \$(\w+)$", (engine.GEN / "layout.asm").read_text("utf-8"), re.M))
    names = {"DESC": "UNIT_PTRS", "EFFECT": "EFFECT_PTRS", "MOVE": "MOVE_PTRS", "TERRAIN": "TERRAIN_PTRS", "SKILL": "SKILL_PTRS",
             "NAMES_AT": "NAME_TABLES"}
    found = {k: engine.TABLES_AT & 0xFF0000 | int(layout[v], 16) for k, v in names.items()} | {"SCRATCH": engine.CODE_END - 0x100}
    return [a for k, v in found.items() for a in ("--var", f"{k}=0x{v:X}")]


def run(rom, kind, first, last, out=None, extra=()):
    out = out or OUT / f"{kind}_{first:03d}"
    if out.is_dir():
        for old in out.glob(f"{kind}_*.png"):
            old.unlink()
    done = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "skill.py"), "emu.py", str(rom), "--out", str(out),
                           "--script", str(ROOT / "tools" / "debug" / "viewer.lua"), "--var", f"KIND='{kind}'",
                           "--var", f"FROM={first}", "--var", f"TO={last}", *addresses(), "--frames", "40000", *extra],
                          cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = (out / "log.txt").read_text("utf-8", "replace") if (out / "log.txt").is_file() else ""
    shown = {int(i) for i in re.findall(rf"^SHOWN {kind} (\d+)", log, re.M)}
    missing = sorted(ids(kind, first, last) - shown)
    ok = done.returncode == 0 and "DONE" in log and not missing
    return ok, f"{kind} {first}-{last}: " + ("ok" if ok else f"exit {done.returncode}, missing {missing}\n{done.stdout[-600:]}"), out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", nargs="?", choices=KINDS)
    ap.add_argument("id", nargs="?", type=int)
    ap.add_argument("--to", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--rom", default=str(build.OUT))
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 4) * 3 // 4))
    a = ap.parse_args()
    if a.all:
        jobs = [(k, i, min(i + step, n) - 1) for k, (n, step) in KINDS.items() for i in range(0, n, step)]
    elif a.kind and a.id is not None:
        jobs = [(a.kind, a.id, a.to if a.to is not None else a.id)]
    else:
        ap.error("give a kind and an id, or --all")
    with ThreadPoolExecutor(a.jobs) as pool:
        results = list(pool.map(lambda job: run(a.rom, *job), jobs))
    for ok, line, out in results:
        print(line)
        if not a.all:
            print("\n".join(str(p) for p in sorted(out.glob("*_*_*.png"))))
    sys.exit(not all(ok for ok, *_ in results))


if __name__ == "__main__":
    main()
