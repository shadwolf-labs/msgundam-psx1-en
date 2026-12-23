-- PAT_MOVIETEST=4 disc: staff roll plays at boot. Shots + frame number every 150 frames.
local p = {}
for f = 2100, 9900, 150 do
  p[#p + 1] = { frame = f, shot = string.format("r%05d", f) }
  p[#p + 1] = { frame = f, peek = 0x80094960, len = 4 }
end
p[#p + 1] = { frame = 9905, quit = true }
return p
