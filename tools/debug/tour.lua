-- For tools/tour.py, two checks of the English engine (asm/main.asm) that no picture shows for sure:
-- * at the end of a run, its QA counters !CLIP and !OVF;
-- * letters sent over graphics: a screen may put its own tiles on rows of the menu font (the world map's MAP and digits), and
--   a row of letters sent there later replaces them ("over"), or they replace letters on the screen ("under"). Follows every
--   DMA to VRAM since the font was loaded;
-- * cells reused: a cell is given to a new letter while the screen still shows it somewhere, so another text changes.
local SNES = emu.memType.snesMemory
local function peek(a) return emu.read(a, SNES) end
local function word(a) return peek(a) | peek(a + 1) << 8 end
local base, covered, over, screen = nil, {}, 0, nil

local maps, shown, shown_at, reused = {}, {}, nil, 0  -- maps: the tile maps of layer 3, by the frame that last used them
L.on_write(0x2109, 0x2109, function(_, value) maps[(value & 0x7C) << 8] = L.frame end)

local function visible(code)  -- where a tile map in VRAM shows this cell, or nil
  local ppu = emu.getState()
  if ppu["ppu.forcedBlank"] or ppu["ppu.screenBrightness"] == 0 then return nil end
  if shown_at ~= L.frame then
    shown, shown_at = {}, L.frame
    for map, frame in pairs(maps) do
      -- the battle map splits the screen: from line 168 on rows 16.. of the map at $3C00; above it rows 0-20 of the windows' map,
      -- and in lines 26-107 rows 20.. of the summon list's map at $6C00 (row 19 is the original's own frame, under the edge).
      -- The stats screen draws the unit's name in rows 3-4 with tiles of its own at $5000, not with this font
      local first, last = 0, 0x3FF
      local mode, step = peek(0x7E0043), peek(0x7E0044)
      if mode == 0x06 or mode == 0x0C then  -- the map, and a summoning on it
        if map == 0x3C00 then first = 0x200 elseif map == 0x6C00 then first = 0x280 else last = 0x29F end
      elseif mode == 0x05 and step >= 0x29 and step <= 0x3B and map == 0x6400 then
        first = 0xA0
      end
      for i = first, frame >= L.frame - 2 and last or -1 do
        local at = 2 * (map + i)
        shown[(emu.read(at, emu.memType.snesVideoRam) | emu.read(at + 1, emu.memType.snesVideoRam) << 8) & 0x3FF] = map + i
      end
    end
  end
  return shown[(code >> 4) * 32 + code % 16]
end

local ever, template = {}, {}
local drawn = {}  -- cells the engine gave out since the font was loaded: it writes their !OWNER, 2 bytes a cell
L.on_write(0x7EFD03, 0x7EFEDF, function(at, value)
  if at % 2 == 0 or value == 0 then return end  -- the high byte comes last; 0 = the cell is given back
  local code = (at - 0x7EFD00) >> 1
  local owner = value << 8 | peek(at - 1)
  -- main_loop: the game shows the same text again at another place; a new letter's word is written after its owner
  if owner >= 0xF800 and word(0x7F0000 + owner) & 0x3FF == (code >> 4) * 32 + code % 16 then return end
  local seen = visible(code)
  if seen and not ever[code] then template[seen] = true end  -- no letter of ours: the map's own tile, in a row off the screen
  drawn[code], ever[code] = true, true
  -- the stats screen draws a new description over the old one in its buffer, and there are no cells for both: the old one may
  -- flicker until the buffer is sent
  if seen and base == 0x1000 and seen >> 10 == 0x6400 >> 10 and peek(0x7E0043) == 0x05
     and word(0x7E6662 + 2 * (seen - 0x6400)) & 0x3FF ~= (code >> 4) * 32 + code % 16 then return end
  if seen and not template[seen] then
    reused = reused + 1
    if reused <= 20 then
      L.log(string.format("REUSED f%d cell %02X, still shown at %04X, now for %02X%02X, screen %02X%02X", L.frame, code, seen, value,
        peek(at - 1), peek(0x7E0043), peek(0x7E0044)))
    end
  end
end)

local function live(row)  -- does a tilemap word still show one of them, in this row of 16? (from $F800 on it is in !WINMAP)
  for code = row * 16, row * 16 + 15 do
    local owner = word(0x7EFD00 + 2 * code)
    if drawn[code] and word((owner >= 0xF800 and 0x7F0000 or 0x7E0000) + owner) & 0x3FF == row * 32 + code % 16 then return true end
  end
end

local under = {}  -- found while the screen is blank: they count when it lights up and the font wasn't loaded again
L.on_write(0x420B, 0x420B, function(_, value)
  for ch = 0, 7 do
    local b = 0x4300 + ch * 16
    if value & (1 << ch) ~= 0 and peek(b + 1) == 0x18 then
      local source, size, at = peek(b + 4) << 16 | word(b + 2), word(b + 5), emu.getState()["ppu.vramAddress"]
      if source == 0x7F0000 and size == 0x2000 then
        base, covered, drawn, screen, under = at, {}, {}, peek(0x7E0043), {}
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
              under[#under + 1] = string.format("LETTERS under %06X at %04X", source, page << 8)
            end
          end
        end
      end
    end
  end
end)

L.on_frame(function(n)
  if #under > 0 then
    local ppu = emu.getState()
    if not ppu["ppu.forcedBlank"] and ppu["ppu.screenBrightness"] > 0 then
      for _, line in ipairs(under) do L.log(line) end
      over, under = over + #under, {}
    end
  end
  if n ~= FRAMES - 1 then return end
  L.log(string.format("ENGINE clip %d overflow %d letters over graphics %d cells reused %d", word(0x7E1878), word(0x7E187A), over, reused))
end)
