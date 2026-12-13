# Uchuu Senkan Yamato: Iscandar e no Tsuioku (PlayStation 2) — English Translation

An English fan translation of *Uchuu Senkan Yamato: Iscandar e no Tsuioku* (宇宙戦艦ヤマト イスカンダルへの追憶,
"Space Battleship Yamato: Reminiscences of Iscandar", Bandai / BEC, 2004, SLPS-25080) for the Sony PlayStation 2,
by **shadwolf-labs**. The first game of the PS2 trilogy, telling the story of *Yamato: The New Voyage*.

**Current version: 1.0.3** (13 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![In-game dialogue](screenshots/dialogue.png)
![A movie with English subtitles](screenshots/movie_subtitles.png)

![A radio report in battle](screenshots/battle.png)
![The fleet organization screen](screenshots/fleet.png)

## Translated

- All story dialogue in every chapter and the mission briefings
- Battle text: comm reports, damage and status messages, command menus, help lines, the training tutorial
- Menus and system screens: fleet organization, reinforcement cards, results, save/load, options, the quiz, the extras
- Pictures with Japanese text, redrawn in English: the title screen ("Reminiscences of Iscandar"), scene
  captions, mission banners, map labels, Game Over and "To be continued" screens
- English subtitles for every voiced movie and for the battle radio voices (songs are not subtitled), and for
  the narration spoken over the title screen and story scenes (shown at the top of the screen)
- English staff credits over the opening and ending movies, and captions for the trailer's title cards
- "Translation by shadwolf-labs" on the title screen

Names follow the Japanese original (Kodai, Okita, Sanada, Starsha, the Dark Nebula Empire ...); Dessler and the
"Cosmo DNA" follow the Star Blazers dub. The full list is in [`docs/GLOSSARY.md`](docs/GLOSSARY.md).

## Patching

The patch applies to the Redump image of the first-press limited edition (Genteiban, SLPS-25080):

| Your copy (Redump) | Patch |
|---|---|
| `Uchuu Senkan Yamato - Iscandar e no Tsuioku (Japan) (Genteiban).iso` | `Uchuu.Senkan.Yamato.-.Iscandar.e.no.Tsuioku.Japan.Genteiban.English.1.0.3.xdelta` |

Apply it with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher. The
patch refuses a file that is not the right image.

Checksums of the `.iso` before patching (Redump):

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 3,612,278,784 | C2486F6C | 7c10a079f65808814539a607bc653eb7 | f2bfdb76707c04998da513b0a608cd42b5b1cb7e |

After patching: see the release's `README.txt` for the checksums of the patched `.iso`.

The patched game is meant to run on a real PlayStation 2 (burned disc or the usual loaders); it was tested in
PCSX2.

## Known limitations

- Some Japanese is left on purpose: the 宇宙戦艦ヤマト logo, the copyright line, drawn sound effects and signs in
  the 3D scenery.
- Place-name cards keep their Japanese line; each already shows the game's own English line under it.
- The printed Operation Thunder King document in the prologue briefing stays in Japanese; the officer reads
  the plan out in the (translated) dialogue.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow,
numpy). No game data is included in this repository. Put the Redump `.iso` in the project folder, extract the
disc files to `work/disc` (`tools/ps2/disc_extract.py`), then `python -X utf8 tools/release.py VERSION` builds
the translated disc and makes the patch in `work/release/`. [`NOTES.md`](NOTES.md) lists this game's formats and
addresses.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: DejaVu (see `tools/from_ps1/fonts/LICENSE_DEJAVU`).
*Uchuu Senkan Yamato* © Tohokushinsha / Bandai 2004. This is an unofficial fan project, not affiliated with the
rights holders. Please own the original game.

## Version history

- **1.0.3** (2026-12-13): narration voices that play with no text on screen now have English subtitles at the
  top of the screen: the title screen, the New Game opening, the prologue, and the cast messages in Extras
  (reported on a PS3, thanks). The "Read All Dialogue" logs: the Memory missions' narration and about 100
  rows in chapters 7, 11 and 13 were still Japanese; now English.
- **1.0.2** (2026-12-12): battle menu wording: "Retreat & Recall" shortened to "Recall" (room in the menu); the
  formation warning reads "The Wave-Motion Gun can't be used / in the current formation." on two lines.
- **1.0.1** (2026-12-12): battle menus: the Formation lists (Wing / Multi / Tandem / Solid, Wedge / Wall / Line /
  Hexagon), "Resupply / Retreat & Recall", the "can't use the Wave-Motion Gun" warning and the Unit 3-5 labels
  were still in Japanese; now English.
- **1.0** (2026-12-07): first release.
