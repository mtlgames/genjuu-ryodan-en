-- With warp.lua: every font cell of the English engine is taken and every row covered until the screen of STEP ($43,$44) comes up,
-- as a long game may leave them. For The End, which loads its font by itself: --var "SCENE='the_end_board1'" --var STEP=0x0B27
local SNES = emu.memType.snesMemory
local function peek(a) return emu.read(a, SNES) end
L.on_frame(function(n)
  if peek(0x7E0043) << 8 | peek(0x7E0044) == STEP and not done then
    done = true
    for code = 1, 0xEF do emu.write(0x7EFF00 + code, 0x7B, SNES) end
    emu.write(0x7EFD00, 0xFF, SNES)
    emu.write(0x7EFD01, 0xFF, SNES)
    L.log("USED: every cell, frame " .. n)
  end
end)
