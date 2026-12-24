"""The dump is the one listed in rom.sha1 (skipped in a clone without a dump)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build
import check_rom


@pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")
def test_dump():
    check_rom.check()
    assert build.ROM.stat().st_size == 0x400000
