-- From a state: log the glyph upload rect and the line-draw entry while pressing CIRCLE a few times.
local p = {
  { frame = 2, bp = 0x800778a8, max = 40, a0bytes = 8 },
  { frame = 2, bp = 0x80077838, max = 20, a0bytes = 32, reg = "s1" },
}
for i = 0, 2 do p[#p + 1] = { frame = 10 + i * 120, press = "CIRCLE" } end
p[#p + 1] = { frame = 400, quit = true }
return p
