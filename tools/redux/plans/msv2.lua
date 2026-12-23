-- MS VIEWER: open the first model and a later one.
local p = { { frame = 4300, press = "DOWN" }, { frame = 4400, press = "START" } }
local t = 4750
for i = 1, 6 do p[#p + 1] = { frame = t, press = "DOWN" }; t = t + 60 end
p[#p + 1] = { frame = t + 40, press = "CIRCLE" }
t = t + 300
p[#p + 1] = { frame = t, press = "CIRCLE" }
for i = 1, 6 do p[#p + 1] = { frame = t + 120 * i, shot = string.format("view%02d", i) } end
t = t + 800
p[#p + 1] = { frame = t, press = "TRIANGLE" }; p[#p + 1] = { frame = t + 120, shot = "back" }
p[#p + 1] = { frame = t + 160, press = "DOWN" }; p[#p + 1] = { frame = t + 220, press = "DOWN" }
p[#p + 1] = { frame = t + 280, press = "CIRCLE" }
for i = 1, 4 do p[#p + 1] = { frame = t + 280 + 120 * i, shot = string.format("view2_%02d", i) } end
p[#p + 1] = { frame = t + 800, quit = true }
return p
