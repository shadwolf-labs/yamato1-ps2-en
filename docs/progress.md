# Progress

## 2026-12-13 (later) - v1.0.3 released

**Finished** (you asked): tools/release.py 1.0.3: patch 94.9 MB, checked by applying it to the Redump image
  (patched disc MD5 f86a595d6d25e40a65ff2885c6ab1266, CRC32 997C8D8E); the release disc boots to the English
  title with the narration subtitle at the top (captures/review/rel103/title.png). README version history;
  GitHub release v1.0.3. Prompt for the game 2 and 3 sessions: docs/prompt_for_game2_3_narration.md.

**Next step**: the character-over-text report (the user will send pictures).

## 2026-12-13 - all narration clips subtitled; dialogue-log gaps filled

**Finished**
- tools/narr_make.py writes script/narration.json (edit the English there): 29 clips, 89 lines. Title screen
  and cast messages (Extras) at the very top (y 8); story clips just under the Skip All bar (y 80). Covered:
  prologue N00 7-10, the series-history/ending narrations 2, 11-18, Dessler (93/94), Memory missions 40/41/50/58,
  cast messages F00 13-17. Lines up to 624 px; longer sentences split into several timed lines.
- Not subtitled, on purpose: the Memory-mission narrations that the scene already shows as a full-page story
  card (N00 32-39, 42-49, 51-57, 59-62; cards translated in milestone 8, tools/cards.py); the load-screen
  recaps (F00 0-12 = N00 80-92, English pictures); N00 0, 1, 19-31, 63-79 (scenes for game 2/3's story or
  never played; 63-79 have speech and could be added if found playing); N00 95-136 (voice separation +
  voice detection: no speech, music/effects only).
- Dialogue logs: the Memory missions' narration rows (d00_m-d03_m, voice only in the scenes) now English, in
  the story cards' wording (script/log_rows.json, placed one row per row by tools/build.py). tools/logmap.py
  gained a second pass that links ~97 more rows of chapters 7, 11 and 13 (the log's order left the scenes'
  order and the old walk lost its place); nothing previously linked changed. 3 last rows by hand
  (Soldiers / Crew / Kitano's line). All chapter-log rows with Japanese now have English.
- Checked in PCSX2: d00_00_s (card shown, no duplicate line), d01_00_s (same), a00_03_h (N00 7/8 at the top,
  captures/narr/a03/sheet.jpg), the d00_m dialogue log (captures/narr/dlog/l0.png).
- Opening credits overlap: NOT a bug. Every 0.5 s of the crawl checked frame by frame (captures/narr/op/col*.png):
  no captions on top of each other. The "overlap" was an artefact of my side-by-side contact sheet.

**Learned**
- Chapter-end menu confirms with Circle (the Japanese way), not Cross.
- Whisper large-v2 with --ff_vocal_extract mdx_kim2 --vad_filter True is reliable for "is there speech at all".

**Clips 63-79 (and every other narration clip) traced without playing (tools/narr_usage.py)**: voices start
  only through scene-script command 63 (the program has no other caller of the voice start). All 52 scene
  files holding the N00 table, in every disc place (also the shared dat/dummy.dat), were scanned: 101 play
  commands, each sets its clip number right before it (no loops). Clips played: 0, 1, 3-9, 32-39, 42-49,
  51-62, 95-102, 107-136. Never played: 2, 10-31, 40, 41, 50, 63-94, 103-106. So 63-79 (Saturn battle,
  White Comet, Dessler's last duel) are unused leftovers, like 10-31 and the ending narration: their English
  lines stay in narration.json (harmless). Other places checked: no 63 03 table-of-tables form for N00 in
  any script, no file-number variable ever set to N00 (hits in sound banks / models are byte coincidences).

**Next step**: the PS3 report of a character portrait drawn over the dialogue text (place unknown: ask the user
  if they remember the scene); user review of the narration lines; then 1.0.3.

## 2026-12-12 (night) - play copy of PCSX2 for the user

**Finished**: the user reported serious problems on a real PS3 and asked to see the game. The test copy
  (captures/pcsx2) is muted and keyboard-only, so a separate copy captures/pcsx2_play was made (no save states)
  with sound on, controllers on (SDL/XInput, pad 1 mapped to the first controller, keyboard kept), PINE off,
  main window shown. Launched visibly on the user's desktop with the 1.0.2 disc. captures/pcsx2 unchanged.

**PS3 report (CECHE01; user: no subtitles in "the movie after the title screen", same in the play copy)**:
  not reproduced yet. New Game on the 1.0.2 disc in the test copy and in captures/pcsx2_play_test (an exact
  copy of the play copy, PINE on port 28126) both show REM_00's three narration subtitles
  (captures/ps3bug/play_sheet.jpg, your_setup_subtitles.png). Title-idle demo: same. Original disc: Start
  didn't skip the opening, so no comparison yet. Recording with sound works (tools/run.py step rec; --pcsx2/--port
  for another copy); Whisper on the 93 s recording ran >20 min and was stopped.
- Found: opening credits (SCEN_OP) show two English captions on top of each other during changes
  ("Leiji Matsumpment Staff"): needs a fix.
- User also saw a character portrait drawn over dialogue text on the PS3 (not yet located).

**Found (2026-12-13, from the user's F8 screenshots)**: the missing subtitles are narration voice clips that play
  in scenes the game draws itself, with no text on screen (not movies; milestone 11 wrongly assumed every
  story voice has a dialogue box). Title screen: F00 clip 18 (30.7 s, "無限に広がる大宇宙..."). New Game starfield:
  N00 clips 3-6 (same narration in four parts). Found with run.py watch:5f8ee8 (value = start sector, next =
  file number; 0x19 = F00, 0x30 = N00).
- All 156 N00/F00 clips transcribed (work/audio/ps3bug/all/*.srt, large-v2) and matched against the game's
  Japanese text (work/ps3_nmatch.py -> work/audio/ps3bug/match.tsv): none of the narrations has matching text.
  F00 0-12 = N00 80-92 = the 13 load-screen recaps (their pages are already English pictures). F00 13-17 = cast
  messages (extras). N00 0-79 = narrations (series history, chapter openings, "next time" lines). N00 93-136:
  Whisper heard only its stock phrases (probably no speech; to confirm).
- Plan: one generic fix: hook the voice-clip start ($1609C8) and, for clips in a new table, draw timed English
  lines at the bottom of the screen each frame (as the movie subtitles do), then find where each clip plays.

**Done (2026-12-13)**: tools/narrsubs.py + script/narration.json: the title-screen narration and the New Game
  starfield narration now have English at the top of the screen, timed to the voice. Checked in PCSX2 on
  test_n.iso (captures/narr/proof_title_starfield.png, t2_sheet.jpg); the movie after it unchanged.
  First try showed a stray battle line at the bottom (a name clash, fixed; build now checks for clashes).

**Next step**: map where the other ~80 narration clips play, translate and add them; opening credits overlap;
  the character-over-text report; then 1.0.3.

## 2026-12-12 (evening) - patched 1.0.2 disc image made

**Finished**: you asked for the patched .iso. Applied the 1.0.2 patch to the original (read only) with
  tools/from_ps1/vcdiff.py: "Uchuu Senkan Yamato Iscandar he no Tsuioku (English 1.0.2).iso" in the project
  folder, 4,072,824,832 bytes, CRC32 EEC2276D, MD5 842056b42aaacd3bc96534582299fdb7 = the release checksums in
  work/release/README.txt. Original .iso MD5 checked unchanged. Not in git (*.iso ignored).

**Next step**: none pending for 1.0.2.

## 2026-12-12 (later) - 1.0.2: battle menu wording; the other games' fixes compared

**Finished**
- Compared games 2 and 3's fixes for the same 7 lines (read only): same pointers found in all three (0 lines
  without a pointer), different code. Wording differed; you chose: 補給 / 撤退と回収 = "Resupply / Recall"
  (shortened for room in the menu), and the warning on two lines: "The Wave-Motion Gun can't be used / in the
  current formation." A prompt for the game 2 and 3 sessions was given (same wording, plus game 1's short-label
  space fix HARD_SHORT, which they don't have).
- Found while regenerating: the "{_}Flagship{_}" hard spaces (M12 Comm Report fix) were only in
  script/en/battle.json, so tools/battle_en.py would have dropped them; now in script/battle_src/part1.tsv too.
- Released 1.0.2 (you asked): patch 94.2 MB, checked by applying it to the Redump image (patched disc MD5
  842056b42aaacd3bc96534582299fdb7); boots to the English title (captures/review/rel102/title.png).

**Cleanup** (you asked): deleted test_j.iso (4.1 GB; rebuilt by tools/build.py / release.py), work/build
  (1.2 GB, rebuilt every build), the 1.0 and 1.0.1 patches (on GitHub), screenshot folders of this session's
  dead-end runs. Kept: the original .iso, the 1.0.2 patch, captures/review/form2 and rel102.

**Not seen on screen**: the warning (the Wave-Motion Gun command didn't come up in stage 2's opening minutes)
  and the Resupply / Recall list. Same pointer mechanism as the Formation list, which was seen.

## 2026-12-12 - battle Formation menu was still Japanese (found from game 3's report)

**Finished**
- You showed game 3's battle Formation menu in Japanese (ウィング隊形 ...). Game 1 had the same problem: 7 battle
  lines per battle file were never switched to English: both formation lists (Wing/Multi/Tandem/Solid,
  Wedge/Wall/Line/Hexagon), "Resupply / Retreat & Recall", "The Wave-Motion Gun can't be used in the current
  formation." and the Unit 3/4/5 labels. The English was written; the build just skipped them because it
  couldn't find where the game points at them.
- Cause: each sits behind a tiny table of 1-3 pointers right before the message; the pointer finder
  (tools/catalog.py relative_tables) only accepted tables of 3+. New last step: a message still without a
  pointer takes the single word in the file that lands on it from an already-established block start.
  Result: exactly those 7 lines in each of the 17 battle files got pointers (119), nothing else changed; every
  message in the game now has a pointer.
- Checked in PCSX2 (stage:2 jump disc test_form2.iso): Formation menu reads Wing / Multi / Tandem / Solid and
  the help line follows the cursor (captures/review/form2/d2.png, d3.png).

**Not yet seen on screen**: the Wedge/Wall/Line/Hexagon list, Resupply/Retreat, the "can't use the WMG"
  warning, Unit 3-5 labels (need other fleets/situations). Same fix, same kind of pointer.

**Released as 1.0.1** (you asked): tools/release.py 1.0.1, patch 94.3 MB, checked by applying it to the Redump
  image (patched disc MD5 ec8cb65408b9d5389eb285a9cbcca98e); release disc boots to the English title
  (captures/review/rel101/title.png). README version history updated; GitHub release v1.0.1.

**For you to decide**: games 2 and 3 have the same 7 lines (game 3's notes
  say so): the same tools/catalog.py change should fix them; not done (their folders are off limits from here).

## 2026-12-07 (night) - v1.0 released on GitHub

**Finished**: you asked for the full 1.0 release now. tools/release.py (copied from game 2) built the disc and
  the patch: Uchuu.Senkan.Yamato.-.Iscandar.e.no.Tsuioku.Japan.Genteiban.English.1.0.xdelta, 94.2 MB; applied to
  the Redump image it reproduces the translated disc exactly (4,072,681,472 bytes, MD5
  192c1f1f6d99aa599bc58b7c36f6cc58). README.md with screenshots (screenshots/). Pushed to
  shadwolf-labs/yamato1-ps2-en (branch main) with release v1.0 (patch + README.txt).
- Before the push: the Windows user name in two files' folder paths (CLAUDE_CODE_PROMPT.md, an old PS1 test
  script) was replaced in every saved version (docs/DECISIONS.md).

**Checked with Delta Patcher** (you asked, to be sure): the real Delta Patcher 3.x applied the 1.0 patch to a
  copy of the Redump image; result MD5 192c1f1f6d99aa599bc58b7c36f6cc58, size 4,072,681,472 = the release disc.

**Next step**: open items of milestone 12 (every scene played through, real-hardware rules); fixes would go
  out as 1.0.x.

## 2026-12-07 (evening) - milestone 12: memory in battle; Comm Report spacing fixed

**Finished**
- Memory with the English text: every battle file grows ~3 MB (6.3 -> 9.2-9.5 MB; tools/sizecheck.py).
  Measured in battle on test discs for stages 1-9 (tools/heapcheck.py): 8.1-9.3 MB of game memory still free,
  plus 3.9 MB never touched. Stages 10-17 couldn't be reached on a test disc (see below), but their battle
  files are no bigger than stage 1's, so they have the same room. The 144-letter cache: at most 47 in use.
- Bug found and fixed: the Comm Report's "From" line showed `Unit1Flagship"Yamato"`; now 'Unit 1 Flagship
  "Yamato"' (checked in PCSX2: captures/review/m12/sender_line_fixed.png).
- New tool tools/live.py: keeps PCSX2 open (invisible) and takes one command at a time, so I can find a menu
  path by looking at each screen. tools/run.py's steps are shared with it.

**Learned**: on a stage-jump test disc the later stages' fleet screen refuses "Use This Fleet" (the test disc
  doesn't have the ships those stages expect); a button press right as a box appears is ignored.

**Didn't work**: fixed-timing routes for stages 10-17 (loading times vary; Start sometimes can't skip the
  opening movie).

**Next step**: rest of milestone 12: every scene played through (automated), real-hardware rules.

## 2026-12-07 (later) - ear review 2 answers applied

**Finished**: see REVIEW_LOG.md "ear review 2". SCEN_E 0:47-0:52 corrected and completed (enemy fortress lines),
  5 battle clips corrected or added; all other items confirmed. Every movie line and every battle clip with
  words now has English. Disc built and SCEN_E checked on screen; test_j.iso deleted afterwards.

**Learned**: four Whisper models (large-v2, large-v3, medium, large-v3-turbo; the last two download on first
  use) disagree in different ways on short shouted clips; reading them together (sounds + context of the
  event) settles most. Kotoba-Whisper is in _models but crashes (Game 2's notes). Results: work/audio/rehear/.

**Next step**: M12/M13 per docs/PLAN.md (whole-game checks, then release).

## 2026-12-07 - every spoken line in the movies subtitled; new ear-review page

**Finished**
- You asked: no spoken line in any movie may be left without a subtitle. Re-listened to all 20 movies by
  machine (voices separated from the music first, then two passes: every word with its time, and a pass
  that only keeps what sounds like speech), compared with our subtitles (tools/subgaps.py).
- Added: SCEN_D had no subtitles at all: now 6 lines (0:02-0:11 "Distance to the surface...! / All ships, brace
  for impact! / We're splashing down!", 0:46-0:54 "Splashdown complete! / Close the lower turrets! Start
  pumping out the water! / All ships, prepare for enemies above!"). SCEN_E: 0:47 "You fool! Ram the gun
  port!", 1:00 "Enemy ship in contact with No. 3 turret!" + "Cease fire!", 2:18 Starsha "Stop this fighting!
  / If it's Iscandarium you want, I will give it to you!", 2:55 "Leader!". All checked in PCSX2
  (captures/review/missing_*.png).
- Everything else the machine "heard" without a subtitle is its well-known invented phrases over music
  ("thank you for watching", "good night", "please subscribe"), grunts and gasps, or the theme song.
- New review page work/review/index.html (tools/earreview.py): 10 movie moments (new lines to confirm, the one
  shout still unclear at SCEN_E 0:50, a possible "saa!" in the trailer, REM_01's first seconds) + the 19 battle
  clips from before. Answers are kept separately from the old page's.
- Disk: deleted test_j.iso (3.8 GB) and work/build (1.2 GB); rebuilt when needed.

**Learned**
- Whisper without voice detection invents stock phrases over music; with the voices separated and voice
  detection on, real lines stand out (confidence 0.5+). Per-movie results: work/audio/gap/ (vad/ = second pass).
- PCSX2 screenshots in an every: step can take ~1 s each, so later shots drift; use every:1 for long stretches.

**Still not subtitled**: SCEN_E 0:50-0:52, a short shout nobody (machine) could make out: on the review page.

**Next step**: your answers from the review page; then M12/M13 per docs/PLAN.md.

## 2026-12-06 - countdowns: one number at a time (user rule)

**Finished**
- Your rule: a spoken countdown must never show all its numbers at once. Searched all English (story, menus,
  battle voices, movies, credits). Found three countdowns:
  - SCEN_A (launch movie): was one subtitle "Nine, eight, ... one... Yamato, launch!". Now one subtitle per
    number, each timed to the voice (word times from Whisper, matched to the loudness peaks).
  - SCEN_E (Dessler's sacrifice): the 9..1 countdown had no subtitles at all; now one per number.
  - Both checked in PCSX2 through Extras > Movies (captures/review/countdown/*.png).
- Still to do: chapter 13 scene a13_04_h (in-game, not a movie): five dialogue boxes, each a different crew
  member saying several numbers ("18... 17... 16... 15...", ... "2... 1... 0!!"), one voice clip per box. The
  Japanese game groups them the same way. Splitting needs new code (see Next step).

**Learned**
- Test route for movies on a screen:omake jump disc: wait 20 s, Start (skips the opening), wait 10 s, Down,
  Circle (Movies), then Down x (item-1), Circle. Item 02 = SCEN_A, 06 = SCEN_E.
- Faster-Whisper-XXL needs `--compute_type float32` on this machine now (the default stopped with a cuBLAS
  error).
- Found while checking SCEN_E: Starsha speaks at ~2:18 ("Stop the fighting! If you want Iscandarium, I will
  give it to you!", machine transcript) and it has no subtitle yet.

**Next step**: a13_04_h countdown (waiting for the user's go-ahead on the approach): use the per-frame code
  already added for battle subtitles to swap the dialogue box's text to one number at a time, timed to each
  voice clip.


## 2026-12-05 - disk cleanup

**Finished**
- Freed ~17 GB on C: (6.5 GB -> 24 GB free), as you asked. Deleted: old test discs test_m3/ (m3.iso + files)
  and test_m5/ (a00_m.iso), test_j.iso (rebuilt by tools/build.py when next needed), work/build/ (rebuilt by
  every build), the 5,000 single voice clips in work/audio/vall (*.wav; transcripts kept; tools/voice_split.py
  remakes them), and 39 save states made on old test discs (they only load with the disc they were made on)
  plus their .backup copies. Kept: the original .iso, work/disc (build input), the 17 save states of the
  original disc (slot 1 title, slot 20 prologue ...), Ghidra, the ear-review page and its clips, captures/review.
- Picture sweep gap check: of the 791 .vrm pictures, these groups had no record of being looked at:
  ranku* (rank letters A-E), spa08_c1/c2, test/haikei00, uen/white00, hm0b010, hm1b00. Drawn
  (captures/sweep/ranku.png, misc.png): no Japanese in any. So every picture group is now accounted for.

**Next step** - unchanged: waiting for your ear-review answers (work/review/index.html); otherwise M12/M13
  per docs/PLAN.md.

## 2026-12-04 (afternoon) - title screen series name, fleet screen check

**Finished**
- Title screen: "SPACE BATTLESHIP YAMATO" in English above the ヤマト logo (you asked). Drawn by a freed
  picture piece: "(c) 東北新社" is now one piece (its original pixels), and its spare "(c)" piece draws the
  new line from unused room in the ring picture (taitoru.vrm entry 14). Checked in PCSX2 (captures/m11/t2.png).
- Fleet screen: the upper-right unit labels (部隊 1-5) were already English ("Unit 1".."Unit 5") in the
  current build; the screenshot you saw (captures/ng/s2.png) was older. Re-checked (captures/m11/j1.png).

- Ear-review page (you asked): tools/earreview.py makes work/review/index.html: 8 movie moments (REM_01,
  SCEN_D, SCEN_E) and 19 battle radio clips the computer was unsure of, each with a play button, our English,
  what the computer heard, and answer buttons; "Copy my answers" for pasting back into the chat.
- Kanji table fixes: 356 使 (was 便; you spotted it, 131 places, all 使用/使う). Looking for the same kind of
  mistake (two glyphs read as one kanji) found 10 more, checked against the glyph pictures and their text:
  341 工 (was 正), 1084 羽 (閲), 1560 怠 (息), 434 弐 (式), 1548 四 (圏), 1411 筒 (簡), 1372 奪 (奮), 1561 衆 (束),
  1304 住 (往), 428 撤 (徹); 568 is a dash (—), not 一. Only one English line had suffered: the craft class
  弐式艦上中距離爆撃機 is now "Type 2 carrier mid-range bomber" (was "Carrier mid-range bomber").
  The rest had been translated from context (Haguro, workshop ship, retreat, rabble ...).

**Learned**
- Declining the officer's fleet suggestion on a *stage-jump* test disc goes to a black screen; on a normal
  disc it opens the fleet screen fine (captures/m11 run). A limit of the jump trick, not of the game.

## 2026-12-04 (early morning) - movie subtitles (milestones 9 and 10)

**Finished**
- Movie subtitles drawn by the game over the movie (decision 2a): tools/moviesubs.py, text in
  script/movies.json. 10 movies in English, 125 subtitles: REM_00, REM_02, REM_03, REM_06 (flashbacks),
  SCEN_A (launch), SCEN_B (Gamilas falls), SCEN_C (Iscandar stops), SCEN_E (Dessler's sacrifice, Starsha),
  SCEN_F (ending: Dessler's farewell), SCEN_Y01 (trailer for the next game).
- Burned-in Japanese titles in the trailer (次回予告, 予告編, 暗黒星団帝国襲来!!, 請うご期待!!): English
  caption in the top black bar while the title is on screen (see DECISIONS.md).
- New transcripts with the stronger speech model (large-v3, music removed first): work/audio/v3/*.srt.
- Checked in PCSX2: REM_00 (all three subtitles), SCEN_A (all of them, widescreen), the trailer's captions
  and narration (shown on another movie with a test switch), the Extras menu working after each movie
  (captures/m9/hw*.png, captures/m9a/sheet.png). Also REM_00 with the software renderer (probably: the
  log doesn't say which renderer ran).

**Learned**
- How the movie player sends each frame to the screen, and two places to hook it (NOTES.md "Movie player").
- The font fits in picture rows the TV never shows, so no game graphics memory is borrowed.
- The story movies are widescreen (640x360) with black bars the player never redraws: both bars are
  cleared every frame, which also gives room for English there.
- Bugs found on the way: the game's start-up wipes 16 bytes past its data (our block starts after them),
  and the graphics chip refuses textures taller than 1024.
- Extras > Movies: entry N plays movie N-1 (01 opening, 02-07 SCEN_A-F, 08 REM_00); Start skips.

**Didn't work**: reaching a story-triggered movie with a jump disc (a10_01_h, a10_05_s loop back before it).

**Not checked yet**: a subtitled movie inside the story followed by a scene (same player and same return
code as in Extras, where it is fine).

**Needs checking by ear (you)**: the machine transcripts are good but not perfect. Lines left out because
the words didn't make sense: REM_01 (Saito/Sanada/Teresa flashback: whole movie), SCEN_D (the one line at
2 s), SCEN_E at 0:47 and 1:00 (around Dessler ramming the gun port) and 2:55, and the countdown in SCEN_E
(2:03-2:12). No speech found in REM_04, 05, 07, 08, 09, 15, 16 (music only); SCEN_OP is the theme song
(not subtitled, as you asked).

**Staff credits (later the same morning)**
- Opening (SCEN_OP): the Japanese staff crawl scrolls left along the bottom of the picture; the English now
  scrolls in the black bar under it at the same speed (each block at most ~1 s behind its Japanese).
- Ending (SCEN_F): the 3-minute cast and staff roll is replaced by an English roll (a black box hides the
  Japanese; the background is black there), same speed, stopping where the Japanese stops.
- Both checked in PCSX2 (captures/m9c/), and Extras works afterwards. Text: script/credits.json.
- The drawer can now scroll text and boxes upwards, cut off cleanly at the picture's edges.

**Needs checking (you, or anyone who reads Japanese names)**: the voice cast and the well-known staff
(Leiji Matsumoto, Kazutaka Miyatake, Keisuke Masunaga, Yasunori Honda, Shin Unozawa...) are certain, but
Japanese names often have several readings and most staff names are my best guess from the kanji. Least
sure: 啓帀 宏之 "Hiroyuki Keishi" (second kanji unclear), 三垣 敦史 "Atsushi Mitsugaki", 市場 隆丈 "Takahiro
Ichiba", 持田 郁也 "Ikuya Mochida", 田中 唯己郎 "Iyoshiro Tanaka", 吉野 満純 "Mitsuzumi Yoshino", 澤田 悦己
"Etsuki Sawada", 金 昊秀 "Kim Ho-su", 末長 敦亮 "Atsusuke Suenaga", 佐藤 雅将 "Masayuki Sato", スタジオ九魔
"Studio Kuma", カムカムキャット "Kamukamu Cat", (株)亀 "Kame Co.". Fixes go in script/credits.json.

## 2026-12-04 (morning) - voice check (milestone 11), first part

**Finished**
- Found how the game plays voices (script command 0x63) and listed every clip each scene and battle uses
  (NOTES.md "Voice clips"). Story and chapter scenes: every voice belongs to a dialogue line, so it is
  shown as text (now English). Nothing to add there.
- Battle "comm report voices" (2,215 clips, 74 kinds of event, one clip per commander): reports such as
  "new enemy on radar", "in firing range", damage and "ship lost" are also battle-log messages (text). But
  the spoken orders (formation changes, turns, "engines full ahead", "charge the Wave-Motion Gun",
  "attack!") have no text anywhere in the game: they need subtitles.
- All battle clips transcribed (work/audio/ecat/*.srt) and grouped by event (work/audio/ecat/events.txt).
- Tools: run.py can now take a screenshot each time a voice starts (watch step); jump.py can start an
  unnamed script.

**Plan for battle subtitles (not built yet)**: when a battle voice starts, build an English message, load
its letters into the game's letter cache and show it in the help line at the bottom of the battle screen;
put the help line back when the voice ends. Hooks: the voice-start calls and the end of each frame.

**Didn't work / blocked**: testing needs a real battle with radio reports. The training battle has none, the
chapter jump loops back to its menu, and the hidden developers' menu (DATA00 sector 1142) started the new-
game prologue instead. Next idea: find the script variable that picks the battle and set it on the jump
disc, or play past the training.

**Built and tested (later the same morning)**: tools/battlesubs.py, part of the same added program block as
the movie subtitles. A test line ("Test: battle radio subtitle...") appears in the help line when a voice
starts, and the help line's own text comes back afterwards (screenshots captures/m11; letter cache counts
identical before and after). Checked in the training battle, at the fleet screen and in a real battle
(stage 3, reached with a new test-disc jump, jump.py stage:N). In the real battle the radio REPORTS
("New enemy picked up on radar!!") open a Comm Report window with the text, so they need no subtitle.
Decision (docs/DECISIONS.md): subtitles only for orders and chatter (events 0-20 and 39-73, ~885 clips).
Now: single-clip transcripts of those clips (Whisper), then English for each.
- **Done (afternoon)**: English for all 881 order/chatter clips (script/battlevoices.tsv, made by
  work/bv_en.py from single-clip Whisper transcripts in work/audio/bv_ja.tsv), using the battle menus'
  terms (Wing/Multi/Tandem/Solid/Wedge/Wall/Line/Hexagon formation, cruise/battle mode, item names).
  Checked in PCSX2 on the stage-3 test disc: choosing Cruise mode shows "Yamato, switching to cruise mode."
  in the help line and the help line returns afterwards; at the fleet screen the officer's suggestion shows
  for the whole clip (the screen sets its own help text meanwhile: the subtitle now stays on top and the
  screen's text comes back after). Letter cache checked balanced after both.
- Fixed: item 消火ユニット was "Fire Control Unit" (that means gun aiming); now "Extinguisher Unit".
- For you, later: the Japanese transcripts are machine-made; lines worth checking by ear are listed in
  work/audio/bv_ja.tsv (e.g. event 39/68/72 cries, a few garbled ones I translated from context or skipped).
- Also fixed: the battle help line showed "SELECTボタン" (the game's "button" label after the SELECT icon).
- Disk: C: was full. At your request I deleted the old test discs (test_a01, test_cap, test_ui2, test_all,
  test_v: ~18 GB), old memory dumps and joined audio. Now ~22 GB free. From now on I delete test discs as
  soon as they're no longer needed and reuse test_j.iso.

**For you (no decision needed yet)**: the battle radio voices can be turned off in the battle Options
("Comm Report Voices"); subtitles would follow that switch.

## 2026-12-04 (later in the night) - words in pictures (milestone 8)

**Finished**
- Picture words, drawn by tools/picwords.py from script/pictures/*.tsv: fleet screen, results screen,
  production screen, save/load screens, battle menus and status windows, extras menu, game over.
- Mission-order banners for all 17 battles (tools/banners.py).
- Story narration cards: all 20 transcribed, translated and redrawn (tools/cards.py).
- Checked in PCSX2: fleet screen tabs and labels, load screen, battle options, route/rotate/pursue discs,
  a mission banner, a story card (captures/m8/ssheet.png, s5z.png), extras menu + voice cast + movie
  list (captures/m8/osheet.png, osheet2.png).

**Learned**
- A story card's two halves need their border pixels copied from the neighbour, or a dotted seam shows.
- The game drops ~7 px where a banner line is cut in two: the English is cut at a word space.
- tools/jump.py screen:NAME opens any menu screen directly (works for extras, not for game over).

- Also tonight: load-screen recap pages (13, tools/recaps.py), training manual pages (10, tools/tutopages.py,
  two checked in game), the shared "Next" button, extras menu, "To be continued", "Attack/Defense" labels,
  briefing map labels. Spelling fixes: Taran (not Talan), Yoshikazu Aihara.
- Reinforcement cards: all 128 unit profiles shown when a ship joins the fleet, plus their banners
  (tools/engu.py, script/pictures/engu.tsv). Checked in game: Shunran card, the three-destroyer card.
- Found and fixed 4 untranslated reinforcement lines (hidden under another file name in the catalogue),
  and the speaker name overlapping the text in those scenes. A full check now finds no other untranslated
  messages except the chapter-end dialogue log (filled from the scenes at build time, as before).

**Not yet seen in game** (drawn, reasonable guesses): results screen, production screen, battle main menu,
save slot list (no memory card in the test copy), game over ("MISSION FAILED"), recap pages (need a save),
Attack/Defense labels, star map (drawn in English and checked on an offline drawing of the screen only).

**Still Japanese**
- Operation Thunder King document page in the prologue briefing (uen/raioh01.vrm): long text picture.
- 7 lines per battle file without a pointer.
- Picture groups looked at with nothing to do: espa/espy, wef, rogo, doiawa, ikari, e_title (already
  English), hwep, hmapa01, memori01; trp_* place captions already have English.
- Also looked at, nothing to do: c*, em*, hm*, se/sf/sg, henssf/henssg, meinsf/meinsg, ebs, epe, hmapd
  (ship/character textures and maps).

**Next step**: milestone 9+ per docs/PLAN.md; the briefing document page if wanted.

**Needs the user** (nothing blocking)
- Disk space ran out tonight (C: was full). I deleted only the three jump discs I'd made in the last hour
  (test_o/test_g/test_j, rebuilt in a minute when needed). The older test discs test_a01.iso, test_cap.iso,
  test_ui2.iso (~11 GB) can go if you agree. C: has about 11 GB free (test_j.iso is reused for every jump disc).

## 2026-12-04 (overnight) - whole story, menus, fleet screen and battle text in English

**Finished**
- Story: every chapter (a00-a13) and the memory missions (d00-d03) translated (script/en/*.json); the
  dialogue log pieces follow automatically.
- Menus: options, save/load help, quiz, mission list, chapter-end menu, fleet organization screen (ship
  names, classes, formations, map info, error messages), battle help lines (sbattle.json).
- Battle text (the big spa/spd files): 633 patterns cover ~1,000 lines in every battle file - enemy names,
  items, radio reports from each unit, ship status ("Unit 2, ship 3: fire in the engine room!!"), tutorial
  instructions. Source: script/battle_src/*.tsv -> tools/battle_en.py -> script/en/battle.json.
- Checked in PCSX2 (captures/ui3, captures/ng, captures/bt): options menu; New Game -> skip scenes ->
  fleet organization (all four tabs, map info); first battle loads, its tutorial subtitle, in-battle
  options menu in English.
- Memory check: battle file loaded whole into the heap; 10.5 MB still free with the English (training battle).
- Tools: per-line menu layout (each English line where the Japanese line was; a tab = next column),
  blank-letter spaces for menus that pack letters, number patterns ({1} {2}), more table finding in
  tools/catalog.py (relative tables beating chance matches, small tables right before their messages).

**Learned**
- Save states only work with the disc they were made on when files moved: rebuild = replay from power-on
  (about 2 minutes to the first battle: Start, Start, Circle, Start, Circle ...; see captures/bt runs).
- Jump discs can't reach the fleet screen (the scene player has nowhere to go); New Game + "skip all" can.
- Some menus place letters themselves (fleet screen class name): spaces need a blank letter there.

**Didn't work**
- A looser table search found fake tables in ordinary data (would have corrupted the game); now a table
  base may not be a message address, and small tables must sit next to their messages.

**Still Japanese**
- 7 lines per battle file: no pointer found yet. (The training tutorial and the damage reports were
  found later in the night: tables pointing at empty messages; tutorial line checked in captures/bt/k3.png.)
- Pictures: tutorial pages, battle banners, fleet-screen tabs, save/load headers, memory-card buttons (M8).

**Needs the user** (nothing blocking)
- Disk space: C: has ~7 GB free. Old test discs can go if you agree: test_a01.iso, test_cap.iso,
  test_ui2.iso (about 11 GB). I now reuse test_all.iso / test_j.iso instead of making new ones.
- Review when convenient: captures/ng/s2.png and w2.png (fleet screen), captures/bt/h2.png (battle options).

**Next step** - M8 pictures (tutorial pages, banners, fleet-screen tabs, save/load headers), on-screen
  checks of more battles (memory in heavier stages).

## 2026-12-04 (night) - Milestone 6: title screen

**Finished**
- Title screen in English: subtitle "Reminiscences of Iscandar" (with the original's fly-in, outline and glow),
  menu "Options / New Game / Continue", and "Translation by shadwolf-labs" under the copyright line.
  Checked in PCSX2: captures/m6/d1.png (still), captures/m6/esheet.png (animation), csheet.png (menu moving).
- New tools: tools/title.py (in the build), tools/sprites.py (lists the drawing packets of a file);
  tools/vrm.py now decodes the 4-bit pictures hidden in "32-bit" textures (and encodes them back).
- tools/build.py now needs Pillow + numpy: run it as `python -X utf8 tools/build.py OUT.iso` (no -I).

**Learned**
- Many pictures are 4-bit images stored as 32-bit textures (2W x 4H, PS2 4-bit swizzle); title pieces are
  ready-made GS packets inside title.dat, so moving/resizing a piece = editing numbers, no code.

**Didn't work**
- First tries at the swizzle (8-bit, plain 4-bit) gave noise; the 2W x 4H 4-bit reading is the right one.

**Needs the user** - nothing new. When convenient: look at captures/m6/d1.png (title) and say if the
subtitle size/font and the credit line are OK.

**Next step** - M8 pictures/menus (option screen 総設定, name captions) and M7 chapter 1 for review.

## 2026-12-04 - Milestones 3, 4, 5 (first English, scene jumps, script tools + prologue)

**Finished**
- M3: English letters (DejaVu Sans Bold 14 px, proportional) in 94 unused font cells; first line in English.
- M4: scene jumps through the developers' scene player: tools/jump.py; jump numbers in docs/scenes.md.
- M5: tools/catalog.py, tools/build.py (all English -> test disc, --jump), tools/scene_text.py, tools/logmap.py;
  prologue (a00) translated in script/en/a00.json: Dessler's speech, the hospital, the briefing, the Hill of
  Heroes, the recruits, departure, plus the chapter-end menu and the dialogue log. Checked in PCSX2.
- Disc rebuild now grows DATA11 in place (3.69 GB test disc instead of 4.45 GB); tools/ps2/isocheck.py.
- 15 misread kanji fixed in the glyph table (航/散/標/防/話/罰/親/任/幸/忘/軽/秀/経/派/模).

**Learned**
- Speakers are in the scene scripts (var 0x82 = line, 0x87 = name); the box holds 5 lines.
- The chapter files carry the dialogue log as one-row pieces; record screen width can be smaller than the
  texture width, which narrows letters cleanly (used to fit long log blocks).

**Didn't work**
- Black screenshots: PCSX2's main window was being captured; fixed (pick the game window).
- Pointing the boot script's memory-card check at the scene player: black screen (the check is needed).
- Battle message files (spaNN/spdNN) are containers with messages shared by several inner scripts: not yet
  handled (milestone 8).

**Needs the user** - nothing new. Review of the prologue can start whenever you like (2 scenes per viewing).

**Next step** - M6 title screen (picture), then menus/pictures (M8) and chapter translations (M7, for review).

## 2026-12-03 - Setup, investigation, milestones 1-2 (no translation, nothing changed in the game)

**Finished**
- Read the PS1 Yamato project and the Headhunter PS2 tools; copied what carries over (tools/ps2, tools/capture,
  tools/re, Ghidra + JDK in devtools/, PS1 tools in tools/from_ps1/, the PS1 glossary as docs/GLOSSARY.md).
- Disc checked: matches the Redump dump (Genteiban) exactly.
- Private PCSX2 (captures\pcsx2, PINE 28125, hidden desktop): boots the game invisibly, screenshots of its
  window only, save states, memory reads. tools/run.py scripts runs.
- Text found and decoded: 80-byte character records, the game's own font (1,638 glyphs, own order), glyph
  table built (tools/glyphs.tsv), drawing code located ($148580 / glyph cache $148250, 144 cells).
  Whole script dumped (work/messages.tsv, work/script_ja.tsv): ~5,560 distinct messages, ~9,300 lines,
  ~117,000 characters; every message located by archive, offset and sub-file.
- Movies: 20 PSS (25.5 min); sound extracted, Japanese transcripts (work/audio/movies/*.srt): ~15 movies with
  speech, ~7-9 minutes. Burned-in Japanese: SCEN_OP credits, SCEN_Y01 trailer titles.
- Voices: VOICE/*.STR = 48 kHz mono ADPCM clips; the lines checked are shown as text in the game.
- M1: tools/ps2/isopatch.py rebuilds the disc (ISO9660 + UDF); identical rebuild = original MD5; moved files play.
- M2: tools/datamap.py (every sub-file reference), tools/archive.py (grow/move a sub-file, refs updated); a grown
  and moved prologue scene file plays normally. All 506 text-holding sub-files can be moved this way.
- docs/PLAN.md (13 milestones, 8 decisions), CLAUDE.md, NOTES.md, DECISIONS.md, scenes.md, REVIEW_LOG.md.

**Learned**
- Same studio lineage as the PS1 games: sub-file references (archive, count, sector, name), offset tables
  to messages, a 144-glyph cache. But the text is not Shift-JIS: glyph numbers in per-letter sprite records,
  each with its own screen position (so proportional English is possible without code changes).
- Files are found by name at start-up (sceCdSearchFile) and movies by path: the disc can be rebuilt freely.
- ~1.09 GB free on the DVD.

**Didn't work**
- Plain and pattern searches for the text (Shift-JIS, swapped, fixed-width codes) found nothing: the records
  hold glyph *byte offsets* (x180), found only after reading the drawing code in Ghidra.
- redump.org refused connections; the libretro copy of the Redump database was used.
- One save state (slot 3) gave black screenshots when loaded; others load fine.

**Needs the user** - the 8 decisions in docs/PLAN.md (English title, movie subtitles method, English letter
style, new names, burned-in movie text, the game's own English card, real-PS2 testing, repo name).

**Next step** - Milestone 3 (first English line) once decision 3 (letter style) is made; meanwhile milestone 4
groundwork (how scenes are loaded, for review jumps) and checking movie transcripts by ear (needs the user).
