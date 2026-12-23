-- Power-on -> New Game -> laptop, no more keys: a shot every half second while the laptop voice prologue plays.
local p = {}
for _, k in ipairs({ {76,"START"}, {82,"CIRCLE"}, {91,"CIRCLE"} }) do p[#p + 1] = { frame = k[1] * 60, press = k[2] } end
for f = 98 * 60, 136 * 60, 30 do p[#p + 1] = { frame = f, shot = string.format("t%05d", f) } end
p[#p + 1] = { frame = 136 * 60 + 1, quit = true }
return p
