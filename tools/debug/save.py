"""save.py: edit a game-written battery save, and build the edited saves that scene_states.py boots.

    python -X utf8 tools/debug/save.py show SAVE.srm
    python -X utf8 tools/debug/save.py edit BASE.srm OUT.srm [--slot 1] [--name あいうえおか] [--won 12] [--unlock 3]
                                       [--units 1,6,12 | --units all] [--days 99] [--total-days 999] [--no-battle]
    python -X utf8 tools/debug/save.py cases      work/saves/base.srm (written by the game, scene new_game_save) and
                                                  work/saves/stress_*.srm

The save has no checksum: $70:0600 holds a 16-byte signature, slot 1 starts at $0610, slot 2 at $4000 (docs/re/screens.md)."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import build
from textscan import TBL

SAVES = ROOT / "work" / "saves"
SIGNATURE = bytes.fromhex("b9deddbcdeadb32028b8dab1c3afb829")
SLOTS = {1: 0x0610, 2: 0x4000}
# field: offset in the slot, length (the WRAM copy is in docs/re/screens.md)
FIELDS = {"used": (0x00, 1), "won": (0x01, 1), "unlock": (0x02, 1), "total_days": (0x03, 2), "units": (0x06, 25),
          "maps": (0x1F, 40), "name": (0x47, 8), "days": (0x4F, 240), "battle": (0x7E3, 6)}
BATTLES = (0x7E3, 0x148F, 0x213B)  # a battle saved in story, gaiden, free play: FF first when there is none
STORY_MAPS = 33


def load(path):
    data = bytearray(Path(path).read_bytes())
    if len(data) != 0x8000 or data[0x600:0x610] != SIGNATURE:
        raise SystemExit(f"{path}: not a save of this game")
    return data


def get(data, slot, field):
    at, size = FIELDS[field]
    return bytes(data[SLOTS[slot] + at:SLOTS[slot] + at + size])


def put(data, slot, field, value):
    at, size = FIELDS[field]
    if len(value) > size:
        raise SystemExit(f"{field}: {len(value)} bytes, {size} fit")
    data[SLOTS[slot] + at:SLOTS[slot] + at + size] = bytes(value).ljust(size, b"\0")


def edit(data, slot=1, name=None, won=None, unlock=None, units=None, days=None, total_days=None, no_battle=False):
    if not get(data, slot, "used")[0]:
        raise SystemExit(f"slot {slot} is empty: start from a slot the game wrote")
    if name is not None:
        codes = {v: k for k, v in TBL.items()}
        if len(name) > 6:
            raise SystemExit("name: 6 letters at most")
        put(data, slot, "name", [codes[c] for c in name])
    if won is not None:
        maps = bytearray(get(data, slot, "maps"))
        maps[:STORY_MAPS] = [0x83 if i < won else 0x05 if i == won else 0x04 for i in range(STORY_MAPS)]
        put(data, slot, "maps", maps)
        put(data, slot, "won", [won])
    if unlock is not None:
        put(data, slot, "unlock", [unlock])
    if units is not None:
        put(data, slot, "units", units)
    if days is not None:
        put(data, slot, "days", [days] * 240)
    if total_days is not None:
        put(data, slot, "total_days", total_days.to_bytes(2, "little"))
    if no_battle:
        for at in BATTLES:
            data[SLOTS[slot] + at] = 0xFF
    return data


def cases():
    SAVES.mkdir(parents=True, exist_ok=True)
    base = SAVES / "base.srm"
    if not base.is_file():
        out = ROOT / "work" / "qa" / "base_save"
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "skill.py"), "emu.py", str(build.OUT), "--out", str(out),
                        "--script", str(ROOT / "tools" / "debug" / "warp.lua"), "--var", "SCENE='new_game_save'", "--frames", "2600"],
                       cwd=ROOT, check=True)
        base.write_bytes((out / (build.OUT.stem + ".srm")).read_bytes())
    all_units = list(range(1, 21))
    for name, fields in {
        "stress_mid": dict(won=12, units=all_units[:10], name="あいう", total_days=40),
        "stress_full": dict(won=STORY_MAPS - 1, unlock=3, units=all_units, name="あいうえおか", days=99, total_days=999),
    }.items():
        out = SAVES / f"{name}.srm"
        out.write_bytes(edit(load(base), no_battle=True, **fields))
        print(f"wrote {out.relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show").add_argument("save")
    sub.add_parser("cases")
    e = sub.add_parser("edit")
    e.add_argument("base")
    e.add_argument("out")
    e.add_argument("--slot", type=int, default=1, choices=SLOTS)
    e.add_argument("--name")
    for field in ("won", "unlock", "days", "total-days"):
        e.add_argument(f"--{field}", type=int)
    e.add_argument("--units", type=lambda s: list(range(1, 21)) if s == "all" else [int(x) for x in s.split(",")])
    e.add_argument("--no-battle", action="store_true")
    a = vars(ap.parse_args())
    cmd = a.pop("cmd")
    if cmd == "cases":
        cases()
    elif cmd == "show":
        data = load(a["save"])
        for slot in SLOTS:
            for field in FIELDS:
                print(slot, field, get(data, slot, field).hex(" ")[:119])
    else:
        base, out = a.pop("base"), a.pop("out")
        Path(out).write_bytes(edit(load(base), **a))


if __name__ == "__main__":
    main()
