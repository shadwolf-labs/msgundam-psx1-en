# Mobile Suit Gundam PSX translation - project guide

English fan translation of the Japanese PlayStation game *Kidou Senshi Gundam* ("Mobile Suit Gundam", Bandai 1995;
serial to read from the disc): a first-person Gundam action game retelling the TV series in stages (S01-S13), with voiced CG
movies between stages. Translation only, not a port: it stays a PlayStation game, released as an xdelta patch.
Done the same way as the finished PSX translations in `D:\Claude` (text: `Yamato PSX` Iscandar / Saraba; voice
and movie subtitles: `Macross Plus PSX`, `Macross VFX2`, `Yamato PSX\Game 3`) and the newest,
`..\..\Patlabor PSX` (Downloads\claude). Do NOT modify those projects; copy what we need.
**Same series as `..\Mobile Suit Gundam 2.0`** (the 1996 follow-up, done right after this one): build the movie-
subtitle and picture tools here so that project can copy them.

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons.
- When they must do something: one step at a time, wait for them to confirm.
- Never claim something works without proof (screenshots, test runs, memory checks); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing), and before downloading or
  installing new programs. Exception: once a new test disc is confirmed good, the older one it replaces may go.

## Ground rules
- Never modify, move or rename the original .bin/.cue. Every test disc is a new copy (test_*/ folders).
- Only translation-related changes to the game.
- Must work on a real PlayStation and at different CD speeds: no emulator-only tricks; respect timing and memory.
  Check every new drawing hook in DuckStation as well as PCSX-Redux.
- Names: the official English names of the original Mobile Suit Gundam (Amuro Ray, Char Aznable, Bright Noa,
  Sayla Mass, Fraw Bow, Kai Shiden, Hayato Kobayashi, Ryu Jose, Mirai Yashima, Lalah Sune, Ramba Ral, Garma /
  Gihren / Dozle / Kycilia / Degwin Zabi; Earth Federation, Principality of Zeon, White Base, Jaburo, Side 3;
  RX-78-2 Gundam, Guncannon, Guntank, Zaku II, Gouf, Dom, Gelgoog, Zeong ...). Wording (user, 2026-12-22): the official English names as in Bandai's 2001 English release.
  One name per thing everywhere, in
  docs/GLOSSARY.md; ask the user before settling an unclear one. Keep every Gundam project's glossary the same.
- Subtitle all voiced speech that has no on-screen text (movies, voices), not songs; no theme-song title card.
  Don't move subtitles; black box behind ours if they overlap the game's text. Staff credits burned into movies:
  English on a black box. Subtitles inside the TV-safe area.
- "Translation by shadwolf-labs" on the title screen (keep the logo art). Reviews: at most two scenes per viewing,
  a group's pending fixes reviewed together, jumps/states per scene, cutscenes first, feedback in REVIEW_LOG.md.
- Spoken audio (user's rule): whenever what is said is in any doubt, run several Whisper models on it, one after
  another, including anime-trained ones (litagin/anime-whisper), and take the consensus. Never run more than ONE
  Whisper model for this project at a time. Other projects may each be running one too: before starting a model,
  count the Whisper jobs already running on the PC (e.g. PowerShell
  `Get-CimInstance Win32_Process | ? CommandLine -match 'whisper'`); if 2 or more are running, wait until one
  ends. Never more than 2 at once on the PC - more slows the whole machine to a crawl.
- Git: NOT used until the translation is finished; then init, commit and push as shadwolf-labs,
  344594856+shadwolf-labs@users.noreply.github.com. Never commit game data or anything extracted.
- C: is nearly full: keep big temporary files off it (or delete our own when done).
- Whole script in script/MSGundam_script.xlsx (Japanese, English, where used) - not in git (game text).
- Release: xdelta patch(es) against the Redump image (data track; audio tracks unchanged), public repo https://github.com/shadwolf-labs/msgundam-psx1-en (created by the user), README with title-screen screenshots, v1.0 - only when the user says the game is done.
- Release README (user's rule): never state that the game wasn't played to the end, or that anything wasn't
  reviewed, tested or seen. Say nothing about how much was played or reviewed.

## Every task
- At the end of every task, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: don't stop to ask. Take the option most consistent with docs/PLAN.md and the user's
  decisions (earlier projects' carry over unless they say otherwise), log it in docs/DECISIONS.md with how to
  reverse it, note anything only the user can decide in docs/progress.md, and move on.

## Folder layout (create it like ..\..\Patlabor PSX)
- `NOTES.md` technical findings. Read first. `docs/PLAN.md` phases + decisions; `docs/progress.md`;
  `docs/DECISIONS.md`; `docs/GLOSSARY.md`; `docs/translation_brief.md`; `REVIEW_LOG.md`.
- `tools/` our tools (Python 3 + Lua), copied from earlier projects and adapted. `tools/paths.py`: emulators etc.
  (shared from D:\Claude\Space Griffon\tools\ext) and the disc. `tools/redux.py` + `tools/redux/` scripted
  PCSX-Redux runs; `tools/ds_run.ps1` DuckStation runs. STR movie subtitles: copy the method of
  D:\Claude\Macross Plus PSX / Macross VFX2 / Yamato PSX\Game 3 (tools/moviesubs.py there).
  `tools/survey/` = the scripts used for the first survey (see NOTES.md).
- Not in git: `work/disc` (all disc files), `work/audio`, `captures/`, test discs.
- Run Python as `python -X utf8 -I tools/X.py`; tools that use Pillow run without -I. Redux needs `--bios us`.
