-- From power-on: screenshots every YM_SHOT frames from YM_FROM to YM_END.
local step = tonumber(os.getenv("YM_SHOT") or "1")
local first = tonumber(os.getenv("YM_FROM") or "0")
local last = tonumber(os.getenv("YM_END") or "3600")
local p = {}
for f = first, last, step do p[#p + 1] = { frame = f, shot = string.format("m%05d", f) } end
p[#p + 1] = { frame = last + 2, quit = true }
return p
