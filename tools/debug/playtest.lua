-- Playtest cheat for play.py sessions (new session only: --script tools/debug/playtest.lua). Player 1 keeps 9999 mana, and
-- Select, on the battle map in player 1's turn with no menu open, wins the battle the way the game ends it: the other side
-- is marked beaten ($0997) and the map goes to step $5A (docs/re/screens.md).
local SNES = emu.memType.snesMemory
local function peek(a) return emu.read(a, SNES) end
local function poke(a, v) emu.write(a, v, SNES) end

L.on_frame(function()
  poke(0x7E0AF2, 0x0F); poke(0x7E0AF3, 0x27)
  local pad = emu.getInput(0)
  if pad.select and peek(0x7E0043) == 0x06 and peek(0x7E0044) == 0x05 and peek(0x7E00C3) == 0 then
    poke(0x7E0997, 0x02); poke(0x7E0044, 0x5A)
    L.log("PLAYTEST: battle won by Select")
  end
end)
