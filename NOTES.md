# Technical notes - Mobile Suit Gundam (PS1, 1995)

First survey 2026-12-22 (from the Claude app, scripts in tools/survey/).

## Disc
- Track 01: MODE2/2352 data, volume MOBILE_SUIT_GUNDAM, 114,201 sectors (268,600,752 bytes). Tracks 02-20: CD audio.
- **Redump-verified 2026-12-22**: Track 01 SHA-1 B9DD13B4E58AEE9A6E66D31634973AAE4D840DFA (CRC C5946348, MD5
  54B1731BADCE5A19F042A230C42D5D97) = Redump "Mobile Suit Gundam (Japan)", serial **SLPS-00035** (the same data track
  is also listed as SLPS-91011, the later reprint). The libretro mirror of the DAT lists only the data track; the
  audio tracks were hashed (SHA-1 list in docs/progress.md) but not compared. No SYSTEM.CNF: the BIOS boots PSX.EXE.
- Program: PSX.EXE (4 KB boot stub) loads EXE\BOOT.EXE, TITLE.EXE, SELECT.EXE and one program per stage
  EXE\S01-S13.EXE (S04 missing - no stage 4 program; check), 0.4-0.6 MB each.
- Folders: MAP\ (stage maps), SE\ (SESETnn.VB sound banks, MSPREV.VB), STG01-STG12\ (stage data, TIM/TMD),
  TIM\, TIM2\, TIM3\, TMD\, STR\ (17 movies, 204 MB in all with STRBOMB\): ALLDEMO, OPENING, ENDING, STG01-STG12
  (stage intros), STG12A/B/B2/C; STRBOMB\BOMB01-11 (short clips).
- Types: STR 27 (204 MB), EXE 16 (7 MB), TIM 91, TMD 47, BIN 20, VB 12.

## Text
- Almost no plain Japanese anywhere (binscan.py: ~2,200 "characters" total, all false hits inside TIM pictures).
  The game's Japanese is in **pictures** (TIM/TIM2/TIM3, stage TIMs: menus, briefings, results) and in the
  **voiced STR movies**. Stage radio voice (SE\*.VB banks) may also carry speech - check.
- Size: small. The work is (a) subtitles for ~11 minutes of movies (204 MB of STR at ~2x CD rate - estimate),
  (b) re-drawn pictures, (c) any in-stage voice lines.

## Related English work
- None found for this PS1 game (the Saturn "Mobile Suit Gundam" fan patch is a different game).

## Survey 2, Claude Code (2026-12-22)
- Boot (PCSX-Redux --bios us, captures/boot1): Sony/PS logos, real-time 3D intro (no speech), title "MOBILE SUIT
  GUNDAM / START / OPTIONS" (English, (c) Sotsu Agency/Sunrise/Bandai 1995), "Now Loading", then ALLDEMO + STG01 movies,
  then a black card **始 動** (stage title, game-drawn, ~frame 3780-4100 of captures/stage1), then the cockpit stage.
  In-stage HUD texts seen: CAUTION (English). Stage 1 save state: captures/stage1/stage1.sstate.
- Loose TIM files (TIM/, TIM2/, TIM3/, STGnn/): all English or no text (GAME OVER, CONTINUE YES NO, MISSION CLEAR /
  FAULT, WARNING CAUTION, Now Loading, fonts MOJI0/FONT03/FONT04, LOAD00-03 posters). tools/timview.py -> captures/tims.
  So the Japanese stage-title cards (and any menus/briefings) come from the EXEs: to find (TIM inside an EXE,
  compressed, or a font).
- Movies (STR, 320x240 15 fps MDEC, 37.8 kHz stereo XA, audio 1 sector in 8 = 2x CD speed). 11.6 min in all.
  Speech (Whisper large-v2, work/asr/str_v2): ALLDEMO (45 s, prologue narration "宇宙世紀..." 6 lines), STG01-STG11
  + STG12A (28-47 s each, narrator intro 2-6 lines, some start with a spoken title e.g. オデッサ, ジャブロー,
  ニュータイプ), ENDING (75 s: crew calling Amuro ~8 lines, Amuro's last lines, closing narration). About 70 lines.
  No speech (only Whisper's stock "ご視聴ありがとうございました" hallucinations): OPENING, STG12B, STG12B2, STG12C,
  STRBOMB/BOMB01-11 (to confirm with --vad / by ear).
- Burned-in text in movies: ENDING staff roll is already English (romanised CAST / STAFF; it reads "Amuro Rai",
  "Katsu/Retsu/Kikka" - the game's own credits, left as they are). No Japanese seen in 1-fps frames of any movie.
- anime-whisper on whole movies produces garbage (loops, nonsense): it needs one short clip per line. Cut the lines
  out first (v2 segment times), then run anime / kotoba / large-v3 on the clips.
- Where the game plays STG movies: from the stage EXEs or SELECT.EXE (BOOT.EXE has \STR\OPENING.STR). Player and
  frame counter still to find (moviesubs.py from Patlabor is the model: hook after each decoded frame).
- In-stage voice: SE/*.VB banks (SPU ADPCM) not checked for speech yet.

## Movie subtitles and title credit (Claude Code, 2026-12-22)
- Each stage EXE (S01-S13, no S04) plays its own movies with Sony's movie sample player. tools/exefind.py finds
  the player in every EXE by masked signature (from S01): MDEC callback (LoadImage of each slice), the
  DecDCTvlc call (once per frame), StGetNext, frame variable (sector header frame number), movie variable,
  end table (+0x60 per movie, file name at -0x44). S01 addresses: callback 0x800416BC, LoadImage call
  0x80041704, VLC call 0x80041850, frame var 0x8009E9BC, movie var 0x800F90D0, end table 0x800846F0.
- The movies are **24-bit** MDEC: rect.w is in halfwords (480 per 320-pixel row), slices of 24 halfwords =
  16 pixels. A GPU-drawn overlay (Patlabor's way) shows as garbage colours on 24-bit display: our box and letters
  must be painted into each slice's bytes in RAM before its LoadImage (3 bytes per pixel, R=G=B grey).
- 0x80010000-0x8001FFFF is unused by every program (no code references, zero in RAM dumps). Our code + font +
  cards (tools/moviesubs.py) live there: PSX.EXE (the BIOS boot stub, loaded at 0x801FF000) gets a copier +
  the block prepended (t_addr lowered, entry = copier, then jumps to the original entry 0x801FF13C), so the
  block is in RAM from power-on. Each stage EXE only gets its 2 jal words changed (same size); the block
  finds the calling program by return address (EXETAB).
- PSX.EXE grows, so build_disc.py moves it into the 150 spare sectors after the last file (9 used).
- Stage title cards (white kanji in the last ~90 frames of each STG movie) are covered by an English word on a
  black box (script/titles.tsv); same mechanism, style 1 (DejaVuSerif-Bold 24).
- DuckStation does not open a .cue whose FILE lines start with "../": test cues use absolute paths.
- TEST ONLY switches in tools/build_test.py: YM_START=S05 boots straight into that stage (PSX.EXE string);
  YM_SWAP=S13:0=2 makes S13 play its movie 2 (ENDING) first. Never in a release.
- Title screen: TITLE.EXE holds the background (brushed metal + logo) as raw 8-bit 256x240 at file 0x4EA6C
  (VRAM 640,0), palette at 0x4E86C (VRAM 0,480), stretched to 320 wide on screen. Copyright = separate 8-bit
  block 128x184 hw at (832,0), rows 160-183. tools/titlecredit.py paints the credit line into the background
  at screen y 220 (no code change).
- Sound banks SE/SESETnn.VB (+ MSPREV.VB): 109 SPU ADPCM samples each, 107 distinct in all, ~96 s
  (tools/vbsplit.py). large-v2 (with speech detector), kotoba and anime-whisper find no speech: only effects
  (models output stock phrases / letters / onomatopoeia). Nothing to subtitle in the stages.
- Frame timing: the player runs DecDCTvlc (our MOVFRAME) for frame N+1 or N+2 while frame N's slices are still
  being uploaded, so the frame variable can't be used directly in the slice hook. MOVFRAME pushes each decoded
  frame's list pointer into a 4-entry queue (QW); MOVSLICE pops one at each frame's first slice (rect.x == 0)
  (QR, SHOWP). Lists are built in two alternating buffers (PKT, PKTB). Queue cleared when the frame number
  goes down (new movie). Verified frame-exact on the STG07 title cut (captures/q1).

## Stage select, options screens, release (Claude Code, 2026-12-22, later)
- SELECT.EXE (stage select): the 11 stage names are kanji in a 4-bit sheet the program uploads to VRAM (960,0)
  64x40 from 0x80060938 (palette 0x80060918: 1 white, 15 shadow grey, 11/13 edge greys). Sprite table 0x800606CC,
  12 bytes (u,v,x,y,w,h); stage k uses entries 4k+6 (x 16) and 4k+7 (x 64). tools/selectmenu.py draws English
  names into an 88-row sheet (SELTEX, in the shared block at 0x80010000) and changes the upload height, the
  source address and the table (each name = two 48-px halves). Seen in Redux and DuckStation.
- How the game reaches SELECT: BOOT.EXE (0x800214a0) loads SELECT.EXE instead of the first stage when its pad
  word 0x800C99BC == 0x8109 (SELECT+START+L2+SQUARE held when START is pressed on the title?). Not confirmed:
  holding SELECT moves the title cursor to OPTIONS. S13.EXE also names SELECT (probably after clearing). Testers
  use YM_START=SELECT.
- OPTIONS menu, SCORE RANKING, MS VIEWER (list + model data pages), SOUND TEST: all English in the original.
  Circle selects in OPTIONS. tools/redux/plans/opts.lua (YM_SEL=rank|msv), msv2.lua.
- tools/rawimages.py: raw (non-TIM) pictures uploaded by the programs: only TITLE (2) and SELECT (2); no others.
- Release: tools/release.py VERSION builds the disc with build_test.translated() (no test switch allowed:
  YM_START, YM_SWAP, YM_LAG), makes the xdelta (VCDIFF) for Track 01 and checks it by applying it to the Redump
  .bin. Trial v0.9-test: 0.2 MB patch, reproduces the disc. No xdelta3.exe on this PC to cross-check.
