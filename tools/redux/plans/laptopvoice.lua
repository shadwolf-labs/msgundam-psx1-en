-- Power-on -> New Game -> laptop, no more keys: log the XA player state each half second and take shots.
local last = tonumber(os.getenv("YM_END") or "130")
local p = {}
for _, k in ipairs({ {76,"START"}, {82,"CIRCLE"}, {91,"CIRCLE"} }) do p[#p + 1] = { frame = k[1] * 60, press = k[2] } end
for f = 90 * 60, last * 60, 30 do
  p[#p + 1] = { frame = f, peek = 0x8005AD48, len = 20 }
  if f % 120 == 0 then p[#p + 1] = { frame = f + 1, shot = string.format("t%03d", math.floor(f / 60)) } end
end
p[#p + 1] = { frame = last * 60 + 1, quit = true }
return p
