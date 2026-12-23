# Translation brief - Mobile Suit Gundam (PS1, Bandai 1995)

What is translated
- Every voiced line in the movies (narration before each stage, the prologue, voices in the ending):
  script/movies.tsv -> subtitles (tools/moviesubs.py). 61 lines.
- The stage title cards burned into the end of each stage movie and the same names in the stage-select menu:
  script/titles.tsv (one English word each).
- "Translation by shadwolf-labs" on the title screen.
- Nothing else needed: menus, HUD, briefing/loading pictures, MS Viewer, Score Ranking are already English in the
  original; the stage sound banks hold no speech; the ending staff roll is already English (left as is).

Style
- Names: docs/GLOSSARY.md (Bandai 2001 English release; same as the other Gundam projects).
- Narration: plain, slightly formal documentary English, present tense where the Japanese is (it is a "next
  time on..." style narrator). At most 2 lines per card, about 60 characters per line.
- Shouted lines in the ending: short, natural radio calls ("Amuro! Respond! Are you all right?").
- Quoted words inside narration ("He's back!", "Victory is mine!") in double quotes.

How the Japanese was established
- Several Whisper models, one at a time (large-v2, large-v3, large-v3-turbo, kotoba, anime-whisper), on
  whole movies and on per-line clips; consensus taken; unclear words decided from context and noted in the
  Note column of script/movies.tsv.
