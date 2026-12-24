-- For tools/tour.py, two checks of the English engine (asm/main.asm) that no picture shows for sure:
-- * at the end of a run, its QA counters !CLIP and !OVF;
-- * letters sent over graphics: a screen may put its own tiles on rows of the menu font (the world map's MAP and digits), and
--   a row of letters sent there later replaces them ("over"), or they replace letters on the screen ("under"). Follows every
--   DMA to VRAM since the font was loaded.
local SNES = emu.memType.snesMemory
local function peek(a) return emu.read(a, SNES) end
local function word(a) return peek(a) | peek(a + 1) << 8 end
local base, covered, over, screen = nil, {}, 0, nil

local drawn = {}  -- cells the engine gave out since the font was loaded: it writes their !OWNER, 2 bytes a cell
L.on_write(0x7EFD02, 0x7EFEFF, function(at) drawn[(at - 0x7EFD00) >> 1] = true end)

local function live(row)  -- does a tilemap word still show one of them, in this row of 16? (from $F800 on it is in !WINMAP)
  for code = row * 16, row * 16 + 15 do
    local owner = word(0x7EFD00 + 2 * code)
    if drawn[code] and word((owner >= 0xF800 and 0x7F0000 or 0x7E0000) + owner) & 0x3FF == row * 32 + code % 16 then return true end
  end
end

L.on_write(0x420B, 0x420B, function(_, value)
  for ch = 0, 7 do
    local b = 0x4300 + ch * 16
    if value & (1 << ch) ~= 0 and peek(b + 1) == 0x18 then
      local source, size, at = peek(b + 4) << 16 | word(b + 2), word(b + 5), emu.getState()["ppu.vramAddress"]
      if source == 0x7F0000 and size == 0x2000 then
        base, covered, drawn, screen = at, {}, {}, peek(0x7E0043)
        if RING then emu.write(0x7E1866, RING, SNES) end  -- start giving out cells somewhere else (ring.py)
      elseif base and source >= 0x7F0000 and source < 0x7F2000 and size == 0x200 then
        if covered[at >> 8] then
          over = over + 1
          L.log(string.format("LETTERS over %06X at %04X", covered[at >> 8], at))
        end
      elseif base and at <= base and at + size // 2 >= base + 0x1000 then  -- all of the font: a screen without menu texts
        base = nil
      elseif base and size >= 0x200 then  -- smaller ones are columns of a tile map
        L.log(string.format("GRAPHICS %06X %04X at %04X, font at %04X, screen %02X%02X", source, size, at, base, peek(0x7E0043), peek(0x7E0044)))
        for page = at >> 8, (at + size // 2 - 1) >> 8 do
          if page >= base >> 8 and page < (base >> 8) + 16 then
            covered[page] = source
            if peek(0x7E0043) == screen and live(page - (base >> 8)) then
              over = over + 1
              L.log(string.format("LETTERS under %06X at %04X", source, page << 8))
            end
          end
        end
      end
    end
  end
end)

L.on_frame(function(n)
  if n ~= FRAMES - 1 then return end
  L.log(string.format("ENGINE clip %d overflow %d letters over graphics %d", word(0x7E1878), word(0x7E187A), over))
end)
