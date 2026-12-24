-- The font cells of the English engine (asm/main.asm) at the first frame: how many are taken, and by which tilemap words.
--   emu.py build/genjuu-ryodan_en.sfc --out OUT --state-in X.mss --frames 5 --script tools/debug/cells.lua
local SNES = emu.memType.snesMemory
local function word(a) return emu.read(a, SNES) | emu.read(a + 1, SNES) << 8 end
local done = false
L.on_frame(function()
  if done then return end
  done = true
  local rows, taken = {}, 0
  for code = 1, 255 do
    local owner = word(0x7EFD00 + 2 * code)
    if owner > 0 and word((owner >= 0xF800 and 0x7F0000 or 0x7E0000) + owner) & 0x3FF == (code >> 4) * 32 + code % 16 then
      taken = taken + 1
      local at = owner >> 6 << 6
      rows[at] = (rows[at] or 0) + 1
    end
  end
  local list = {}
  for at, n in pairs(rows) do list[#list + 1] = string.format("%04X:%d", at, n) end
  table.sort(list)
  L.log(string.format("CELLS taken %d, ring %02X, cover %04X, base %02X, clip %d, overflow %d, screen %02X%02X", taken, word(0x7E1866),
    word(0x7EFD00), word(0x7E186A), word(0x7E1878), word(0x7E187A), emu.read(0x7E0043, SNES), emu.read(0x7E0044, SNES)))
  L.log("CELLS by tilemap line: " .. table.concat(list, " "))
end)
