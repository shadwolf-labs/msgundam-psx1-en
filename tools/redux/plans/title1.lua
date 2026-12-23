-- Title program states: RAM dumps in the 3D intro, on the title menu, and in OPTIONS (to find a state variable).
return {
  { frame = 3000, dump = "intro1" }, { frame = 3600, dump = "intro2" }, { frame = 3600, shot = "intro2" },
  { frame = 4250, dump = "menu1" }, { frame = 4250, shot = "menu1" }, { frame = 4280, dump = "menu2" },
  { frame = 4300, press = "DOWN" }, { frame = 4360, dump = "menu3" }, { frame = 4360, shot = "menu3" },
  { frame = 4400, press = "START" }, { frame = 4520, dump = "opt1" }, { frame = 4520, shot = "opt1" },
  { frame = 4600, press = "DOWN" }, { frame = 4660, shot = "opt2" }, { frame = 4700, press = "DOWN" }, { frame = 4760, shot = "opt3" },
  { frame = 4800, press = "DOWN" }, { frame = 4860, shot = "opt4" }, { frame = 4900, press = "DOWN" }, { frame = 4960, shot = "opt5" },
  { frame = 4962, quit = true },
}
