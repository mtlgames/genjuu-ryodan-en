-- The life of one font cell of the English engine: every change of its owner, its !SHOWN byte and one VRAM tilemap word.
--   emu.py build/genjuu-ryodan_en.sfc --out OUT --script tools/debug/warp.lua --script tools/debug/celltrace.lua --var CODE=15 --var AT=0x6E64
local SNES, VRAM = emu.memType.snesMemory, emu.memType.snesVideoRam
local function word(a, kind) return emu.read(a, kind or SNES) | emu.read(a + 1, kind or SNES) << 8 end
local last = ""

L.on_write(0x7EFD00 + 2 * CODE + 1, 0x7EFD00 + 2 * CODE + 1, function(_, value)
  L.log(string.format("CELL f%d %02X given to %02X%02X, shown %02X", L.frame, CODE, value, word(0x7EFD00 + 2 * CODE) & 0xFF,
    emu.read(0x7EFF00 + CODE, SNES)))
end)

L.on_frame(function(n)
  local owner = word(0x7EFD00 + 2 * CODE)
  local line = string.format("owner %04X holds %04X, shown %02X, VRAM %04X = %04X, pending %04X+%04X to %04X, blank %02X, screen %02X%02X", owner,
    word((owner >= 0xF800 and 0x7F0000 or 0x7E0000) + owner), emu.read(0x7EFF00 + CODE, SNES), AT, word(2 * AT, VRAM),
    word(0x7EFEE0), word(0x7EFEE2), word(0x7EFEE4), emu.read(0x7E005C, SNES), emu.read(0x7E0043, SNES), emu.read(0x7E0044, SNES))
  if line ~= last then L.log(string.format("CELL f%d %s", n, line)) end
  last = line
end)
