-- log the XA player state block (0x8005AD2C +0x1C..+0x30) from its per-frame update, and play starts
local p = { { frame = 2, bp = 0x800186e4, max = 900, memat = 0x8005AD48, memlen = 24 },
            { frame = 2, bp = 0x800184b0, max = 20 } }
for i = 1, 30 do p[#p + 1] = { frame = 60 * i, press = (i % 2 == 0) and "CIRCLE" or "SQUARE" } end
p[#p + 1] = { frame = 1000, quit = true }
return p
