-- voice subtitle engine test on the original-disc stage 0 state: inject hook + table copy with our block
local d = "captures/vs1in/"
local p = os.getenv("YM_NOLOAD") and {} or {
  { frame = 2, load = d .. "tab.bin", addr = 0x80160000 },
  { frame = 2, load = d .. "hook.bin", addr = 0x80044888 },
  { frame = 2, load = d .. "ptr.bin", addr = 0x8005AD38 },
  { frame = 3, load = d .. "jmp.bin", addr = 0x80042588 },
}
for i = 1, 12 do p[#p + 1] = { frame = 60 * i, press = (i % 2 == 0) and "CIRCLE" or "SQUARE" } end
for f = 150, 420, 15 do p[#p + 1] = { frame = f, shot = string.format("f%03d", f) } end
p[#p + 1] = { frame = 425, quit = true }
return p
