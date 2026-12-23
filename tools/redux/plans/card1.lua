-- From captures/boot1/menu.sstate: memory + VRAM dumps while the stage 1 title card (始動) is on screen.
return {
  { frame = 3700, state = "precard" },
  { frame = 3800, shot = "c3800" }, { frame = 3800, dump = "c3800" },
  { frame = 4000, shot = "c4000" }, { frame = 4000, dump = "c4000" },
  { frame = 4002, quit = true },
}
