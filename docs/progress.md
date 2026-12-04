# Progress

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
