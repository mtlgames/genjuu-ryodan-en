-- Is a WRAM range free? Fills it with a pattern once the scene is running and logs what changed by the end of the run.
--   emu.py ROM --out OUT --script tools/debug/free_wram.lua --var LO=0x7EF000 --var HI=0x7EFCFF [--state-in X.mss | with warp.lua]
-- Say "free" only after many scenes: long battles, every menu, the ending.
local WRAM = emu.memType.snesWorkRam
local lo, hi = LO - 0x7E0000, HI - 0x7E0000
local seeded, hit = false, {}
local function pattern(a) return (a * 7 + 0x5A) & 0xFF end
L.on_frame(function(f)
  if not seeded and f >= (SEED_AT or 2) then
    for a = lo, hi do emu.write(a, pattern(a), WRAM) end
    seeded = true
  elseif seeded and (f % 120 == 0 or f == FRAMES - 1) then
    for a = lo, hi do
      if emu.read(a, WRAM) ~= pattern(a) then hit[a >> 6] = true end
    end
  end
  if f == FRAMES - 1 then
    local list = {}
    for block in pairs(hit) do list[#list + 1] = string.format("%06X", 0x7E0000 + (block << 6)) end
    table.sort(list)
    L.log("WRAM touched in blocks of 40: " .. (#list > 0 and table.concat(list, " ") or "none"))
  end
end)
