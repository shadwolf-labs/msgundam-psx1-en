-- boot: opening movie (MOV_P_OP) and title, shots every 45 frames from F2000
local p = {}
for f = 2000, 4600, 45 do p[#p + 1] = { frame = f, shot = string.format("o%05d", f) } end
p[#p + 1] = { frame = 4605, quit = true }
return p
