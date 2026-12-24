-- String viewer: one cold boot shows strings FROM..TO of one KIND in the game's own box, one after the other.
-- Run it through tools/debug/view.py, which also lists the kinds, checks that no id was missed and makes the sheets.
--   emu.py ROM --out DIR --script tools/debug/viewer.lua --var "KIND='window'" --var FROM=0 --var TO=62 --frames 20000
-- Logs "SHOWN <kind> <id> <shot>" per shot and "DONE" at the end; ends the run itself.
-- Ids reach the drawing code the way the game passes them: a WRAM variable, or the operand of the "LDA #id" before the
-- draw call, patched in the emulator's copy of the ROM. Nothing here changes the built file.

local SNES = emu.memType.snesMemory
local function peek(a) return emu.read(a, SNES) end
local function poke(a, v) emu.write(a, v, SNES) end
local function state() return peek(0x7E0043) << 8 | peek(0x7E0044) end
local function rom(a, ...)  -- bytes at a CPU address of the emulated ROM
  for i, v in ipairs({ ... }) do emu.write(L.rom_off(a) + i - 1, v, emu.memType.snesPrgRom) end
end
local function word(a) return peek(a) | peek(a + 1) << 8 end
local function write(spec)
  for a, list in spec:gmatch("(%x+)=([%x,]+)") do
    local at = 0x7E0000 + tonumber(a, 16)
    for v in list:gmatch("%x+") do poke(at, tonumber(v, 16)); at = at + 1 end
  end
end

local NAME = "0ACB=48,74,81,7E,74,82,00,00 "
local MAP = NAME .. "0A82=00 0ADD=00 0AEB=00,01 0ADF=01 0AE2=00 0AE0=00 0A8A=01,06,0C"
local STATS = "0930=05 08F8=05,2A 45=05,3D"
-- DESC, EFFECT, MOVE: the engine's tables of 24-bit pointers (unit description, attack effect, movement) and SCRATCH, free
-- ROM behind its code for the strings made below: view.py passes the addresses of this build.
local LOGOS = 0x0100

-- frame (border) of each window, as the game pairs them: the byte pairs at $80:ED36 and the calls of $80:E068 followed
-- by $85:C289. 1, 5, 54 and 55: no pair found, a frame of their width. Widths: FRAMES in tools/engine.py.
local FRAMES = { [0] = 0, [1] = 8, [5] = 4, [8] = 16, [26] = 36, [54] = 51, [55] = 51, [2] = 12, [3] = 13, [4] = 12, [6] = 14, [7] = 35, [9] = 15, [10] = 15, [11] = 12, [12] = 20, [13] = 21, [14] = 22,
  [15] = 23, [16] = 24, [17] = 25, [18] = 26, [19] = 27, [20] = 28, [21] = 29, [22] = 31, [23] = 32, [24] = 30, [25] = 33, [27] = 34,
  [28] = 44, [29] = 22, [30] = 29, [31] = 32, [32] = 43, [33] = 45, [34] = 46, [35] = 41, [36] = 41, [37] = 42, [38] = 49, [47] = 30,
  [48] = 47, [50] = 48, [51] = 49, [52] = 50,[53] = 49, [56] = 52, [57] = 43, [59] = 35, [60] = 56 }
local WINDOWS = 0x85C5F1
local MODE_BOX = 0x5AEA  -- WRAM cell of the text under the mode boards: those records only fit that screen

-- Entries of the name tables, ten to a view: { type of code FD, count } (docs/re/text.md); type 4 is unused by the game
-- and is pointed at the tables that have no type.
local NAMES = { { 0, 13 }, { 1, 118 }, { 2, 6 }, { 3, 44 }, { 5, 82 }, { 6, 6 }, { 4, 90, "TERRAIN" }, { 4, 12, "SKILL" } }
local function name_view(id)
  for _, t in ipairs(NAMES) do
    local views = (t[2] + 9) // 10
    if id < views then return t, id * 10 end
    id = id - views
  end
  error("no name view")
end

local function describe(ptr)  -- unit 5's description becomes the string at ptr
  rom(DESC + 15, ptr & 0xFF, ptr >> 8 & 0xFF, ptr >> 16)
end
local function pointer(at) return word(at) | peek(at + 2) << 16 end

-- kind = { go, setup(id) before the jump, ready = state that shows it, wait = frames there, next = key that turns a
--          page or closes the box, more(id) = true while the same id has pages left }
local KINDS = {
  unit = { go = 0x0529, ready = 0x052A, wait = 8, setup = function(id) write(STATS); poke(0x7E0930, id) end },
  effect = { go = 0x0529, ready = 0x052A, wait = 8, setup = function(id) write(STATS); describe(pointer(EFFECT + 3 * id)) end },
  move = { go = 0x0529, ready = 0x052A, wait = 8, setup = function(id) write(STATS); describe(pointer(MOVE + 3 * id)) end },
  name = { go = 0x0529, ready = 0x052A, wait = 8, setup = function(id)
    write(STATS)
    local t, first = name_view(id)
    if t[3] then rom(NAMES_AT + 2 * t[1], _G[t[3]] & 0xFF, _G[t[3]] >> 8 & 0xFF) end
    local text, index = {}, SCRATCH + 80
    for i = 0, math.min(9, t[2] - first - 1) do
      rom(index + i, first + i)
      if i % 2 == 1 then text[#text + 1] = 0xF3; text[#text + 1] = 12 end  -- second column
      for _, b in ipairs({ 0xFD, t[1], index + i & 0xFF, index + i >> 8 & 0xFF }) do text[#text + 1] = b end
      if i % 2 == 1 then text[#text + 1] = 0xFF end
    end
    text[#text + 1] = 0
    rom(SCRATCH, table.unpack(text))
    describe(SCRATCH)
  end },
  map = { go = 0x0550, ready = 0x0551, wait = 8, setup = function(id) write(MAP); poke(0x7E0ADD, id) end },
  music = { go = 0x0800, ready = 0x0801, wait = 8, setup = function(id)
    rom(0x81B70F,0xEA, 0xEA, 0xEA)  -- STZ $08E5: the screen opens on music 0
    poke(0x7E08E5, id)
  end },
  mode = { go = 0x0500, ready = 0x0501, wait = 8, setup = function(id) write(MAP .. " 0A86=03"); rom(0x81AE5D, id) end },
  story = { go = 0x0A01, ready = 0x0A02, wait = 60, scroll = 60, setup = function(id)
    write(NAME .. "45=05,36")
    poke(0x7E08EA, id < 5 and id or 0x80 | id - 5)
  end },
  window = { map = true, go = 0x0630, ready = 0x0631, wait = 20, next = "b", setup = function(id)
    local frame = FRAMES[id] or 0x33  -- 61 and 62 belong to other screens
    rom(0x8197B3 + 2 * frame, 0xE0, 0x60)  -- frames of other screens sit below this one's map, over the font
    rom(0x80E44A, frame)
    rom(0x80E44F, id)
  end },
  tutorial = { map = true, ready = 0x0605, wait = 90, next = "a", setup = function(id)
    poke(0x7E08EB, 0); poke(0x7E08F6, 0x06); poke(0x7E08F7, 0x05); poke(0x7E004A, 0x80 | id)
  end, more = function() return peek(0x7E004A) ~= 0 end },
}
local kind = KINDS[KIND] or error("viewer.lua: no kind " .. tostring(KIND))

-- ids that this kind's screen can't show are left out here and listed by view.py under the kind that shows them
local function skip(id)
  if KIND ~= "window" and KIND ~= "mode" then return false end
  local cell = word(WINDOWS + 6 * id + 2)
  return (cell == MODE_BOX) ~= (KIND == "mode")
end

local id, page, due, jump, started = FROM - 1, 0, nil, nil, 0
local mode = "boot"  -- boot, map (waiting for the battle map), show, close

local function advance(n)
  repeat id = id + 1 until id > TO or not skip(id)
  if id > TO then L.log("DONE"); L.stop(); mode = "end"; return end
  page, due, started, mode = 0, nil, n, "show"
  kind.setup(id)
  jump = kind.go
end

L.on_exec(0x001C2B, 0x001C2B, function()  -- the main loop's "LDA $43" (warp.lua)
  if mode == "boot" and state() == LOGOS then
    if kind.map then write(MAP); jump, mode = 0x0604, "map" else advance(L.frame) end
  end
  if jump then
    poke(0x7E0044, jump & 0xFF); poke(0x7E0043, jump >> 8); poke(0x7E0049, 0)
    jump = nil
  end
end)

local function shot(n)
  local name = string.format("%s_%03d_%02d.png", KIND, id, page)
  L.shot(name)
  L.log(string.format("SHOWN %s %d %s", KIND, id, name))
  page, due = page + 1, nil
end

L.on_frame(function(n)
  if mode == "boot" or mode == "end" or not L.route_done() then return end
  if mode ~= "map" and n - started > 3000 then L.log("MISS " .. KIND .. " " .. id); advance(n); return end
  local settled = state() == kind.ready and peek(0x7E0049) == 0 and jump == nil
  if mode == "map" then
    if state() == 0x060C then L.press("-", 30); L.press("a", 6); L.press("-", 20)
    elseif state() == 0x0605 then advance(n) end
  elseif mode == "show" then
    if kind.scroll and settled then
      -- three times the speed: $24 is the scroll in thirds of a pixel, $26 counts to $48 between lines
      local at, line = word(0x7E0024) + 2, peek(0x7E0026)
      if line % 3 == 1 and line < 0x46 then
        poke(0x7E0024, at & 0xFF); poke(0x7E0025, at >> 8); poke(0x7E0026, line + 2)
      end
    end
    if kind.scroll and page > 0 and not settled then advance(n); return end
    if not settled then due = nil; return end
    due = due or n + (page > 0 and kind.scroll or kind.wait)
    if n < due then return end
    shot(n)
    if kind.scroll then return end
    if kind.next then L.press(kind.next, 6); L.press("-", 30); mode = "close" else advance(n) end
  elseif mode == "close" then
    if kind.more and kind.more() then mode = "show" elseif state() ~= 0x0631 then advance(n) end
  end
end)
