-- Stage select test: BOOT.EXE loads SELECT.EXE when its pad word (0x800C99BC) is 0x8109 = SELECT+START+L2+SQUARE.
-- Hold SELECT, L2, SQUARE on the title screen, then press START and keep holding all four.
local p = {}
for _, b in ipairs({ "L2", "SQUARE", "SELECT" }) do p[#p + 1] = { frame = 4400, press = b, hold = 2600 } end
p[#p + 1] = { frame = 4500, press = "START", hold = 2500 }
for f = 4600, 7000, 200 do p[#p + 1] = { frame = f, shot = "sel" .. f } end
p[#p + 1] = { frame = 7002, quit = true }
return p
