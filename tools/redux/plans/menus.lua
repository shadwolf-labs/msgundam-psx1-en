-- Title -> MAIN MENU item YM_ITEM (0 New Game .. 4 Special) -> then a key pattern; shots + XA state.
local item = tonumber(os.getenv("YM_ITEM") or "2")
local p = { { frame = 76 * 60, press = "START" } }
local t = tonumber(os.getenv("YM_T") or "80")
for i = 1, item do p[#p + 1] = { frame = t * 60, press = "DOWN" }; t = t + 1 end
p[#p + 1] = { frame = t * 60, press = "CIRCLE" }; t = t + 4
local pat = { "CIRCLE", "DOWN", "CIRCLE", "CROSS", "DOWN", "CIRCLE", "RIGHT", "CIRCLE", "CROSS", "DOWN", "DOWN", "CIRCLE", "CROSS", "CROSS" }
for _, k in ipairs(pat) do
  for s = 0, 5 do p[#p + 1] = { frame = (t + s) * 60, shot = string.format("t%04d", t + s) }; p[#p + 1] = { frame = (t + s) * 60 + 30, peek = 0x8005AD48, len = 20 } end
  t = t + 6
  p[#p + 1] = { frame = t * 60 - 10, press = k }
end
p[#p + 1] = { frame = t * 60 + 1, quit = true }
return p
