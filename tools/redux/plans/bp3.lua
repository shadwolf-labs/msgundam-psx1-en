local p = { { frame = 2, bp = tonumber(os.getenv("YM_ADDR")), max = 60 } }
for i = 0, 3 do p[#p + 1] = { frame = 10 + i * 100, press = "CIRCLE" }; p[#p + 1] = { frame = 60 + i * 100, shot = "s"..i } end
p[#p + 1] = { frame = 420, quit = true }
return p
