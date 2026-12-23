-- play a stage from a state: mash buttons, shots every 30 frames, log voice plays (needs -debugger)
local n = tonumber(os.getenv("YM_LEN") or "3000")
local p = { { frame = 2, bp = 0x800184b0, max = 400 } }
local keys = { "SQUARE", "CIRCLE", "CROSS", "SQUARE", "TRIANGLE", "CIRCLE" }
for i = 1, math.floor(n / 40) do p[#p + 1] = { frame = 40 * i, press = keys[(i % #keys) + 1] } end
for f = 30, n, 30 do p[#p + 1] = { frame = f, shot = string.format("p%05d", f) } end
p[#p + 1] = { frame = n + 2, state = "after" }
p[#p + 1] = { frame = n + 4, quit = true }
return p
