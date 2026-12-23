-- SELECT.EXE (test boot): dump at the menu, then scroll down through all stages with screenshots.
local p = { { frame = 2000, dump = "sel" }, { frame = 2000, shot = "s00" } }
for i = 1, 12 do
  p[#p + 1] = { frame = 2000 + 40 * i, press = "DOWN" }
  p[#p + 1] = { frame = 2020 + 40 * i, shot = string.format("s%02d", i) }
end
p[#p + 1] = { frame = 2600, dump = "sel2" }
p[#p + 1] = { frame = 2602, quit = true }
return p
