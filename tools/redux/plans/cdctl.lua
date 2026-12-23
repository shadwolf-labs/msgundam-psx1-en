-- log CdControl(com, param) calls while playing in a stage (com in a0, param bytes at a1)
local p = { { frame = 2, bp = 0x80035078, max = 60, a0bytes = 4, reg = "a1" } }
for i = 1, 30 do p[#p + 1] = { frame = 60 * i, press = (i % 2 == 0) and "CIRCLE" or "SQUARE" } end
p[#p + 1] = { frame = 1900, quit = true }
return p
