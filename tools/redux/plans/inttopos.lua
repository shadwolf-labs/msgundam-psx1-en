local p = { { frame = 2, bp = 0x80037548, max = 30 }, { frame = 2, bp = 0x80039f58, max = 30 } }
for i = 1, 30 do p[#p + 1] = { frame = 60 * i, press = (i % 2 == 0) and "CIRCLE" or "SQUARE" } end
p[#p + 1] = { frame = 1900, quit = true }
return p
