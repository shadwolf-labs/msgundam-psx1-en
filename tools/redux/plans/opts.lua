-- Options from power-on. YM_SEL=rank: SCORE RANKING; YM_SEL=msv: MS VIEWER (paging right); select key YM_KEY (CIRCLE).
local sel = os.getenv("YM_SEL") or "rank"
local key = os.getenv("YM_KEY") or "CIRCLE"
local p = { { frame = 4300, press = "DOWN" }, { frame = 4400, press = "START" } }
local t = 4750
local moves = sel == "rank" and { "UP" } or { "DOWN", "DOWN", "DOWN", "DOWN", "DOWN", "DOWN" }
for _, m in ipairs(moves) do p[#p + 1] = { frame = t, press = m }; t = t + 60 end
p[#p + 1] = { frame = t + 20, shot = "menu" }
p[#p + 1] = { frame = t + 40, press = key }
t = t + 300
for i = 1, 10 do
  p[#p + 1] = { frame = t, shot = string.format("%s%02d", sel, i) }
  p[#p + 1] = { frame = t + 10, press = (sel == "rank") and "DOWN" or "RIGHT" }
  t = t + 180
end
p[#p + 1] = { frame = t, quit = true }
return p
