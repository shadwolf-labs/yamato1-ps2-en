# Decisions taken without the user

Decisions made while working unattended, each with how to reverse it. Decisions the user made are recorded in
docs/PLAN.md ("Decisions made").

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-03 | PCSX2 copy uses PINE port 28125 and hidden desktop "yamato_capture" | never clash with Headhunter (28123, "hh_capture") or the user's PCSX2 | PORT in tools/ps2/pcsx2_setup.py, NAME in tools/capture/hidden_desktop.py, then rerun pcsx2_setup.py |
| 2026-12-03 | The PCSX2 copy takes only the program files from Headhunter's copy (no save states, memory cards, settings) and the same SCPH-70004 (PAL) BIOS | a clean copy; the BIOS boots this NTSC-J game fine in PCSX2 | replace captures\pcsx2\bios and rerun pcsx2_setup.py with the new BIOS name |
| 2026-12-03 | Ghidra 12.1.4 + JDK 21 copied into devtools\ (1.2 GB, ignored by git) | the brief asks for copies; Headhunter's stay untouched | delete devtools\ |
| 2026-12-03 | Redump match checked against the libretro copy of the Redump database (redump.org refused connections) | only reachable copy; hashes match exactly | re-check on redump.org before release |
| 2026-12-03 | Kanji in the glyph table identified automatically, then the ~620 most used checked by eye (34 fixed); rare kanji may still be wrong | 1,270 kanji by hand would take hours; errors show up during translation | tools/glyph_fixes.tsv |
| 2026-12-03 | Script spreadsheet / Japanese dumps stay out of git (work/) | they contain the game's text (same rule as the PS1 project) | .gitignore |
| 2026-12-03 | Overnight work continued into milestones 1-2 (disc rebuild, data map) but no English written into the game | the brief says not to translate or patch yet; these milestones change nothing in the game | n/a |

## 2026-12-04 English letter font: DejaVu Sans Bold 14 px
Proportional letters (user decision 3) drawn from DejaVu Sans Bold (free licence, same family as the PS1
project's fonts) at 14 px, 1 px extra spacing, space 5 px; it matches the weight of the game's Japanese.
Reverse: change TTF/SIZE in tools/enfont.py and rebuild.

## 2026-12-04 English messages are appended at the end of their file
A translated message is written after the file's last data and the file's offset table repointed; the
Japanese records stay in place unused. Simplest and safe (nothing else moves); costs some heap space.
Reverse: rewrite files compactly instead (milestone 5 build can do this if memory gets tight).

## 2026-12-04 A grown archive stays in place; later files on the disc shift
tools/ps2/isopatch.py grows a file in place and shifts the files after it when they are smaller (DATA11 is
followed only by DATA20), instead of moving the whole 758 MB archive to the end. Disc with the prologue:
3.69 GB instead of 4.45 GB; checked with tools/ps2/isocheck.py and in PCSX2. Reverse: the old "move to end"
branch is still used when the later files are bigger.

## 2026-12-04 Grown sub-files are appended at the end of their archive (not repacked)
Each translated scene file that grows moves to the end of DATA11 (old copy zeroed). Costs at most the size
of all text files (~87 MB DATA11, ~110 MB DATA01) on a disc with ~1 GB free; nothing else in the archive
moves, which keeps the risk low. Reverse: a compacting repack in tools/archive.py if space gets short.

## 2026-12-04 Dialogue starts after the English speaker name
The speaker of each line is read from the scene script (variable 0x82 = line, 0x87 = name), so the line
starts right after "Kodai:" etc. (5 px gap); unknown speakers fall back to the widest English name of the
same Japanese width.

## 2026-12-04 Title screen: subtitle, menu words and credit
- Subtitle "Reminiscences of Iscandar" in DejaVu Sans Bold (the in-game letters' family), squeezed to 93 %
  to span the Japanese line; same three layers (solid, outline, glow) and fly-in animation as the Japanese.
- Title menu: "Options", "New Game", "Continue" (plain white, like the Japanese).
- "Translation by shadwolf-labs" on a new line under the copyright line, which moves up 8 px; the copyright
  pixels themselves are untouched (BANDAI and 2004 share one piece now). "宇宙戦艦" and the ヤマト logo stay
  (decision 1 changes only the title line).
- Reverse: drop `title.apply(a)` from tools/build.py (or change TEXT / MENU / CREDIT in tools/title.py).

## 2026-12-04 Crew captions in English, one line: small title, large name
"Comms Chief  Yoshikazu Aihara" etc. (DejaVu Sans Bold Oblique, white, right edge at x 410, smaller letters
for the longest ones). Titles from the glossary: Comms Chief, Deputy Combat Chief, Deputy Navigation Chief,
Ship's Doctor, Multi-Purpose Analysis Robot, Radar Chief / Life Group Chief, Navigation Chief, Science
Officer, Combat Chief / Acting Captain; 佐渡酒造 = Sakezo Sado.
Reverse: drop `captions.apply(a)` from tools/build.py, or edit PICTURES in tools/captions.py.

## 2026-12-04 Place-name cards (uen/area_*.vrm) left as they are for now
They already carry the game's own English line under the Japanese (e.g. "Jupiter IV 'Callisto' Orbit").
Replacing the Japanese line too is possible later; noted in progress.md for the user.

## 2026-12-04 Battle message containers (dat/spaNN, spdNN) held back
Each is ~6.7 MB and holds the same ~2,200 battle messages; their tables hold offsets from three blocks
inside the file (found by tools/catalog.relative_tables). English text is appended at the end of the
sub-file, which would add several MB per file: it only works if the game loads the whole file and has the
memory for it. Until a memory check shows how these files are loaded, tools/build.py skips them (battle
text stays Japanese). Reverse: delete the `dat/sp[ad]` skip in build().

## 2026-12-04 Teresa, General Domel (Japanese names)
The user chose Japanese names, so テレサ = Teresa and ドメル = Domel (not the dub's Trelaina / Lysis).
Reverse: replace the names in script/en and docs/GLOSSARY.md.

## 2026-12-04 Battle files translated after all (supersedes "held back" above)
Memory check (captures/bt/battle2.ee, training battle): the battle file is loaded whole into the game's heap
(0x605D00-0x1AFF000); with English it is 9.73 MB (+3 MB) and 10.5 MB of heap is still free. Heavier battles
are not checked yet (needs reaching later stages; milestone 12). Reverse: put back the `dat/sp[ad]` skip in
tools/build.py build().

## 2026-12-04 Short fleet-screen labels
The fleet screen gives each stat label the width of 3-4 Japanese letters, so: 波動砲 = "WMG" (the help
texts spell out "Wave-Motion Gun"), 雷撃性能 = "Torpedo", 敵部隊数/敵艦影/敵機影 = "Units/Ships/Craft" under
"<Enemy so far>", chapter menu 艦隊編成に移る = "Organize Fleet". Reverse: script/en/organize.json, a00.json.

## 2026-12-04 Robot and AI voices in capitals
Battle lines written in katakana by the game (Analyzer, the Yukikaze's computer) are in CAPITALS, as the
Analyzer's story lines. Reverse: script/battle_src/*.tsv, then tools/battle_en.py.

## 2026-12-04 (overnight) Picture words
- Fleet tab 隊列 = "Rows" (matches the stats label already in organize.json; "Formation" does not fit the
  44 px tab). Battle main menu 隊列変更 = "Formation" (room). Reverse: script/pictures/organize.tsv.
- 第 N 部隊 in the battle unit list: 第 = "#", 部隊 = "Unit" ("#1 Unit"); the number sits between the two
  pieces and 第 is only 16 px. Reverse: script/pictures/battle.tsv.
- ヤマト魂 / ガミラス魂 = "YAMATO SOUL" / "GAMILAS SOUL" (the usual rendering of 大和魂); single letters as
  syllables (YA MA TO, GA MI LA S). Reverse: script/pictures/result.tsv.
- Formation suffix pieces 隊形 / 陣形 left blank (names read "Wing", "Line" ...). Reverse: organize.tsv.
- Mission banners follow the map-info objectives' wording; cut at a word space (tools/banners.py TEXT).
- Place cards uen/area_*.vrm kept as they are: each already has the game's own English line under the
  Japanese name (like the English title card, decision 6). Reverse: add them to a picture tool.
- Story cards: free font DejaVu Sans Bold Oblique (Windows fonts can't be shipped); コスモクリーナーD =
  "Cosmo DNA" (CLAUDE.md); 沖田十三 = "Juzo Okita". Text in tools/cards.py TEXT.
- Game over: 作戦失敗 = "MISSION FAILED" (capitals, like the game's own GAME OVER). The four single-letter
  pieces (placed one by one by the game) carry MIS / SION / FAI / LED; not yet seen in game (the screen closes
  at once when jumped to; it needs a lost battle). Reverse: delete those lines in script/pictures/gameover.tsv.
- Extras menu: movie titles translated (e.g. 静止 "Stands Still", 決断 "Choice", 着水 "Splash"); voice
  cast with Western name order (Masato Ibu, Miyuki Ueda...). Short slots (Splash, Choice, Memory) are squeezed.
- Recap pages: text redrawn in DejaVu Sans Bold Oblique over the rebuilt emblem, new palette per page.
  Not yet seen in game (needs a save file). Reverse: remove the recaps hook in tools/build.py.
- タラン is "Taran" everywhere (glossary); the battle text had "Talan" in 8 lines, fixed.
- Training manual pages: text re-laid out in two columns (the Japanese key-term underlines are dropped);
  button symbols kept as △ ○ □. Mode/target names as in the battle menus (Engines / Drive / Weapons / Armor,
  Guns / Torpedo / Mixed). Reverse: remove the tutopages hook in tools/build.py.
- 攻撃力 / 防御 effect labels (vrm/eboxa.vrm, uen/doiefe.vrm) = "ATTACK" / "DEFENSE", kept in their own
  boxes because the game's code (not a drawing list) places them. Not yet seen in game.
- つづく = "To be continued..." (checked in game).
- Location captions uen/trp_*.vrm kept: like the area cards, they already carry the game's own English line.
- Star map (dat/smap_a.dat, vrm/chizu00.vrm 0x1FC0): words drawn whole and the shared pieces (星, 系, 回想 -
  N) joined (picwords "near" joins, script/pictures/smap.tsv): Magellanic Cloud (the shorter form, as in
  the glossary), Solar System, Milky Way, Sanzar System, Memory-1..4 (as the mission list's "Memory").
  The screen can't be opened on a jump disc: checked only on an offline drawing of its packets
  (tools/smapview.py, captures/m8/smap_en.png). Reverse: delete script/pictures/smap.tsv.
- Briefing (a00_05_h): map labels 第11番惑星 "Planet 11", 土星圏 "Saturn" (checked in game). The
  Operation Thunder King document page (uen/raioh01.vrm sheets 0x2AC0/0x2B40) stays Japanese for now: long
  rotated print text, and the officer reads the plan out in the dialogue. Open for the user (see progress).
- Reinforcement cards: translated in full (class, name, description); the Japanese bold emphasis is not
  kept (one weight of DejaVu Sans Bold). Unit names follow the fleet screen (organize.json). Class labels
  translate the card's own words (e.g. 無人重戦艦 "Drone Heavy Battleship", D型デストロイヤー "Type D
  Destroyer"). Banner: "Reinforcements" + from Ganymede Base / joining from Titan / joining from the
  Magellanic Cloud / refitted unarmed ship. To reverse: drop the engu call in tools/build.py.
- r00 reinforcement scenes are laid out as dialogue (text after the English speaker name, wrapped at the
  dialogue box) instead of keeping the Japanese line positions. Reverse: the scene regex in build.py.
- Movie subtitles (decision 2a, drawn in-game): white letters with a black outline (DejaVu Sans Bold 18 px),
  centred, at most 2 lines of up to 576 px, bottom line ending ~30 px above the bottom of the picture. Font and
  code live in an extra program block after the game's data (42 KB with one movie's text); the heap starts that
  much later (still ~1 MB below its limit at its highest). To reverse: build with YM_MOVIESUBS=0, or drop the
  moviesubs call in tools/build.py; wording in script/movies.json.
- Burned-in Japanese in movies (decision 5): the Japanese stays visible; its English is a caption in the
  black bar (top bar for titles, so it never collides with spoken subtitles in the bottom bar). A black box
  over the big trailer titles would black out most of the picture. To reverse: give those entries a "box"
  option over the Japanese in script/movies.json (the code supports it).
- The ending's credits roll (SCEN_F) gets the same treatment as the opening's credits, though decision 5
  only named the opening and the trailer (the ending's roll was missed in the first survey).
- Credits: the opening's English uses shorter role names where the Japanese block is narrow (e.g. "Mecha
  Design" for リメイクデザイン／メカニック, "Music" for 編曲／オリジナルBGM作曲／演奏, no company in brackets); the
  ending roll has the full forms. The first cast line reads "Kodai, Oyama, Mi-kun" (one line, like the
  Japanese). To change: script/credits.json.

## 2026-12-04 Battle radio voices: subtitles in the help line, only where the game shows no text
- The 2,215 battle "comm report" clips (E00-E03) belong to 74 kinds of event. Reports (events 21-38: new
  enemy, in range, under attack, obstacles ahead, damage, ship lost/sunk, unit wiped out, enemy destroyed,
  Wave-Motion Gun charged) already appear as per-speaker text messages in the battle (they match the battle
  files' messages); they get no subtitle. Orders and chatter (events 0-20: cruise/battle mode, targeting,
  formations, engines, turns, pursuit, asteroids/dark gas, launch; 39-73: item use, kills, fuel, refit and
  research remarks, fleet suggestions) have no text: they get an English line in the help line at the
  bottom of the screen while the voice plays, then the help line comes back. It follows the "Comm Report
  Voices" option (no voice, no subtitle). Tested with a test line in the training battle; real battles with
  radio voices not yet seen (no route to one yet).
- Reverse: build with YM_BATTLESUBS=0 (tools/moviesubs.py), or remove lines from script/battlevoices.tsv.

## 2026-12-04 - English series title on the title screen
The user asked for "Space Battleship Yamato" in English on the title screen too. Placed as a small line
"SPACE BATTLESHIP YAMATO" centred above the ヤマト logo (reads top to bottom: series, logo, subtitle);
the Japanese logo stays. Reverse/move: tools/title.py SERIES, SERIES_X, SERIES_Y (empty SERIES not supported:
remove the SERIES block in apply() to drop it).

## 2026-12-07 User name removed from the saved history before the first push
The repo is public; two committed files had folder paths with the Windows user name. Every commit was
rewritten (git filter-branch) to say "<projects folder>" / "DeltaPatcher.exe" instead; nothing else changed.
Reverse: the old history is kept locally in branch backup-before-scrub (never pushed).

## 2026-12-13 Narration subtitles at the top of the screen
Voice clips with no text (title-screen narration, New Game starfield narration, more to map) get English one
line at a time at the top of the screen (user: the top, so they never collide with the title menu or the
dialogue box), in the game's own font, timed to the voice. Reverse: YM_NARRSUBS=0 at build, or remove the
clip from script/narration.json; position: its "y".

## 2026-12-13 Memory-mission narration: no top line where a story card shows it
The Memory missions show their narration as full-page story cards (already English). A top subtitle would only
repeat the card, so those clips (N00 32-39, 42-49, 51-57, 59-62) have none (tools/narr_make.py ON_CARD).
Their dialogue-log rows use the cards' wording. Reverse: empty ON_CARD and rerun tools/narr_make.py.
