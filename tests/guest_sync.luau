-- Run from the repository root: lune run tests/guest_sync.luau
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local source = fs.readFile("scripts/vi_emotes.luau")
luau.compile(source)
local failures = 0
local function check(name, callback)
    local ok, err = pcall(callback)
    print(name .. ": " .. (if ok then "PASS" else "FAIL " .. tostring(err)))
    if not ok then failures += 1 end
end
local function section(first, last, result, env)
    local a = assert(string.find(source, first, 1, true))
    local b = assert(string.find(source, last, a + #first, true))
    return luau.load(string.sub(source, a, b - 1) .. "\nreturn " .. result,
        {environment=env, injectGlobals=true, debugName="guest-regression"})()
end
local function environment()
    return {guests={}, guest_list={"npc"}, sync_clock=10, RESCAN_INTERVAL=1,
        sync_emote={pose="new_clip", hash=7}, pose_usable=function() return true end,
        player_ped=function() return "player" end, exists=function() return true end,
        set_ik_enabled=function() end, clear_tasks=function() end, level_upright=function() end,
        flag=function() return false end, call=function() end, lock_guest_state=function() end,
        guest_broke_state=function() return false end, can_keep_guest=function() return true, false end,
        health=function() return 100 end, yield_tick=function() end, pose_stop=function() end,
        release_guest=function() end, start_scenario=function() return true end,
        start_on_guest=function() return true, true end}
end
check("old clip failure cannot cancel the replacement dance", function()
    local env = environment(); local stops = 0
    env.guests.npc = {posed=true, clip="new_clip"}; env.pose_stop=function() stops += 1 end
    local fallback = section("local function do_fallback", "local wheel_scroll", "do_fallback", env)
    fallback("npc", "old_clip", "lost")
    assert(stops == 0 and env.guests.npc.posed)
end)
check("a failed current pose starts a live fallback", function()
    local env = environment(); local stops, scenarios = 0, 0
    env.guests.npc = {posed=true, clip="new_clip", frozen=true}
    env.pose_stop=function() stops += 1 end
    env.start_scenario=function() scenarios += 1; return true end
    local fallback = section("local function do_fallback", "local wheel_scroll", "do_fallback", env)
    fallback("npc", "new_clip", "no_pass")
    assert(stops == 1 and scenarios == 1 and not env.guests.npc.posed and env.guests.npc.retry_pose)
    assert(not env.guests.npc.frozen)
end)
check("switching releases a previous physical freeze", function()
    local env = environment(); local unfreezes = 0
    env.guests.npc={posed=true, clip="old_clip", frozen=true}
    env.call=function(name, _, _, frozen) if name=="ENTITY::FREEZE_ENTITY_POSITION" and frozen==false then unfreezes += 1 end end
    local switch = section("local function switch_guests", "-- Jobs (worker tick", "switch_guests", env)
    switch(env.sync_emote)
    assert(env.guests.npc.clip == "new_clip" and not env.guests.npc.frozen and unfreezes == 1)
end)
check("maintenance never hard-freezes a custom dancer", function()
    local env = environment(); local freezes = 0
    env.call=function(name, _, _, frozen) if name=="ENTITY::FREEZE_ENTITY_POSITION" and frozen then freezes += 1 end end
    local maintain = section("local function maintain_one_guest", "local function watch_guests", "maintain_one_guest", env)
    local guest={posed=true, clip="new_clip", frozen=false, freeze_at=0}
    maintain("npc",guest,nil,nil,nil,10000,10000)
    assert(freezes == 0 and not guest.frozen)
end)
check("maintenance repairs a guest left on an older clip", function()
    local env = environment(); local starts = 0
    env.start_on_guest=function(_, emote) assert(emote.pose=="new_clip"); starts += 1; return true,true end
    local maintain = section("local function maintain_one_guest", "local function watch_guests", "maintain_one_guest", env)
    local guest={posed=true, clip="old_clip", frozen=false}
    maintain("npc",guest,nil,nil,nil,10000,10000)
    assert(starts == 1 and guest.clip == "new_clip")
end)
check("custom dancers keep base animation updates enabled", function()
    local env = environment(); local base = false
    env.call=function(name, _, _, enabled) if name=="PED::SET_PED_CAN_PLAY_AMBIENT_BASE_ANIMS" then base=enabled end end
    local lock = section("local function lock_guest_state", "local function start_on_guest", "lock_guest_state", env)
    lock("npc", true, true)
    assert(base)
end)
check("a stale fallback also receives the new selected dance", function()
    local env = environment(); local starts=0
    env.start_on_guest=function() starts+=1; return true,true end
    local maintain = section("local function maintain_one_guest", "local function watch_guests", "maintain_one_guest", env)
    local guest={posed=false, clip="old_clip", frozen=false, retry_pose=false}
    maintain("npc",guest,nil,nil,nil,10000,10000)
    assert(starts==1 and guest.clip=="new_clip" and guest.posed)
end)
check("off-screen distant fallback does not retry every tick", function()
    local env = environment(); local starts=0
    env.start_on_guest=function() starts+=1; return true,true end
    local maintain = section("local function maintain_one_guest", "local function watch_guests", "maintain_one_guest", env)
    local guest={posed=false, clip="new_clip", frozen=false, retry_pose=true, retry_at=0, d2=100*100}
    maintain("npc",guest,nil,nil,nil,500*500,525*525)
    assert(starts==0)
end)
assert(failures == 0, tostring(failures) .. " guest sync regressions")
