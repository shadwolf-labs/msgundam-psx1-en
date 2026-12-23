-- log writes to the CD command register while playing (find the XA voice player)
local p = { { frame = 2, bp = 0x1F801801, kind = "Write", width = 1, max = 60 } }
for i = 1, 30 do p[#p + 1] = { frame = 60 * i, press = (i % 2 == 0) and "CIRCLE" or "SQUARE" } end
p[#p + 1] = { frame = 1900, quit = true }
return p
