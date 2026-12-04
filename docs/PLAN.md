# Plan

Each milestone ends with something you can see in PCSX2 (a test disc, plus jumps or save states).
Test discs are always new files; the original .iso is never changed. Tools are written so games 2 and 3
can reuse them (same engine family expected: check when we get there).

## Milestones

1. **Rebuilt disc that plays identically.** A tool that writes a new .iso from the original plus changed files:
   unchanged files stay where they are, a file that grows moves to the free space at the end of the DVD
   (~1.09 GB free), and both directories on the disc (ISO9660 and UDF) are updated.
   Proof: the rebuilt disc boots to the title and the prologue, screenshots identical; with nothing changed the
   output is byte-identical to the original.
2. **Map of the data files.** Every sub-file of DATA00/01/02/11/20 named and located (the (archive, sector
   count, start sector, name) entries), which files hold which messages, and how each file points at its
   messages (offset tables). A tool to repack an archive with grown sub-files and every reference updated.
   Proof: a test disc with one archive repacked (a sub-file moved) still plays the prologue normally.
3. **First English line.** English letters added to the game font and one prologue line of Dessler's speech
   written in English (one record per letter, placed with proportional spacing: decision 3).
   Proof: screenshot of the line in the dialogue box, the Japanese lines around it unchanged.
4. **Scene jumps for reviews.** A way to open any story scene or movie directly on a test disc (a start-up
   jump like the PS1 project's, or save states), and a list of all scenes in play order (docs/scenes.md).
   Proof: you pick a scene number and the game starts there.
5. **Script tools.** The whole script in script/Yamato_script.xlsx (Japanese, English, where used: speaker,
   scene), English kept in script/en/*.json, and a build that writes all English back (longer messages moved
   inside their file, pointers updated, archives repacked). Proof: the whole prologue in English.
6. **Title screen.** English title (decision 1) and "Translation by shadwolf-labs"; the game's own English
   tagline card fixed if you want (decision 6). Proof: title screenshot. **Done 2026-12-04** (captures/m6/d1.png;
   English menu words too).
7. **Story scenes in batches**, chapter by chapter (13 chapters). You review two scenes at a time; all pending
   fixes for a group are reviewed together; feedback goes into REVIEW_LOG.md.
8. **Menus, options, save/load and memory-card text, battle screens and messages, tutorials, mission names,
   pictures with Japanese text** (title menu, "全スキップ"-style button labels, other .vrm pictures).
9. **Movie subtitles, prototype**: one short movie (a REM_ flashback) with English subtitles (decision 2).
   Proof: screenshots at several moments + timing check against the voices.
10. **All voiced movies subtitled** (transcripts checked by ear and timed), plus the burned-in Japanese in the
    opening credits (SCEN_OP) and the "next time" trailer (SCEN_Y01) (decision 5).
11. **In-game voice check**: confirm every VOICE clip is shown as text in a dialogue box; subtitle any that
    aren't.
12. **Whole-game checks**: memory use with English text (PS2 has 32 MB), the 144-glyph cache limit, every
    scene played through, real-hardware rules (disc reading, timing).
13. **Release**: xdelta patch against the Redump image, README with title-screen screenshots, public GitHub
    repo under shadwolf-labs, v1.0.

## Decisions needed from you (with my recommendations)

1. **English title on the title screen.** The logo stays (宇宙戦艦ヤマト); the line イスカンダルへの追憶 under it
   becomes English. Options: (a) "Reminiscences of Iscandar"; (b) "Memories of Iscandar"; (c) "Remembering
   Iscandar". *Recommend (a)*: the game's own English tagline says "The Reminiscences for Planet Iskandall",
   the flashback movies are named REM_, and it keeps the wistful tone of 追憶. (b) is shorter and plainer.
2. **Movie subtitles.** (a) *Draw them in-game during playback*: the game draws our text over each movie
   frame (like the PS1 games). Sharp text, the video is untouched, the patch stays small; needs new code in the
   movie player (Sony's standard one), so more work up front. (b) *Re-encode the movies with subtitles burned
   in*: no code, but every subtitled movie is re-compressed (slight quality loss), any wording fix means
   re-encoding, and the patch would hold the re-encoded video: likely 1-2 GB instead of a few MB.
   *Recommend (a)*, with (b) only as a fallback for a movie where (a) proves impossible.
3. **English letters.** (a) *Proportional letters* (like a normal book font, ~9-11 px wide): each record is
   placed where we want, so no code change is needed; ~35-40 letters per line. (b) Narrow fixed-width letters
   two per glyph (the PS1 approach): uses fewer records (less memory and disc), looks like a typewriter.
   *Recommend (a)* for readability on a TV; (b) only where a file would get too big for memory (to measure in
   milestone 12).
4. **Names for this game's new characters and terms** (New Voyage). Japanese names as before (Kodai, Okita,
   Yuki, Shima, Sanada, Tokugawa ...); new crew (Yamazaki, Yamamoto, Kitano, Sakamoto, Shiina), Mii-kun (the
   cat), Starsha, Mamoru, Sasha, Talan, Dessler. *Enemy:* 暗黒星団帝国 = "Dark Nebula Empire" (the name English-speaking fans
   use; New Voyage was never part of the Star Blazers TV dub, so there is no dub wording for it). *Recommend these*; I'll list every new name in docs/GLOSSARY.md as I
   meet it and flag anything uncertain.
5. **Burned-in text in movies**: the opening's staff credits (SCEN_OP) and the trailer's titles (SCEN_Y01:
   次回予告 "Next Time", 暗黒星団帝国襲来!! "The Dark Nebula Empire Attacks!!", 請うご期待!! "Coming Soon!!").
   (a) English captions on a black box, timed to each card (as you chose for the PS1 ending credits);
   (b) leave them. *Recommend (a)*.
6. **The game's own English title card** at New Game ("THE REMINISCENCES FOR PLANET ISKANDALL", misspelled):
   (a) leave it as the developers wrote it; (b) correct it to match decision 1. *Recommend (a)*: it is
   original English text, not a translation, and changing it isn't translation work.
7. **Real-hardware testing.** I can only test in PCSX2. Do you have a PS2 and a way to run a burned DVD or a
   loader (e.g. OPL over USB/network)? If yes, I'll ask you to try a test disc at milestones 3, 9 and 12.
8. **GitHub repository name** (needed only at release): e.g. `shadwolf-labs/yamato1-ps2-en` (the PS1 one is
   `yamato1-psx1-en`).

## Decisions made (user, 2026-12-04)
1. Title line: "Reminiscences of Iscandar".
2. Movie subtitles drawn in-game during playback (not re-encoded).
3. Proportional English letters (one record per letter).
4. Japanese names as before; 暗黒星団帝国 = "Dark Nebula Empire"; new names listed in docs/GLOSSARY.md.
5. Burned-in movie text (SCEN_OP credits, SCEN_Y01 titles): English captions on a black box, drawn in-game over
   the movie like the subtitles (no re-encoding). (Recommended; user asked how it is done, answer given.)
6. The game's own English title card stays as the developers wrote it.
7. No real PS2: testing is PCSX2 only. Compensate: stick to how the game already does things (its own text
   records, font cache, file loading), keep memory and timing margins, and test with PCSX2's most accurate
   settings where they matter.
8. Repository: shadwolf-labs/yamato1-ps2-en (publish only when the user says so).
