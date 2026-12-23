-- Power-on -> main menu -> Continue -> Load: shots of the memory-card messages.
local p = {}
p[#p + 1] = { frame = 76 * 60, press = "START" }
p[#p + 1] = { frame = 81 * 60, press = "DOWN" }
p[#p + 1] = { frame = 82 * 60, press = "CIRCLE" }
p[#p + 1] = { frame = 84 * 60, press = "DOWN" }
p[#p + 1] = { frame = 85 * 60, press = "CIRCLE" }
for t = 86, 104 do p[#p + 1] = { frame = t * 60, shot = string.format("c%03d", t) } end
p[#p + 1] = { frame = 93 * 60 + 30, press = "CIRCLE" }
p[#p + 1] = { frame = 99 * 60 + 30, press = "CIRCLE" }
p[#p + 1] = { frame = 105 * 60, quit = true }
return p
