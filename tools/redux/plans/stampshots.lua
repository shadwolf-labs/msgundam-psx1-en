-- From a stage state (YM_LOAD): shots every 15 frames for YM_LEN frames (default 900).
local p = {}
local n = tonumber(os.getenv("YM_LEN") or "900")
for f = 15, n, 15 do p[#p + 1] = { frame = f, shot = string.format("s%04d", f) } end
p[#p + 1] = { frame = n + 1, quit = true }
return p
