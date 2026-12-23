-- Power-on (or the title state, YM_OFS=75) -> New Game -> laptop -> scenario 317, then CIRCLE through it.
-- Times are seconds after power-on (the key timing of captures/nav1-3). State "title" at 75 s, "s317" at 205 s.
local ofs = tonumber(os.getenv("YM_OFS") or "0")
local keys = { {76,"START"}, {82,"CIRCLE"}, {91,"CIRCLE"},
  {142,"CIRCLE"}, {148,"CIRCLE"}, {154,"CIRCLE"}, {160,"CIRCLE"}, {166,"CIRCLE"}, {172,"CIRCLE"}, {178,"CIRCLE"}, {184,"CIRCLE"},
  {197,"DOWN"}, {199,"CIRCLE"}, {203,"CIRCLE"} }
local ls = tonumber(os.getenv("YM_LS") or "0")   -- shift (s) for the laptop keys (>= 197 s) and the state
for _, k in ipairs(keys) do if k[1] >= 197 then k[1] = k[1] + ls end end
local p = {}
if ofs == 0 then p[#p + 1] = { frame = 75 * 60, state = "title" } end
for _, k in ipairs(keys) do p[#p + 1] = { frame = (k[1] - ofs) * 60, press = k[2] } end
local f = (205 + ls - ofs) * 60
p[#p + 1] = { frame = f, state = "s317", shot = "s317" }
if os.getenv("YM_EVERY") then for t = 4560, f, 60 do p[#p + 1] = { frame = t, shot = string.format("e%05d", t) } end end
local n = tonumber(os.getenv("YM_N") or "0")
for i = 1, n do p[#p + 1] = { frame = f + 100, shot = string.format("m%02d", i) }; p[#p + 1] = { frame = f + 110, press = "CIRCLE" }; f = f + 140 end
if os.getenv("YM_DUMP") then p[#p + 1] = { frame = f + 5, dump = "end" } end
if os.getenv("YM_PAT") then p[#p + 1] = { frame = 4500, load = "captures/pat320k.bin", addr = 0x80158800 }; p[#p + 1] = { frame = 4501, load = "captures/pat28k.bin", addr = 0x800b0400 } end
if os.getenv("YM_DUMPEND") then p[#p + 1] = { frame = f + 6, dump = "end" } end
if os.getenv("YM_ENDSTATE") then p[#p + 1] = { frame = f + 8, state = "endstate" } end
p[#p + 1] = { frame = f + 10, quit = true }
return p
