-- The scene list of warp.lua: name = { go = screen << 8 | step, poke = "ADDR=bytes ...", steps = {...} }.
-- WRAM used (docs/re/screens.md): 0A82 mode (0 story, 1 gaiden, 2 free play), 0ADD map, 0A85 maps won, 0A86 unlock bits,
-- 0AEB/0AEC who plays each side (0 pad, 1 computer, 2 computer being watched, 3 title demo), 0ADF battle animation, 0ACB player name, 0AA3 map flags,
-- 0A8A units owned, 08EA scenario id (bit 7: before a map, else a chapter opening), 0930 unit, 0997 sides beaten.
-- scenes.tsv lists the ones check.py keeps states of, with the byte that proves each; the other scenarioNN, map_cardNN
-- and map_infoNN run by name (the viewer shows their strings).
local NAME = " 0ACB=48,74,81,7E,74,82,00,00 700657=48,74,81,7E,74,82,00,00" -- WRAM and slot 1: screens read either
local UNITS = " 0A8A=01,06,0C,02,03,04,05,07,08,09"
local SIDES = " 0AEB=00,01 0ADF=01 0AE2=00 0AE0=00"
local STORY = "0A82=00 0ADD=00" .. NAME .. UNITS .. SIDES
local S = {}

local function then_play(scene, ...)  -- the same scene with more steps after it
  local s = { go = scene.go, poke = scene.poke, steps = { table.unpack(scene.steps or {}) } }
  for _, x in ipairs({ ... }) do s.steps[#s.steps + 1] = x end
  return s
end

-- the way a player gets there: title, empty slot 1, one letter, おわり, story, no rules, prologue, first map, then a
-- save in the middle of the battle (tools/debug/save.py takes its base from this one)
S.title = { go = 0x0101, steps = { { 0x0202, 30, "start" } } }  -- Start ends the logo's slow zoom
S.save_slots = then_play(S.title, { 0x020A, 60, "a" })
S.name_entry = then_play(S.save_slots, { 0x0505, 40, "a" }, { 0x0506, 40, "a" }, { 0x0509, 60, "a" })
S.name_typed = then_play(S.name_entry, { 0x0509, 60, "right" }, { 0x0509, 30, "a" }, { 0x0509, 30, "down" }, { 0x0509, 40, "a" },
  { 0x0509, 30, "down" }, { 0x0509, 40, "down" }, { 0x0509, 40, "right" }, { 0x0509, 30, "a" }, { 0x0509, 30, "C7=07" }, { 0x0509, 30, "a" })
-- its buttons: Back, Space, a letter, Clear, a letter, and the B button
S.name_buttons = then_play(S.name_typed, { 0x0509, 40, "C7=02 091F=00" }, { 0x0509, 30, "a" }, { 0x0509, 40, "C7=00" }, { 0x0509, 30, "a" },
  { 0x0509, 40, "C7=09 091F=06" }, { 0x0509, 30, "a" }, { 0x0509, 40, "C7=01 091F=00" }, { 0x0509, 30, "a" },
  { 0x0509, 40, "C7=09 091F=07" }, { 0x0509, 30, "a" }, { 0x0509, 30, "a" }, { 0x0509, 30, "b" }, { 0x0509, 30, "down" })
S.map_confirm = then_play(S.name_entry, { 0x0509, 60, "C7=03 091F=00" }, { 0x0509, 10, "a" }, { 0x0501, 60, "a" },
  { 0x0503, 60, "right" }, { 0x0503, 30, "a" }, { 0x0A02, 60, "a" }, { 0x0537, 60, "a" }, { 0x0640, 60, "a" })
S.new_game_save = then_play(S.map_confirm, { 0x0641, 30, "a" }, { 0x0A02, 60, "a" }, { 0x060C, 60, "a" }, { 0x0605, 30, "x" }, { 0x0621, 20, "down" },
  { 0x0621, 20, "right" }, { 0x0621, 20, "a" }, { 0x0531, 40, "left" }, { 0x0531, 20, "a" }, { 0x0539, 40, "a" })

-- the same way with a save that has progress: tools/tour.py boots the names that start with sav_ on work/saves/stress_full.srm
S.sav_slots = then_play(S.title, { 0x020A, 60, "a" })
S.sav_battle = S.sav_slots  -- on base.srm, saved in the middle of a battle
S.sav_copy = then_play(S.sav_slots, { 0x0505, 40, "right" }, { 0x0505, 30, "a" })
S.sav_erase = then_play(S.sav_slots, { 0x0505, 40, "down" }, { 0x0505, 20, "right" }, { 0x0505, 30, "a" })
S.sav_erase_ask = then_play(S.sav_erase, { 0x0506, 60, "a" })
S.sav_erased = then_play(S.sav_erase_ask, { 0x0549, 40, "left" }, { 0x0549, 30, "a" })
S.sav_copy_ask = then_play(S.sav_copy, { 0x0505, 90, "a" })
S.sav_modes = then_play(S.sav_slots, { 0x0505, 40, "a" }, { 0x0506, 60, "a" })
S.sav_story = then_play(S.sav_modes, { 0x0501, 60, "a" })
S.sav_restart = then_play(S.sav_story, { 0x052C, 40, "down" }, { 0x052C, 40, "a" })
S.sav_world = then_play(S.sav_story, { 0x052C, 40, "a" })

-- menus outside a battle
S.mode_select = { go = 0x0500, poke = "0A86=00" .. NAME }
S.mode_select_all = { go = 0x0500, poke = "0A86=03" .. NAME }
S.free_play = then_play(S.mode_select_all, { 0x0501, 60, "right" }, { 0x0501, 30, "a" })
S.free_play_setup = then_play(S.free_play, { 0x052E, 40, "down" }, { 0x052E, 30, "a" })
S.gaiden = then_play(S.mode_select_all, { 0x0501, 60, "right" }, { 0x0501, 30, "down" }, { 0x0501, 30, "a" })
S.gaiden_setup = then_play(S.gaiden, { 0x052E, 40, "down" }, { 0x052E, 30, "a" })
S.rules_prompt = { go = 0x0502 }
S.controls = { go = 0x0530 }
S.settings = then_play(S.controls, { 0x0531, 40, "a" })
S.controls_save = then_play(S.controls, { 0x0531, 40, "left" }, { 0x0531, 20, "a" })
S.sound_test = { go = 0x0800 }
S.battle_test = { go = 0x0900 }  -- leftover debug menu: any two units, attacks and terrains
S.test_map = { go = 0x0601, poke = STORY }  -- leftover map 37 with a name on each kind of terrain; no code goes there
S.battle_scene = then_play(S.battle_test, { 0x0901, 30, "a" })
S.battle_scene_wide =then_play(S.battle_test, { 0x0901, 30, "1518=3D,4B 151A=65,67 151C=0A,0A" }, { 0x0901, 10, "a" })  -- the widest names

-- between battles
S.world_map = { go = 0x0536, poke = STORY }
S.world_map_days = { go = 0x0536, poke = STORY .. " 0A87=2C,01" }  -- 300 days on the road
S.world_map_won = { go = 0x0536, poke = STORY .. " 0A85=05 0AA3=83,83,83,83,83,02" }
S.army = { go = 0x0516, poke = STORY .. " 0A85=01" }
S.army_join = then_play(S.army, { 0x0517, 40, "a" })
S.army_save = then_play(S.army, { 0x0517, 40, "down" }, { 0x0517, 20, "down" }, { 0x0517, 20, "a" })
-- the widest name, every unit, three-digit days
local FULL = "0A82=00 0ADD=1F 0ACB=57,57,57,57,57,57,00,00 0A8A=01,02,03,04,05,06,07,08,09,0A,0B,0C,0D,0E,0F,10,11,12,13,14 0A87=E7,03" ..
  SIDES .. " 0A85=20 0AA3=" .. string.rep("83,", 32)
S.full_army = { go = 0x0516, poke = FULL }
S.full_army_join = then_play(S.full_army, { 0x0517, 40, "a" })
S.full_army_last = then_play(S.full_army_join, { 0x0519, 40, "up" }, { 0x0519, 40, "up" }, { 0x0519, 40, "up" })
S.full_world = { go = 0x0536, poke = FULL }
S.full_map_info = { go = 0x0550, poke = FULL }
S.full_win = then_play({ go = 0x0604, poke = FULL }, { 0x060C, 60, "a" }, { 0x0605, 30, "0997=02 0ADE=63 44=5A" })
S.full_menu = then_play({ go = 0x0604, poke = FULL }, { 0x060C, 60, "a" }, { 0x0605, 30, "0ADE=63" }, { 0x0605, 30, "x" })
S.full_summon = then_play(S.full_menu, { 0x0621, 20, "0AF2=0F,27" }, { 0x0621, 20, "a" })
local function downs(at)  -- to the end of a list of twenty
  local steps = {}
  for i = 1, 19 do steps[i] = { at, 8, "down" } end
  return table.unpack(steps)
end
S.full_summon_last = then_play(S.full_summon, downs(0x0627))
-- side 1's twenty units ($0D25, 2 bytes each): the widest names, then owner, health, supplies and each status
S.full_units = then_play(S.full_menu, { 0x0621, 20, "0D25=49,00,3D,00,4B,00,14,00,45,00,13,00,0E,00,0D,00,07,00,12,00,3F,00,42,00,44,00,43,00,10,00,3A,00," ..
  "3E,00,31,00,30,00,15,00 0D75=" .. ("01,00,"):rep(20) .. " 0DC5=" .. ("0A,0A,"):rep(20) .. " 0EB5=" .. ("09,0B,"):rep(20) ..
  " 0E15=" .. ("01,00,02,00,03,00,04,00,05,00,"):rep(4) }, { 0x0621, 20, "down" }, { 0x0621, 20, "a" })
S.full_units_last = then_play(S.full_units, downs(0x0540))
S.army_pick = then_play(S.army, { 0x0517, 40, "a" }, { 0x0519, 60, "up" })
S.recruit_one = { go = 0x0521, poke = STORY .. " 0AA0=10,00,00" }  -- the units that join: one kind, or up to three
S.recruits = { go = 0x0521, poke = STORY .. " 0AA0=10,12,0E" }
S.unit_stats = { go = 0x0529, poke = "0930=05 08F8=05,2A 45=05,3D" }
S.unit_stats_move = then_play(S.unit_stats, { 0x052A, 40, "down" })  -- the cursor on the movement type, then on an attack
S.unit_stats_attack = then_play(S.unit_stats, { 0x052A, 40, "down" }, { 0x052A, 40, "down" })

-- story texts; tools/debug/view.py story shows all of them
for i = 0, 4 do S["chapter" .. i] = { go = 0x0A01, poke = string.format("08EA=%02X 45=05,36%s", i, NAME) } end
for i = 0, 32 do
  S[string.format("scenario%02d", i)] = { go = 0x0A01, poke = string.format("08EA=%02X 45=05,36%s", 0x80 | i, NAME) }
end

-- every map: title card, info screen, battle map (32 is the last of the story, 36 the rules lesson)
for i = 0, 36 do
  local poke = STORY .. string.format(" 0ADD=%02X", i)
  S[string.format("map_card%02d", i)] = { go = 0x0511, poke = poke .. " 45=06,04" }
  S[string.format("map_info%02d", i)] = { go = 0x0550, poke = poke }
  S[string.format("battle_map%02d", i)] = { go = 0x0604, poke = poke }
end

-- a story map played again: the info screen lists the units that joined you there ($2470, 4 bytes a map)
S.map_info_gained = { go = 0x063E, poke = STORY .. " 0ADD=03 0AA3=01,01,01,01 247C=05,14,3D,00" }

-- first battle map: menus and results
S.map_ready = then_play(S.battle_map00, { 0x060C, 60, "a" })
local function menu(moves, ...)  -- one of the six commands, reached by the moves
  local steps = { { 0x0605, 30, "x" } }
  for k in moves:gmatch("%a+") do steps[#steps + 1] = { 0x0621, 20, k } end
  steps[#steps + 1] = { 0x0621, 20, "a" }
  for _, x in ipairs({ ... }) do steps[#steps + 1] = x end
  return then_play(S.map_ready, table.unpack(steps))
end
S.map_menu = then_play(S.map_ready, { 0x0605, 30, "x" })
S.map_summon = menu("")
S.map_summon_stats = menu("", { 0x0627, 60, "select" })
S.map_summon_place = menu("", { 0x0627, 60, "a" })
S.map_summoned = menu("", { 0x0627, 60, "a" }, { 0, 60, "a" })
S.map_units_status = menu("", { 0x0627, 60, "a" }, { 0, 60, "a" }, { 0x0605, 60, "x" }, { 0x0621, 20, "down" }, { 0x0621, 20, "0E3B=02" },
  { 0x0621, 20, "a" })  -- the unit is asleep: the list's last column
S.map_supply = menu("right")
S.map_info_menu = menu("right right")
S.map_units = menu("down")
S.map_units_filled = menu("", { 0x0627, 60, "a" }, { 0, 60, "a" }, { 0x0605, 60, "x" }, { 0x0621, 20, "down" }, { 0x0621, 20, "a" })
S.map_end = menu("down right right")
S.map_save = menu("down right")
-- the second day, with the unit summoned on the first: its move range, then its command list
S.map_day2 = then_play(S.map_summoned, { 0x0605, 40, "x" }, { 0x0621, 20, "down" }, { 0x0621, 20, "right" }, { 0x0621, 20, "right" },
  { 0x0621, 20, "a" }, { 0x0631, 40, "a" }, { 0x060C, 60, "a", 0x7E0ADE, 2 })
S.map_marks = then_play(S.map_day2, { 0x0605, 40, "0E3B=01 0E61=03 0E63=02" }, { 0x0605, 40, "x" }, { 0x0621, 20, "down" }, { 0x0621, 20, "a" },
  { 0, 90, "b" }, { 0x0605, 90, "r" })  -- charmed, stone, asleep: the map is drawn again after the unit list
S.map_unit = then_play(S.map_day2, { 0x0605, 40, "r" }, { 0x0605, 40, "a" })
S.map_unit_commands = then_play(S.map_unit, { 0x0608, 60, "a" })
S.win = then_play(S.map_ready, { 0x0605, 30, "0997=02 44=5A" })
S.lose = then_play(S.map_ready, { 0x0605, 30, "0997=01 44=5A" })
S.game_over = { go = 0x0534 }
S.win_gaiden = then_play({ go = 0x0604, poke = STORY .. " 0A82=01" }, { 0x060C, 60, "a" }, { 0x0605, 30, "0997=02 44=5A" })
S.draw = then_play({ go = 0x0604, poke = STORY .. " 0A82=02" }, { 0x060C, 60, "a" }, { 0x0605, 30, "0997=03 44=5A" })
S.all_clear = { go = 0x055A, poke = STORY }  -- CONGRATULATIONS, after the last map of the other two modes
S.demo_battle = { go = 0x0604, poke = STORY .. " 0ADD=0B 0A82=01 0AEB=03,03 0AE2=01 098F=50,46" }  -- the title's demo: both sides computer
S.computers = { go = 0x0604, poke = STORY .. " 0A82=01 0AEB=01,01 0AE2=01" }  -- a whole battle between computers
S.pads_battle = then_play(S.computers, { 0x0400, 0, "0AEB=00,00" })  -- its first attack, both sides taken over by pads
-- two pads: the first side ends its turn, the second one summons
S.pads = then_play({ go = 0x0604, poke = STORY .. " 0A82=02 0AEB=00,00" }, { 0x060C, 60, "a" }, { 0x0605, 40, "x" }, { 0x0621, 20, "down" },
  { 0x0621, 20, "right" }, { 0x0621, 20, "right" }, { 0x0621, 20, "a" }, { 0x0631, 40, "a" }, { 0x060C, 60, "a", 0x7E0AF9, 1 },
  { 0x0605, 40, "x" })
S.pads_summoned = then_play(S.pads, { 0x0621, 40, "a" }, { 0x0627, 60, "a" }, { 0, 60, "a" })
-- the demo's first capture with every unit on the map ($0D25) of one kind: the ten capture animations of the table at $82:FCD3
for name, id in pairs({ soldier = 0x01, warrior = 0x02, mermaid = 0x18, elf = 0x15, orc = 0x22, corps = 0x0E, birdman = 0x26,
  fishman = 0x2E, ghost = 0x33, skeleton = 0x34 }) do
  S["capture_" .. name] = then_play(S.demo_battle, { 0x0660, 0, "0D25=" .. string.format("%02X,", id):rep(80) })
end
S.tutorial = then_play(S.map_ready, { 0x0605, 30, "4A=99 08EB=00 08F6=06,05" })  -- view.py tutorial shows all 26

-- ending
S.ending = then_play({ go = 0x0604, poke = STORY .. " 0ADD=20" }, { 0x060C, 60, "a" }, { 0x0605, 30, "0997=02 44=5A" })
S.ending_text = { go = 0x0B00, poke = NAME:sub(2) }
S.staff_roll = { go = 0x0B00, steps = { { 0x0B0E, 400, "20=01,00 44=0F" }, { 0x0B15, 5, "44=16" } } }  -- $20: frames left to wait
-- the last pages: jump there from the roll's first page, so everything the roll loads is in place
S.the_end = then_play(S.staff_roll, { 0x0B1D, 20, "0A86=03 20=01,00 44=1E" })
S.the_end_board1 = then_play(S.staff_roll, { 0x0B1D, 20, "0A86=43 0A87=63,00 20=01,00 44=1E" })
S.the_end_board2 = then_play(S.staff_roll, { 0x0B1D, 20, "0A86=83 0A87=63,00 20=01,00 44=1E" })

return S
