-- Debug warp: from a cold boot, skip the logos, write one scene's RAM, set the screen state and play its steps.
--   python -X utf8 tools/skill.py emu.py build/genjuu-ryodan_en.sfc --out work/qa/warp --script tools/debug/warp.lua
--       --var "SCENE='battle_map01'" --frames 1800 --sheet
--   options, each --var NAME=1: GOD (player 1 keeps 9999 mana), TRACE (log each screen and step)
--   scene_states.py regen also passes SCENE_FLAG/SCENE_VAL (the RAM byte proving the scene is reached): this logs
--   "SCENE_OK <scene>" / "SCENE_FAIL <scene>" each time that check flips, and the last line must be SCENE_OK.
-- How it works (docs/re/screens.md): the main loop at $80:8171 calls the handler of screen $43 every frame, and that
-- handler jumps through its step $44. Writing both between two frames enters any screen; its first step loads
-- everything it draws. $45/$46 is the screen to go back to, $49 a running fade, $4A a tutorial page over the screen.

local SNES = emu.memType.snesMemory
local function peek(a) return emu.read(a, SNES) end
local function poke(a, v) emu.write(a, v, SNES) end
local function state() return peek(0x7E0043) << 8 | peek(0x7E0044) end

local LOGOS, TITLE = 0x0100, 0x0202
local scenes = dofile(ROOT .. "tools/debug/scenes.lua")

-- "0ADD=05 0AEB=00,01 700657=01": bytes in low WRAM or at a full address, a list fills the addresses that follow
local function write(spec)
  for a, list in spec:gmatch("(%x+)=([%x,]+)") do
    local at = (#a > 4 and 0 or 0x7E0000) + tonumber(a, 16)
    for v in list:gmatch("%x+") do poke(at, tonumber(v, 16)); at = at + 1 end
  end
end

local scene = SCENE and SCENE ~= "" and (scenes[SCENE] or error("warp.lua: no scene " .. tostring(SCENE))) or nil
local warped = not scene  -- no SCENE: only cheats and the flag check (scene_states.py --sav-cases)
local step, due, last, traced = 1, nil, nil, nil

local function enter()
  write(scene.poke or "")
  poke(0x7E0044, scene.go & 0xFF)
  poke(0x7E0043, scene.go >> 8)
  warped = true
  L.log("WARP " .. SCENE .. " frame " .. L.frame)
end
-- The main loop runs from WRAM: $00:1C2B (ROM $80:8195) is its "LDA $43". The first pass after boot has set up the
-- save RAM wants the logos (screen 01): go to the scene instead, so no run waits 700 frames for the title.
L.on_exec(0x001C2B, 0x001C2B, function()
  if not warped and (state() == LOGOS or state() == TITLE) then enter() end
end)

-- steps: { state, frames to wait there, "keys" or "poke" spec, address, value }: state 0 means any; with an address, the
-- step also waits for that byte (the computer's turn runs through the same states as the player's)
local function play(n)
  local s = scene.steps and scene.steps[step]
  if not s then return end
  if not due then
    if (s[1] == 0 or s[1] == state()) and peek(0x7E0049) == 0 and (not s[4] or peek(s[4]) == s[5]) then due = n + s[2] end
  elseif n >= due then
    if s[3]:find("=") then write(s[3]) else L.press(s[3], 6); L.press("-", 20) end
    step, due = step + 1, nil
  end
end

L.on_frame(function(n)
  if GOD then write("0AF2=0F,27") end  -- 9999
  if TRACE and state() ~= traced then
    traced = state()
    L.log(string.format("f%d state %04X return %02X%02X", n, traced, peek(0x7E0045), peek(0x7E0046)))
  end
  if warped and scene and L.route_done() then play(n) end
  if SCENE_FLAG then
    local ok = warped and not (scene and scene.steps and scene.steps[step]) and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
