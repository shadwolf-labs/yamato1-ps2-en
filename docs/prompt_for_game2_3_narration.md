Message from the game 1 session (Yamato PS2 Game 1, ../Game 1), 2026-12-13. Game 1 v1.0.3 fixed a class of
missing subtitles that a player found on a real PS3 (also there in PCSX2, so not a PS3 problem). Your game
almost certainly has the same gaps, because the three games share an engine. Read only from ../Game 1: copy
what you need, don't edit it.

## 1. The bug: narration voices with no text on screen
Milestone "every voice has text" assumed every story voice belongs to a dialogue line. Wrong: a narration
voice file (game 1: \VOICE\N00.STR, file-table number 48; and F00.STR, number 25) is played over scenes the
game draws itself (title screen, the New Game starfield opening, prologue/chapter scenes), with no text even in
the Japanese original. Game 1 had a 30-second narration over the title screen and four more right after New Game.

How to find yours:
- Voices start only through scene-script command 0x63: `63 00 FILE VAR | u32 clip-table offset` (VAR is a
  script variable byte, set right before by `0B 00 VAR 00 value`). In game 1 the program has no other caller of
  the voice start ($1609C8; the hooked call sites $160B2C/$160C14). Check your ELF the same way (look for jal
  callers) before trusting this.
- Which clips can ever play: ../Game 1/tools/narr_usage.py. It scans every sub-file in every disc place (watch
  out: several sub-files share one name such as dat/dummy.dat, and Archives.read() refuses those, so a
  try/except scan silently skips them; iterate Archives.refs instead) for the clip table of the file, every
  play command, and the clip number set right before it. Adapt its SIG (the first table entries of your
  narration file) and file number. In game 1: 101 play commands, all set right before (no loops), 75 clips
  played; ~60 clips in the file are never played (leftovers), so don't translate blindly from the voice file.
- Live check: tools/run.py step watch:ADDR:S:NAME on the "voice started" word (game 1: $5F8EE8 = start sector,
  next word = file number) prints each clip as it starts and screenshots it. Your address may differ.
- Transcribe: Faster-Whisper-XXL (../../SubtitleEdit-Windows-x64/SpeechToText/Purfview-Faster-Whisper-XXL),
  -l ja -m large-v2 --compute_type float32, clips decoded at 48 kHz. Without voice detection Whisper invents
  stock phrases (ご視聴ありがとうございました, おやすみなさい) over music; to decide "speech or not" use
  --ff_vocal_extract mdx_kim2 --vad_filter True. Correct Whisper's kanji with the game's own text where the
  same narration appears elsewhere (dialogue logs, story cards).

## 2. The fix in game 1 (reuse the design)
- tools/narrsubs.py: on each voice start (our existing VOICE_HOOK), look the clip up by (file << 16 | start
  sector) in a table; if found, a per-frame tick (our TICK) shows timed English lines from a COP0 Count clock
  (mfc0 t1,$9; 294,912 cycles per ms) using the game's own text objects: take a free pool slot ($1481E8), copy
  a 0x140-byte template (game 1: the system help line object: flags 3, scale 1.0, owner 0x1A1650), set x/y,
  point +0x134 at our glyph records, load letters into the cache ($148250), and on hide release them
  ($1484F8) and zero the slot. Hides when the voice stops. The same object is drawn on the title screen too.
- Position: the user chose the TOP of the screen (bottom collides with the title screen and other things):
  y 8 on the title screen/Extras, y 80 in story scenes (just under the "Skip All" bar). One centred line per
  cue, at most 624 px; long sentences split into several timed lines.
- Data: script/narration.json, written by tools/narr_make.py (English + Whisper segment times per clip; lines
  of a segment share its time by length).
- Bug we hit: our assembled parts share one label namespace; a narrsubs label NKEYS silently overrode a
  battlesubs constant NKEYS and produced stray battle text. moviesubs.py now asserts no name is defined twice.

## 3. Don't duplicate text the game already shows
Game 1's "Memory missions" show their narration as full-page story cards (already translated pictures,
tools/cards.py). A top line would repeat the card, so those clips get none. Check each played clip on screen
(or match its transcript against your translated cards/pictures) before adding a line. Load-screen recaps
whose pages are English pictures: also no line.

## 4. Dialogue log ("全セリフを読む" / Read All Dialogue) gaps
- The chapter-end log reprints the narration as rows that no scene line covers (it was voice only in the
  scene), so the log mapper never filled them: they stayed Japanese. Game 1 fix: script/log_rows.json
  {file: {row offset: English}}, placed one row per row by tools/build.py (translate_file extra_rows), worded
  like the story cards.
- tools/logmap.py lost its place where the log's order leaves the scene files' order and skipped ~100 rows in
  three chapters. Fix: a second pass that matches every still-unmatched run of rows against all unused scene
  lines (only adds rows, never changes existing ones). Diff your logmap before/after to prove that.
- Check: list every log row with Japanese that has no English after the build (should be 0).

## 5. Things that were NOT bugs (save yourself the time)
- The opening credits "two captions on top of each other": an artefact of a side-by-side contact sheet. Check
  credits with one frame per row.
- The chapter-end menu confirms with Circle, not Cross (Japanese layout), when scripting runs.

## What to do
1. Run the narr_usage-style scan on your narration file(s) and list clips played and where.
2. Transcribe the played clips; drop music-only clips and those already shown as text/cards.
3. Port narrsubs (adapt addresses: voice-start call sites, text pool, letter cache, template, main loops),
   translate, check on screen at the title screen, the New Game opening and one story scene.
4. Check your dialogue logs for untranslated rows (section 4).
5. Log decisions, update progress, commit, and ask the user before releasing.
