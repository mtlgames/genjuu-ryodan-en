-- For tools/tour.py: at the end of a run, the engine's two QA counters (asm/main.asm: !CLIP, !OVF).
L.on_frame(function(n)
  if n ~= FRAMES - 1 then return end
  local function word(a) return emu.read(a, emu.memType.snesMemory) | emu.read(a + 1, emu.memType.snesMemory) << 8 end
  L.log(string.format("ENGINE clip %d overflow %d", word(0x7E1878), word(0x7E187A)))end)
