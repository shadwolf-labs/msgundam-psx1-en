-- First look: boot, let the attract/opening play, then START through the title into the menus.
local p = {}
for f = 120, 4200, 120 do p[#p + 1] = { frame = f, shot = string.format("a%05d", f) } end
local t = 4300
for i, b in ipairs({ "START", "START", "CROSS", "CROSS", "CROSS", "CROSS" }) do
  p[#p + 1] = { frame = t, press = b }
  for k = 1, 4 do p[#p + 1] = { frame = t + 60 * k, shot = string.format("b%d_%d", i, k) } end
  t = t + 300
end
p[#p + 1] = { frame = t, state = "menu" }
p[#p + 1] = { frame = t + 2, quit = true }
return p
