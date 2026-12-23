# Progress

## 2026-12-22 - survey (done from the Claude app, before Claude Code started)
- Finished: disc layout read, where the text / voices / movies are, effort estimated. Everything found is in
  NOTES.md; the survey scripts are in tools/survey/.
- Not done yet: Redump check, full text dump, anything in an emulator.
- Next step: the first milestone in docs/PLAN.md (start with "First steps" in CLAUDE_CODE_PROMPT.md).

## 2026-12-22 - Claude Code start: Redump check, movies, first look in the emulator
- Finished: disc verified against Redump (data track exact match, SLPS-00035). All files extracted to work/disc.
  Tools copied from Patlabor PSX (disc, paths [adapted], redux + plans, ds_run, moviesubs, subfont, build_disc,
  release, pics, cdsector, mipsasm ...) and asr.py from Evangelion 2 PSX; new tools/contact.py (screenshot sheets);
  timview.py now scans any disc file. Movie audio in work/audio/str; Whisper large-v2 + anime on all movies.
- Learned: ~70 spoken lines in 14 movies (prologue, 12 stage intros, ending); the rest is music. Ending credits are
  already English. Title/menu pictures are English. First Japanese on screen: the stage title card 始動.
- Didn't work: anime-whisper on whole movies (garbage) - needs per-line clips.
- Audio track SHA-1s (02-20) for the record: 6707ECA2 23D17D78 0BAB64E1 43D7FE37 60DFD694 F6CB9176 4F7F99A3 07FEE5D2
  B6AB21D2 BA3DA18A 2010EEFE 5B985D64 61D270D1 C4F7E608 E3C38810 B5E09C4B B3556476 307BA69C E066201E (first 8 hex).
- Next: (1) cut each line into a clip, run anime / kotoba / large-v3 one at a time, consensus transcript;
  (2) find the movie player and frame counter in the EXEs, first English subtitle on screen; (3) find where the
  stage title cards (始動 ...) come from and list them all; check SELECT/OPTIONS screens and SE/*.VB for voices.
- For the user: agree the phases in docs/PLAN.md; repo name (proposed msgundam-psx1-en).

## 2026-12-22 - movie subtitles, title cards, title credit (unattended)
Finished:
- All 61 voiced movie lines (script/movies.tsv) and the 11 stage title cards (script/titles.tsv) show in the
  game: white text on a black box, bottom centre; titles as one English word over the kanji. Checked in
  PCSX-Redux: prologue + Stage 1 (full route from power-on), Stages 2, 3, 5-10 (test boot straight into the
  stage); DuckStation: prologue + ACTIVATION card. The game goes on into each stage normally.
- Title cards now switch on exactly the frame the picture cuts to black (frame queue, see NOTES).
- "Translation by shadwolf-labs" painted into the title background under the copyright (tools/titlecredit.py);
  preview only so far (captures/title_credit_zoom2.png), not yet seen in the emulator.
- Stage sound banks: no speech (3 models agree) -> nothing to subtitle in the stages.
Learned: movies are 24-bit (GPU overlay impossible, paint into slices); the player decodes 1-2 frames ahead
(not fixed); DuckStation refuses "../" in .cue paths.
Didn't work: GPU-drawn overlay (garbage colours on 24-bit), a fixed 1-frame delay (sometimes early, sometimes late).
Later the same day: S11, S12 (STG12A + ESCAPE) and the ENDING (test: Stage 12 made to play it) checked in
Redux - all lines show. Title credit seen in Redux and DuckStation. Current test disc test_t4 (all of the
above) checked in DuckStation at normal and 4x CD speed (prologue, ACTIVATION, title). Older test discs deleted.
Note: in the ENDING our boxes briefly cover parts of the bottom staff-credit line (rule: don't move subtitles).
Next: script spreadsheet (script/MSGundam_script.xlsx), glossary, translation brief; re-hear ENDING line 1;
first review group for the user (prologue + Stage 1 movie, title screen) on test_t4.
For the user to decide: ENDING first line (unclear audio, guessed "Amuro! Respond! Are you all right?");
whether the ENDING subtitle boxes may briefly cover staff names (or move those few lines up); title card words (ACTIVATION, ARCHENEMY, MENACE, PURSUIT, STRUGGLE, ASSAULT, PURSUIT, TERROR, CONSPIRACY,
AWAKENING, ESCAPE).

## 2026-12-22 - stage select, script, glossary, release tool (unattended)
Finished:
- ENDING line 1 re-heard with 5 Whisper models (one at a time) on 4 versions of the clip: consensus
  応答しろ -> "Amuro! Respond! Are you all right?" (kept). User OK'd the ENDING credit overlap and the title words.
- Stage-select menu (SELECT.EXE) now shows the English stage names (tools/selectmenu.py); seen in Redux and
  DuckStation, scrolling through all 11.
- Checked OPTIONS, SCORE RANKING, MS VIEWER (list and model pages), SOUND TEST: already English, nothing to do.
  No other raw pictures in the programs (tools/rawimages.py).
- Test disc test_t5 = everything: checked from power-on in Redux (into Stage 1, playing) and DuckStation
  (title credit, prologue subtitles, ACTIVATION, Stage 1 cockpit). Older test discs deleted.
- script/MSGundam_script.xlsx (tools/export_script.py: Movies, Titles, Pictures sheets), docs/GLOSSARY.md
  (all names used), docs/translation_brief.md.
- tools/release.py adapted; trial patch built (0.2 MB) and checked against the Redump image (work/release/).
Didn't work: finding how a normal player opens the stage select (see NOTES) - not needed for the translation.
Next: user's review group 1 (REVIEW_LOG.md); fix their feedback; then the remaining stage movies in groups;
release when the user says.
For the user: review group 1; "Black Tri-Stars" here vs "Black Tri-Star" in the 2.0 glossary - which one?
(Bandai's 2001 dub says "Black Tri-Stars"; recommend that in both); xdelta3 not installed - a check with a
real patcher (e.g. Delta Patcher) before release would need the user's OK to download one.
- User (2026-12-22): 黒い三連星 = "Black Tri-Stars" (both glossaries; 2.0's progress.md notes its 2 script lines to
  change). Repo created: https://github.com/shadwolf-labs/msgundam-psx1-en (push only when the user says done).
- Delta Patcher check (tools/deltapatcher_test.ps1, D:\Claude\Delta Patcher): run minimised, window not found;
  to rerun with a visible window when the user isn't using the PC. test_t5's Track 01 = the release build (same MD5).

## 2026-12-22 - v1.0 released
- User: release as v1.0; "ANEW" (pause menu, the game's own English = start the stage again) left as is.
- Patch checked with the real Delta Patcher (D:\Claude\Delta Patcher): result MD5 a745b73f... = the English disc.
- Pushed to https://github.com/shadwolf-labs/msgundam-psx1-en, release v1.0 with
  Mobile.Suit.Gundam.Japan.Track.01.English.1.0.xdelta (downloaded copy identical).
- Cleaned up (user's request): captures/, extracted disc files and analysis output deleted. Kept: original disc,
  the patched disc test_t5/ (same as v1.0), work/release/ (patch + checksums), script/MSGundam_script.xlsx.
  To rebuild: tools/disc.py extracts work/disc again.
- Note for Gundam 2.0: same tools; 黒い三連星 = Black Tri-Stars.
