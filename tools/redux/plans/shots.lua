-- From power-on, no keys: screenshots every YM_SHOT frames (default 60) until YM_END (default 3600).
local step = tonumber(os.getenv("YM_SHOT") or "60")
local last = tonumber(os.getenv("YM_END") or "3600")
local p = {}
for f = step, last, step do p[#p + 1] = { frame = f, shot = string.format("m%05d", f) } end
p[#p + 1] = { frame = last + 2, quit = true }
return p
