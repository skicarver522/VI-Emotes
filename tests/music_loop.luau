-- Run from the repository root: lune run tests/music_loop.luau
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local source = fs.readFile("scripts/vi_emotes.luau")
local first = assert(string.find(source, "local function music_start", 1, true))
local last = assert(string.find(source, "local function music_tick", first, true))
local message
local env = {music={}, settings={music=true,music_volume=1}, pose={music_ready=true},
    ui={}, MUSIC_GAIN=.55, TAG="", music_stop=function() end,
    vise={events={emit=function(_, value) message=value end},log=function()end}}
local start = luau.load(string.sub(source, first, last-1).."\nreturn music_start",
    {environment=env,injectGlobals=true,debugName="music-loop-regression"})()
start({kind="rdr",id="fn_example",loop=true,loop_wav="example/loop.wav"},0,0,0)
assert(message.loop_flag=="1" and message.gapless=="1")
print("imported looping music requests gapless infinite playback: PASS")
start({kind="rdr",id="floss",loop=true,loop_wav="floss/loop.wav"},0,0,0)
assert(message.loop_flag=="1" and message.gapless=="0")
print("original music retains its previous loop boundaries: PASS")
start({kind="rdr",id="fn_gesture",loop=false,loop_wav="gesture/loop.wav"},0,0,0)
assert(message.loop_flag=="0")
print("one-shot gestures remain one-shot: PASS")
