# Decisions

User decisions are in docs/PLAN.md ("Decisions made by the user"). Decisions taken while working
unattended go here, each with how to reverse it.

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-22 | Disc verified with the libretro mirror of the Redump DAT (data track only) | as Patlabor; redump.org refuses scripted requests; only Track 01 is patched | compare all tracks on redump.org by hand |
| 2026-12-22 | Ending staff roll (already English in the video, "Amuro Rai", "Katsu/Retsu/Kikka") left as is | it is the game's own English, not Japanese; changing it is not translation | redraw those names over the video like a credits card |
| 2026-12-22 | Subtitle code lives at 0x80010000, copied there by a modified PSX.EXE; stage EXEs get 2 changed words each | stage EXEs can't grow (no room on disc to move them); that memory is unused by all programs | drop moviesubs.files() from the build |
| 2026-12-22 | Subtitles painted into the 24-bit movie slices (white on black box, bottom, centred) | GPU drawing doesn't work on 24-bit movie display | n/a (only working method) |
| 2026-12-22 | Stage title cards replaced with one English word on black: ACTIVATION, ARCHENEMY, MENACE, PURSUIT, STRUGGLE, ASSAULT, PURSUIT, TERROR, CONSPIRACY, AWAKENING, ESCAPE | the kanji are burned in; one-word cards like the original | edit script/titles.tsv |
| 2026-12-22 | "Translation by shadwolf-labs" painted into the title background below the copyright, dark slate like the copyright | no code change; picture is stretched by the game so text is pre-narrowed | drop titlecredit from build_test / release |
| 2026-12-22 | ENDING first line "Amuro! Respond! Are you all right?" | re-heard by user's request: 5 models (v2, v3, v3-turbo, kotoba, anime) on 4 versions of the clip all hear "otoshiro ... buji ka" -> 応答しろ (radio call) | edit script/movies.tsv |
| 2026-12-22 | ENDING subtitles may briefly cover the bottom staff-credit line | user OK (2026-12-22) | n/a |
| 2026-12-22 | Title card words approved by the user | user OK (2026-12-22) | edit script/titles.tsv |
| 2026-12-22 | Stage-select menu names in English (same words as the title cards), white with the original grey shadow, two 48-px halves per name | kanji drawn in a sheet in SELECT.EXE; the menu is part of the game | drop selectmenu from moviesubs.files() |
| 2026-12-22 | Release patch covers Track 01 only (audio tracks untouched); built by tools/release.py, self-checked | as Patlabor/Yamato | n/a |
