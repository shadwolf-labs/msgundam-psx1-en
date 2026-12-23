-- From power-on: title -> START -> new game -> ALLDEMO + STG01 movies (subtitles, title card) -> stage 1.
-- YM_SHOT (frames between shots, default 60). Same key presses as boot1.lua.
local step = tonumber(os.getenv("YM_SHOT") or "60")
local p = {}
local t = 4300
for i, b in ipairs({ "START", "START", "CROSS", "CROSS", "CROSS", "CROSS" }) do
  p[#p + 1] = { frame = t, press = b }
  t = t + 300
end
local last = tonumber(os.getenv("YM_END") or "10600")
for f = tonumber(os.getenv("YM_FROM") or "5000"), last, step do p[#p + 1] = { frame = f, shot = string.format("m%05d", f) } end
p[#p + 1] = { frame = 7000, dump = "mid" }
p[#p + 1] = { frame = last + 2, quit = true }
return p
