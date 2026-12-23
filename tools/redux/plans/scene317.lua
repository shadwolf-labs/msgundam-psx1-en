-- from captures/nav2/end.sstate (laptop hub after the opening): route into scenario 317, then CIRCLE through it
local keys = {"DOWN","CIRCLE","WAIT","CIRCLE","WAIT","DOWN","CIRCLE","WAIT","CIRCLE","WAIT","RIGHT","CIRCLE","WAIT","CIRCLE","WAIT"}
local p, f = {}, 60
for i, k in ipairs(keys) do if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end; f = f + 120 end
p[#p + 1] = { frame = f - 30, state = "scene" }
local n = tonumber(os.getenv("YM_N") or "16")
for i = 1, n do p[#p + 1] = { frame = f + 50, shot = string.format("m%02d", i) }; p[#p + 1] = { frame = f + 60, press = "CIRCLE" }; f = f + 90 end
p[#p + 1] = { frame = f, quit = true }
return p
