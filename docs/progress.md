# Progress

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
