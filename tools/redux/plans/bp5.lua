-- from captures/nav2/end.sstate: the nav3 key route into scenario 317, logging Krom2RawAdd and LoadImage calls
local p = { { frame = 2, bp = 0x800cdf24, kind = "Read", max = 12 }, { frame = 2, bp = 0x801275e0, kind = "Read", max = 12 } }
local keys = {"DOWN","CIRCLE","WAIT","CIRCLE","WAIT","DOWN","CIRCLE","WAIT","CIRCLE","WAIT","RIGHT","CIRCLE","WAIT","CIRCLE","WAIT","CIRCLE"}
local f = 60
for i, k in ipairs(keys) do if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end; f = f + 120 end
p[#p + 1] = { frame = f, shot = "end", state = "end" }
p[#p + 1] = { frame = f + 1, quit = true }
return p
