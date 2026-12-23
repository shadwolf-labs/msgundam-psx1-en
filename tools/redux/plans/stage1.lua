-- From captures/boot1/menu.sstate (Stage 1 movie playing): shots every 2 s; tap CROSS now and then.
local p = {}
for f = 60, 7200, 120 do p[#p + 1] = { frame = f, shot = string.format("s%05d", f) } end
for f = 2400, 7200, 600 do p[#p + 1] = { frame = f + 30, press = "CROSS" } end
p[#p + 1] = { frame = 7210, state = "stage1" }
p[#p + 1] = { frame = 7212, quit = true }
return p
