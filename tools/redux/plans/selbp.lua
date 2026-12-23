-- SELECT: who writes the stage-name source quad (u at 0x8008aed8, x at 0x8008aed4) - scroll down once
return {
  { frame = 1940, bp = 0x8008aed8, kind = "Write", width = 1, max = 6 },
  { frame = 1940, bp = 0x8008aed4, kind = "Write", width = 2, max = 6 },
  { frame = 1960, press = "DOWN" }, { frame = 2000, press = "DOWN" }, { frame = 2040, press = "DOWN" },
  { frame = 2090, quit = true },
}
