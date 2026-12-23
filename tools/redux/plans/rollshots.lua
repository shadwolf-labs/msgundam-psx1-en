-- PAT_MOVIETEST=4 disc: staff roll at boot; a shot every 40 frames (box edges check).
local p = {}
for f = 2400, 9900, 40 do p[#p + 1] = { frame = f, shot = string.format("r%05d", f) } end
p[#p + 1] = { frame = 9905, quit = true }
return p
