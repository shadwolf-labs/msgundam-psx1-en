-- From captures/stage1/stage1.sstate (in stage 1): RAM dumps now and later, to map unused memory in the stage.
return {
  { frame = 10, dump = "st10" }, { frame = 1800, press = "CROSS" }, { frame = 3600, dump = "st3600" },
  { frame = 3602, quit = true },
}
