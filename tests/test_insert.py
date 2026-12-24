"""The built ROM: nothing written outside tools/allowed.txt and the hooks, every pointer slot names its English text, and no
code of the original still branches into a hook or reads a string that moved."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import engine  # noqa: E402
import romdiff  # noqa: E402
import script  # noqa: E402
import textrom  # noqa: E402
from textscan import off  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")

CODE = 0x30000  # banks 80-85 hold all code that is hooked or reads text
# Bytes that look like a branch into the middle of a hook, each read in the disassembly.
NOT_BRANCHES = {
    **dict.fromkeys((0x80EC81, 0x81A457, 0x81AA87, 0x81E4E8, 0x81EE94, 0x82ED72), "loop end of the code the hook jumps over"),
    **dict.fromkeys((0x81DA07, 0x81EFAA, 0x829DBF, 0x829F71, 0x829FEC, 0x82FDC3, 0x85C41F, 0x85C46F), "operand of another opcode"),
    0x81AA2F: "end of a jump table",
}
# Bytes that look like code reading an old string, outside the hooks.
NOT_READERS = {
    **dict.fromkeys((0x829DFB, 0x82C8A0, 0x82CA60, 0x85C0CB, 0x85C23A, 0x85C250, 0x85C273, 0x85C298, 0x85C29E, 0x85C2A3, 0x85C2AC,
                     0x81DA5A, 0x81DA67, 0x81D9F9), "code the hook before it jumps over"),
    **dict.fromkeys((0x80EF72, 0x80F87E, 0x80F8F9, 0x80F9E9, 0x81D84A, 0x81D88D, 0x81CDC2, 0x80FEDF), "LDA #8 bits, STA"),
    **dict.fromkeys((0x80A4DA, 0x80A582, 0x80A6A9, 0x81F334, 0x81FD33), "a table in bank 85"),
    0x84B4A1: "data", 0x82D27C: "data",
    0x81DA44: "attack ranges: digits and tiles, not translated",
    **dict.fromkeys((0x80A0B0, 0x81AD4A, 0x81EF78), "kingdoms: the codes the engine draws are in the same place"),
    0x81D961: "word before the trait: stats_skill draws the English over it",
}
READS = bytes.fromhex("69a9a2a0bfbdb9afad6d7d797fe9")  # ADC LDA LDX LDY SBC, immediate or absolute


def cpu(at):
    return (at >> 15 | 0x80) << 16 | at & 0x7FFF | 0x8000


@pytest.fixture(scope="module")
def rom():
    return build.ROM.read_bytes()


@pytest.fixture(scope="module")
def new():
    return build.build()


@pytest.fixture(scope="module")
def hooks(new, rom, tmp_path_factory):
    """[(start, end)] of what asm/ writes: every byte that differs from an empty image filled with 00 or with FF."""
    marks = set()
    for fill in (0x00, 0xFF):
        image = tmp_path_factory.mktemp("asm") / "fill.sfc"
        image.write_bytes(bytes([fill]) * len(rom))
        subprocess.run([str(engine.ASAR), "--fix-checksum=off", "--no-title-check", str(ROOT / "asm" / "main.asm"), str(image)],
                       check=True, capture_output=True)
        marks |= {i for i, b in enumerate(image.read_bytes()) if b != fill}
    spans = []
    for i in sorted(marks):
        if spans and spans[-1][1] == i:
            spans[-1][1] = i + 1
        else:
            spans.append([i, i + 1])
    return spans


def test_nothing_is_written_elsewhere(rom, new, hooks):
    lines = (ROOT / "tools" / "allowed.txt").read_text("utf-8").splitlines()
    ranges = [[off(int(a, 16)) for a in line.split()[0].split("-")] for line in lines if line and line[0] != "#"]
    allowed = [range(a, b + 1) for a, b in ranges] + [range(a, b) for a, b in hooks]
    assert len(new) == len(rom)
    # No write log: the build overwrites its own writes on purpose (text areas wiped, then filled; blocks and hearts moved).
    # That no step damages another is checked on the result: every text slot below, every label in test_gfx.py.
    assert romdiff.check(rom, new, allowed, [])[0] == []


def test_every_slot_names_its_text(rom, new):
    layout = dict(re.findall(r"^!(\w+) = \$(\w+)$", (engine.GEN / "layout.asm").read_text("utf-8"), re.M))
    texts, bank = script.english(rom, False), engine.TABLES_AT & 0xFF0000
    texts["windows"] = engine.centre(rom, texts["windows"])
    tables = {name: texts[source] for name, source in engine.POINTERS.items()} | {"LABEL_PTRS": engine.label_strings(texts)}
    for name, strings in tables.items():
        assert strings, name
        for i, want in enumerate(strings):
            slot = off(bank | int(layout[name], 16)) + 3 * i
            at = off(int.from_bytes(new[slot:slot + 3], "little"))
            assert new[at:at + len(want) + 1] == want + b"\0", f"{name} {i}"


def test_no_branch_into_a_hook(rom, hooks):
    found = set()
    for i in range(CODE - 4):
        op, near, bank = rom[i], rom[i + 1] | rom[i + 2] << 8, i & ~0x7FFF
        if op & 0x1F == 0x10 or op == 0x80:
            target = i + 2 + (rom[i + 1] ^ 0x80) - 0x80
        elif op == 0x82:
            target = i + 3 + (near ^ 0x8000) - 0x8000
        elif op in (0x20, 0x4C) and near & 0x8000:
            target = bank + (near & 0x7FFF)
        elif op in (0x22, 0x5C) and near & 0x8000 and rom[i + 3] >= 0x80:
            target = off(near | rom[i + 3] << 16)
        else:
            continue
        found |= {cpu(i) for a, b in hooks if a < target < b and not a <= i < b}
    assert {f"{a:06X}" for a in found - set(NOT_BRANCHES)} == set()


def test_no_reader_of_a_moved_text(rom, new, hooks):
    found = set()
    for start, extra in [(t[0], 6 if t[2] == 6 else 3) for t in textrom.TABLES] + [(f[0], 3) for f in textrom.FIELDS]:
        for address in range(start, start + extra):
            word = (address & 0xFFFF).to_bytes(2, "little")
            at = rom.find(word, 1, CODE)
            while at > 0:
                if rom[at - 1] in READS and not any(a <= at - 1 < b for a, b in hooks):
                    found.add(cpu(at - 1))
                at = rom.find(word, at + 1, CODE)
    for address in textrom.unpack(rom):  # every single string: too many chance hits without the bank
        word = (address & 0xFFFF).to_bytes(2, "little")
        at = rom.find(word, 1, CODE)
        while at > 0:
            bank = rom[at + 2] if rom[at - 1] in (0xAF, 0xBF) else cpu(at) >> 16
            if rom[at - 1] in READS and bank == address >> 16 and new[at - 1:at + 2] == rom[at - 1:at + 2]:  # not wiped text
                found.add(cpu(at - 1))
            at = rom.find(word, at + 1, CODE)
    assert {f"{a:06X}" for a in found - set(NOT_READERS)} == set()
