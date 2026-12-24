# Mobile Suit Gundam (PlayStation) — English Translation

An English fan translation of *Kidou Senshi Gundam* (機動戦士ガンダム, Bandai, 1995, SLPS-00035) for the Sony
PlayStation, by **shadwolf-labs**.

**Also known as:** Kidou Senshi Gundam. **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0** (22 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The prologue with English subtitles](screenshots/prologue.png)

![A stage movie with English subtitles](screenshots/stage1_movie.png)
![A stage title card](screenshots/title_card.png)

![The stage select](screenshots/stage_select.png)
![Stage 1](screenshots/stage1.png)

## Translated

- English subtitles for every spoken line in the movies: the prologue, the narration before each stage and
  the voices in the ending; songs are not subtitled
- The stage title cards at the end of each stage movie (ACTIVATION, ARCHENEMY, MENACE ...)
- The stage names in the stage-select menu
- The title screen (with a credit line)

The menus, the in-game display, the MS Viewer, the score ranking and the ending's staff roll are in English in
the original game and are left as they are.

Names follow Bandai's 2001 English release of the anime (Amuro Ray, Char Aznable, White Base, Jaburo,
A Baoa Qu, M'Quve, the Black Tri-Stars ...).

## Patching

The game has one data track and 19 CD audio tracks. Only the data track changes: apply the patch to
`Mobile Suit Gundam (Japan) (Track 01).bin`, keep every other file and the `.cue` as they are.

| Your copy (Redump) | Patch |
|---|---|
| `Mobile Suit Gundam (Japan) (Track 01).bin` (SLPS-00035) | `Mobile.Suit.Gundam.Japan.Track.01.English.1.0.xdelta` |

Apply the patch with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher.
Keep the patched file's name as `Mobile Suit Gundam (Japan) (Track 01).bin` (or edit the `.cue` to match).
The patch refuses a file that is not the right dump.

Checksums before patching (Redump):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| `(Track 01).bin` | 268,600,752 | C5946348 | 54b1731badce5a19f042a230c42d5d97 | b9dd13b4e58aee9a6e66d31634973aae4d840dfa |

After patching:

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| `(Track 01).bin` (English 1.0) | 268,600,752 | F4B2EA1B | a745b73f742e5df64e3aa692d68495d2 | 01c652c34b536dde3835cc5118bd581f6b2bc05d |

The patched game is meant to run on a real PlayStation; it was tested in PCSX-Redux and DuckStation.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, numpy).
No game data is included in this repository. Put the Redump `.bin`/`.cue` files in the project folder, extract
the disc files to `work/disc/` with `tools/disc.py`, then `python -X utf8 tools/build_test.py NAME` writes
`test_NAME/`, and `python -X utf8 tools/release.py VERSION` makes the patch. The subtitles are in
[`script/movies.tsv`](script/movies.tsv), the title cards in [`script/titles.tsv`](script/titles.tsv).
[`NOTES.md`](NOTES.md) describes the game's formats and the techniques used.

## Credits

Translation, tools and testing by shadwolf-labs. Fonts: DejaVu (Bitstream Vera licence), Cabin (SIL Open Font
Licence) and the X11 misc-fixed 6x12 font (public domain), see [`tools/fonts`](tools/fonts).

*Mobile Suit Gundam* © Sotsu Agency / Sunrise / Bandai. This is an unofficial fan translation; it contains no
game data.
