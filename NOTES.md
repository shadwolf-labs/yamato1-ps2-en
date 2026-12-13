# Uchuu Senkan Yamato: Iscandar e no Tsuioku (PS2, Japan, SLPS-25080) - English translation notes

Translation only (not a port), done the same way as the PS1 Yamato games (../../Yamato PSX).
First game of the PS2 trilogy (Bandai / BEC, 2004). Technical findings; read first.

## Disc (checked 2026-12-03)
- Image: `Uchuu Senkan Yamato Iscandar he no Tsuioku.iso`, 3,612,278,784 bytes, plain 2048-byte sectors,
  1,763,808 sectors. Read-only, never modified.
- **Matches Redump** "Uchuu Senkan Yamato - Iscandar e no Tsuioku (Japan) (Genteiban)" (first-press limited
  edition, the only SLPS-25080 entry): CRC32 C2486F6C, MD5 7c10a079f65808814539a607bc653eb7,
  SHA-1 f2bfdb76707c04998da513b0a608cd42b5b1cb7e. Checked against the libretro copy of the Redump database
  (version 2026.11.14); redump.org itself refused connections from here, so re-check there before release.
- SYSTEM.CNF: `BOOT2 = cdrom0:\SLPS_250.80;1`, VER 1.05, NTSC. PCSX2 names it
  "宇宙戦艦ヤマト イスカンダルへの追憶 [初回生産限定版]", CRC 1657E344.
- 68 files: program, IOPRP24.IMG + 12 IRX modules, \MOVIE (20 .PSS), \VOICE (27 .STR), \DATA (DATA00, 01, 02,
  11, 20). Directory sectors 262-265; the last file ends at sector 1,763,804. DVD-5 holds 2,295,104 sectors,
  so ~1.09 GB (531,300 sectors) is free if files must grow.
- **Files are found by name.** At start-up $15BEA8 calls the CD search routine ($17CB10, Sony sceCdSearchFile)
  for each name in the table at $5D1720 (50-byte slots: \DATA\DATA00..24.DAT;1, then \VOICE\*.STR;1; empty slots
  skipped) and keeps the result (sector, size) in 36-byte entries at $5D2D68. Movies are opened by path
  (`cdrom0:\MOVIE\SCEN_OP.PSS;1` ... table at $5E8658, 64 bytes each, $1627D8). So a rebuilt disc may move files.
- Developer leftovers: `host:/public/y3_local/cdvdpac/data00.dat` ... `host:vag/A00.str` (PC debug paths).

## Program (SLPS_250.80)
- One load segment at $100000 (file offset $1000), memory size $505CC0 (ends $605CC0); entry $100008;
  $gp = $5FE6F0 (from .reginfo). Sections .text $100000 (547 KB), .data $192A00 (4.4 MB), no symbols.
- Ghidra: `tools\re\ghidra_analyze.bat` (project out\ghidra\yamato.gpr), `tools\re\ghidra_export.bat`
  (out\ghidra\export: decomp.c, functions.tsv, strings.tsv). 1,100 functions.

## Archives (DATA*.DAT)
- No compression seen. Each archive holds many sub-files on sector boundaries. Sub-files are named by entries
  `u32 (archive << 24 | sector count), u32 start sector, name\0` inside scripts and tables (like the PS1 game's
  (archive, sector, count, name)). E.g. vrm/fonto00.fnt = archive 0, sector 5, 0x90 sectors;
  vrm/sukippu.vrm = archive 1 (DATA01), sector 0x2C9, 0x17 sectors.
- DATA00: system scripts (dat/title.dat, logo, mstart, sbattle, movie ...), the font, menus. Starts with the same
  script bytecode style as the PS1 game. DATA01 ("IECSsreV" = Sony sound bank at the start) also holds battle
  scripts with most battle/mission text; DATA02 = sound banks (mikata/teki); DATA11 = scenes (dat/a01_03_f.dat ...,
  uen/, scenase/: story text); DATA20 = models/animations.
- DATA11 has a table of 28-byte entries at $190 (name 16 bytes + 3 words, zero on disc). To map.
- tools/datamap.py -> work/datamap.tsv: every (archive, sector, count, name) reference and where it is. Covered:
  DATA00 94.6%, DATA01/02/11 100%, DATA20 97.7% of sectors. A master scene table exists in three copies
  (DATA00 $259xxx, DATA01 $170xxx, DATA11 $1xxx), so most scene files have 3 references.
- Text-holding sub-files (506, none overlapping another named span): DATA01 dat/spa00-13.dat + spd00.dat (space
  battles: the same ~2,200 battle messages copied into each chapter's file), organize/factory/result/smap_a.dat;
  DATA11 dat/aNN_NN_h/_m/_f/_s.dat (story scenes; _m = chapter files with many messages), r00_NNN.dat,
  dummy.dat; DATA00 dat/title/mstart/msave/mload.dat (menus); DATA02 dat/quiz.dat.
- In a scene file every message's offset (from the file start) is a word in a table just before the messages
  (checked: a00_02_h 18/18, a01_03_f 8/8, a00_m 407/407). First word of the file = its used size (to confirm).
- tools/archive.py: replace a sub-file; a bigger one is appended to the end of its archive, every reference
  rewritten, the old sectors zeroed. tools/ps2/isopatch.py then writes the disc.
  Checked (2026-12-03): a00_02_h.dat grown by 2 sectors and moved -> Dessler's speech plays normally.

## Text (found 2026-12-03)
- Not Shift-JIS anywhere: each character is an **80-byte record** (sprite) and a message is a list of records
  ended by the word 0xFFFFFFFF. Little-endian words:

      w0  flags (0 = character; 0x10 and 0x20 also seen - line/page marks? to confirm)
      w1  glyph = byte offset into the font = glyph number x 180
      w4,w5  0x120, 0x120 (18.0 in 1/16 px)          w6,w7  glyph cache u,v (filled at run time)
      w8..w11  GS packet words 0x21411A40, 0x20070806, 6, 0
      w12,w13  x0,y0 on screen (1/16 px)   w16,w17  x1,y1   (w14,w15,w18,w19 = 0,1)

  Every record carries its own screen position, like the PS1 game's records: English letters can be placed
  at any spacing without changing code.
- Code: text script command handler $148580 (case 2: message = file base + offset table entry; case 3 draws:
  for each record with (flags & 3) == 0 call $148250). $148250 = glyph cache: **144 cells** (12 x 12 grid of
  20x18 at texture base 0x1A40), keyed by glyph offset, use-counted; new glyphs are copied from the font in
  memory (base pointer at $2A8D50) by a GS image upload. $1484F8 releases a cell. Same design as the PS1 game
  (144-cell cache), so the same "too many different glyphs in one message" limit applies.
- Messages are reached through offset tables relative to the start of their script file (handler case 2), so
  a longer message can be moved within its file with its table entry updated (to confirm per file type).
- **Font** vrm/fonto00.fnt (DATA00 sector 5, 294,912 bytes): 1,638 glyphs of 20x18 pixels, 4-bit, 180 bytes each,
  in the game's own order: 0 space, 1-10 digits, symbols, hiragana (あいうえお... own order), katakana, full-width
  A-Z a-z, punctuation, button icons (254 Circle, 255 Triangle, 256 Square, 257 Cross, 273 L, 274 R ...), then
  ~1,270 kanji in runs sorted by Shift-JIS code, and ~70 placeholder cells at the end (free).
  tools/glyphs.tsv = the table (0-296 by hand; kanji matched automatically by tools/fontmatch.py +
  tools/fontorder.py against Windows' Japanese fonts: a few kanji are still wrong; fix in tools/glyph_fixes.tsv).
  tools/fontsheet.py draws the font.
- tools/textscan.py -> work/messages.tsv (archive, offset, records, flags, text): 48,442 message copies;
  **5,559 distinct messages, ~9,300 lines, ~117,000 characters** (PS1 Iscandar: 158,000). Many copies are
  duplicates (DATA01 holds 38,613 copies of 1,509 texts: each battle file carries its own). Speaker names are
  separate small messages ("デスラー："). 55 record lists (DATA00 49, DATA11 6) use another texture (offsets not
  multiples of 180): to identify.
- First Dessler speech of the prologue: DATA11 $2200E0.. (also a one-line copy at DATA11 $2D00B310: log/recap?).

## Voices
- \VOICE\*.STR: headerless PS2 ADPCM, mono, **48 kHz** (24 kHz garbles Whisper's transcript), clips back to back
  (each ends with a frame flagged 1 then 7): D01 = 38 clips. tools/vag.py, tools/voice_split.py.
- Voice lines are in the script as text: D01 clips 0-5 (narration "時に、西暦2199年12月3日", 雪‼周囲のバリヤーは⁉ ...)
  all found (DATA11 $219AAD00.., plus one-line copies at DATA11 $2D30xxxx). With the prologue's on-screen speech,
  in-game voice is shown as text; no separate subtitles expected (milestone 11 checks every clip).

## Disc rebuild (milestone 1, 2026-12-03) - tools/ps2/isopatch.py
- The disc has ISO9660 and UDF 1.02 directories (UDF partition from sector 265; one File Entry per file with
  one extent). isopatch writes a file in place if it fits its sectors, else after the end of the image (old
  sectors zeroed), and updates both directories (UDF tags re-checksummed) and the volume sizes.
- Checked: unchanged rebuild = original MD5; DATA00 + DATA11 + SCEN_OP moved to the end (old copies blanked) ->
  opening movie, title and prologue text all play.

## Movies (\MOVIE\*.PSS)
- 640x480, 30 fps MPEG-2 + sound in private stream 1 ("SShd": PCM16 little-endian, 48 kHz stereo, 512-byte
  interleave; tools/ps2/pss.py, tools/movie_audio.py -> work/audio/movies/*.wav). 20 movies, 25.5 minutes.
- SCEN_OP (opening, 77 s) has staff credits burned in. SCEN_Y01 (74 s) is the "next time" trailer (次回予告)
  with burned-in Japanese titles (予告編, 暗黒星団帝国襲来!!, 請うご期待!!). Others sampled every 4 s: no text.
- Player: Sony's standard library MPEG player (sceMpeg callbacks at $162368.., data read $162AD8, setup $161F30).

## Movie player and subtitles (milestone 9, 2026-12-04) - tools/moviesubs.py
- FUN_001618d0 plays movie DAT_005f8ef8 (index in the path table at $5E8658: 0 SCEN_OP, 1-6 SCEN_A-F,
  7-16 REM_00-09, 17-18 REM_15/16, 19 SCEN_Y01) through FUN_00161f30. Script opcode 0x64 (handler
  FUN_00161998) starts movies; the REM_ flashbacks are started with a variable number (not found as constants).
- Extras > Movies > item 08 "Memory: 01" plays REM_00: an easy test route (jump disc screen:omake, then
  Down, Circle, 7x Down, Circle). The movie takes ~2.7 s to start after the press.
- Each frame: FUN_001686f8 decodes; FUN_00161b18 builds a GIF DMA chain (base DAT_005f8f08 = packet A, +0x1C300
  = packet B) of CNT + REF tags that upload the 640x480 CT32 picture (BITBLTBUF DBP 0 DBW 10; A at y 0, B at
  y 480 = GS page 150), ending in an END tag; FUN_00161ef8 kicks it (D2 chain, CHCR 0x105, call at $162248).
  Display: DISPFB FBP 0 / 0x96 alternately, DBY 16, 448 lines: rows 0..15 and 464..479 of each buffer are
  never shown. Frame count = calls to the kick, 30 a second.
- Hooks: $161F80 (`jal 0x162d18`, movie start) and $162248 (`jal 0x161ef8`, the kick). Our code replaces the
  END tag with a NEXT to our own packet: font upload, colours, drawing set-up, one sprite per letter.
- Free video memory without touching the game's: hidden rows. CT32 page = 64x32 px, so a hidden 16-row band is
  half of each page: blocks 8-15 and 24-31 of pages 140..149 (rows 464..479). A 4-bit texture with TBW 2 at
  TBP = page*32+8 uses exactly those blocks in its columns 0..63 (rows 0..63 -> 8-15, 64..127 -> 24-31, next
  128 rows -> next page): 64 x 1024 texels. Colours (16 x CT32): block 0 (rows 0..7).
- GS limits found the hard way: TW/TH at most 10 (1024); a 2048-tall texture draws nothing.
- Extra program block: a second PT_LOAD entry in the ELF header (room for it at 0x54) loaded at $605D00; the
  heap start moves after it ($10006C/$100074 SetupHeap argument, DAT_005ee3cc newlib sbrk pointer). Not at
  $605CC0: the start-up code's clearing loop also clears the 16 bytes at its end address.
- Heap: limit $1F00000 (SetupThread stack size 1 MB at the top); highest end seen $1DFB000 (during a movie,
  and after it). $1E00000-$1FF0000 was unused in every dump.

## PCSX2 test setup
- Private copy in captures\pcsx2 (PCSX2 2.8.2 portable, SCPH-70004 BIOS), **PINE port 28125**, hidden desktop
  "yamato_capture" (Headhunter uses 28123 / "hh_capture"). Settings written by tools/ps2/pcsx2_setup.py.
- tools/run.py OUTDIR STEPS...: invisible scripted runs (press, wait, shot, save, load, dump, peek, poke).
  Run Python as `python -X utf8 -I` (Japanese output); tools that need Pillow/numpy run without -I.
- Boot -> opening movie (SCEN_OP) -> Start -> title (state slot 1 = title screen, ~26 s after boot).
  Title menu: オプション / はじめから (New game) / つづきから (Continue); Circle confirms.
- New game: game's own English title card "SPACE BATTLESHIP YAMATO -THE REMINISCENCES FOR PLANET ISKANDALL-",
  a movie (REM/SCEN), then Dessler's voiced speech (dialogue box bottom-left, name prefix, typed out).
- Save states: slot 1 = title screen; slot 20 = prologue speech (loads and resumes correctly, checked). Slot 3
  (also mid-speech) gave only black screenshots when loaded right after boot, and one run's screenshots came
  out black at 1313x833: cause unknown; if a state misbehaves, make a fresh one.
- Timing of a scripted run varies by a few seconds between runs.

## Script language and scene jumps (milestone 4, 2026-12-04)
- Scripts: 4-byte-aligned instructions, byte 0 = opcode, handler table at $192400 (48 entries), called by
  $15AEE8 with (thread, instruction, local variables at $297220 + thread * $100). Byte 1 = sub-op. A signed
  byte argument < 0 means "variable N" (0x80 | N). Known: 0B 00 vv 00 imm = var = imm (0B 0B..: globals at
  $2A7420); 0C = compare and jump (0C 00 vv cc imm target); 05 00 = goto, 05 01 = call, 05 02 = return;
  10 00 vv 00 off = load the file whose entry is at script+off into slot var; 10 01 vv ii table = same from a
  table indexed by var ii; 1E 01 vv 00 mode = run the loaded script in slot var. Handlers decompiled with
  tools/re/ghidra_decompile.bat into out/ghidra/fn.
- Boot script DATA00 dat/system.dat (sector 0, referenced by the program): calls the memory-card check
  (mstart.dat), logo, opening movie, then the title (entry at +0x190 = title.dat).
- DATA00 dat/scena.dat = developers' scene player: var 0x8B = 0 (+0x04, value at +0x08), then plays entry
  [0x8B] of its 470-entry table (+0x60). Every story scene file except the 18 chapter files (_m) is in it.
- A hidden developers' menu exists (unreferenced DATA00 sector 1142: space battle / melee / cutscenes / model
  viewer, half-width katakana). Not needed.
- tools/jump.py: test disc whose title entry points at scena.dat with the chosen scene number. Checked:
  scenes 2 (a00_02_h, Dessler) and 100 (a04_09_s, Talan) open right after the opening movie (Start skips it);
  the scene repeats when it ends. Pointing mstart.dat instead gave a black screen (the card check is needed).
- docs/scenes.md has the jump number of every scene.

## Scene dispatcher (first notes, 2026-12-03; superseded above)
- DATA00 dat/scena.dat (sector 1203, 11 sectors, used size 0x5030) is a script that loads and runs one scene:
  it sets/tests script variable 0x8B, then `10 01 8A 8B <table>` picks an entry from the offset table at +0x60
  (430 offsets -> 28-byte entries `(11 << 24 | count), sector, name`, from +0x7B8): 0 = a00_00_s, 2 = a00_02_h,
  100 = a04_09_s, 200 = a10_07_s, 300 = d02_04_f, 400 = r00_162 ... and `1E 01 8A 00 0E` loads and runs it.
  Same command style as the PS1 chapter controllers (`10 00 9E 00 ENTRY`, `1D 02 9E 00`, `0E 00 00 00 MODE`).
- Plan for jumps: find where script variables live in memory (PINE), then set the scene number before scena.dat
  reads it (a memory poke: no disc change), or patch the default on test discs only.

## English text (milestone 3, 2026-12-04)
- Record fields checked by poking a live message: w4 = texture width read from the glyph cell (1/16 px, 0x120 =
  18 px), x0..x1 = width on screen; the cache's u for a cell is cell x + 1 px (runtime w6 = 0xB50 for cell 9),
  so glyph pixels are read from column 1 of the 20-px cell.
- Lines in the dialogue box: line 1 starts after the speaker name (x 0x5A0 for a 5-cell name), next lines at
  0x120, y steps 0x90; text appears letter by letter (one record at a time).
- English letters: tools/enfont.py draws ! to ~ from DejaVu Sans Bold 14 px into 94 unused font cells
  (1571-1637, 1520-1532, 1551-1553, 1063-1070; 170 cells are never used by any message) -> tools/enfont.json
  (cell, width). tools/entext.py makes records (word wrap, one record per letter, spaces = no record) and
  appends a message at the end of its scene file, repointing the file's offset-table word.
- Scene files are loaded into the game's heap (block header "C0 DE 75 00" right after the file in memory), sized
  by the reference's sector count, so a grown file just takes a bigger block (heap room: check in milestone 12).
- PCSX2 screenshots: the main (game list) window can appear before the game window and is bigger; picking the
  largest window gave black 1313x833 shots. pcsx2_ctl now picks the window whose title doesn't start "PCSX2".
- Checked: test disc with the font + Dessler's first line in English (appended, file grown 71 -> 74 sectors and
  moved): the line shows in the box, wraps over 3 lines, Japanese lines before/after unchanged
  (captures/m3/m3_line.png).

## Build and dialogue log (milestone 5, 2026-12-04)
- tools/catalog.py -> work/catalog.json: every font-letter message by sub-file (names used by several
  sub-files, e.g. dat/dummy.dat, are written name@sector), its layout, its offset-table word, its key (first
  place its Japanese text appears) and, in story scenes, its speaker (script: 0B 00 82 00 line, 0B 00 87 00
  name; table address in "28 02 vv 00 table"). 2,717 of 2,905 scene lines have a known speaker.
- The dialogue box holds 5 lines (checked with a 5-line English line). Dialogue rows wrap at 0x120*19.
- Chapter files aNN_m / dNN_m: chapter-end menu ("演出の全スキップが選択されました", 次に移る, 全セリフを読む,
  艦隊編成に移る) and the dialogue log: each scene line again, cut into one-row pieces (x 0x120, up to 0x2400),
  after a name piece without colon. tools/logmap.py links pieces to scene lines (1,569 of ~1,780; a00: all).
  The build pours each speaker block's English into its pieces and narrows a block evenly (down to 75%) when
  it has too few pieces (record screen width < texture width = narrower letters, checked readable).
- tools/jump.py can open a chapter file too (scena entry 0 pointed at it): a00_m shows the chapter-end menu.
- English text may use the game's own glyphs: {Circle} {Cross} {L} ... and any character of the font.
- Picture text still Japanese in the prologue: the character name captions (通信長 相原 義一 ...).

## Title screen (milestone 6, 2026-12-04) - tools/title.py, tools/sprites.py, tools/vrm.py
- dat/title.dat (DATA00) draws everything from vrm/taitoru.vrm. Its sprites are ready-made GS packets:
  TEX0 (2 words: TBP | TBW<<14 | PSM<<20 | TW<<26 | TH<<30 ; high word has the palette address CBP),
  "6 0", RGBA (4 words), then 4 vertices (u, v, 0, 0, x, y, 0, 1): u v in 1/16 texel, x y in 1/16 pixel.
  Still pieces use screen coordinates (640 x 448); animated ones are relative to an origin the animation
  moves (origin = still copy - relative copy, constant per letter). `tools/sprites.py SUBFILE [TBP]` lists them.
- taitoru.vrm entries 0-3 (and 14), "32-bit 128x64", really hold 4-bit 256x256 pictures (2W x 4H) in the
  usual PS2 4-bit swizzle (vrm.swz4_index; checked: unswizzle + swizzle gives the same bytes). GS addresses:
  entry 0 = 0x1AC0 (logo ヤマト, subtitle letters), 1 = 0x1B40 (subtitle letters, glow strips, menu words,
  宇宙戦艦), 2 = 0x1BC0 (copyright line pieces, credits), 3 = 0x1CC0 (menu frames). Palettes: 16-colour grey
  ramps (index 0 see-through; in some, index 15 too: keep letters at the original top index).
- Subtitle イスカンダルへの追憶: 10 letters x 3 layers: A solid (3 packets/letter: two still, palettes
  ..cc6/..ca6, one animated ..ca6), B outlined (1 packet), G two blurred strips (1b40 (2,2)-(252,58) on screen
  x131-381, (126,60)-(254,116) x381-509, y169-225). English: one line, cut into 10 pieces at the Japanese
  letters' columns (137..501), 28 px tall, placed in freed picture space (any of the 4 atlases), packets
  repointed; one vertical offset per layer (the Japanese layers differ per letter).
- Menu words (1b40): オプション (14,150)-(134,170), はじめから (136,150)-(254,170), つづき (66,128)-(136,148)
  + から (212,150) shared with はじめから. English pieces centred on 0 (the game centres the item there);
  Continue's から packet is made zero-width.
- Copyright line (y 395-413): (c) 1ac0 (192,236) x2, 東北新社 1bc0 (94,236), BANDAI 1bc0 (2,200), 2004
  1bc0 (102,200). We merge BANDAI+2004 into one piece (original pixels), move the line up 8 px and use the
  freed packet for "Translation by shadwolf-labs" at y 408-422.

## Crew captions (milestone 8, 2026-12-04) - tools/captions.py
- Prologue crew introductions (通信長 相原 義一 ...) are 4-bit pictures uen/opt_a00a/b/d.vrm (256x252, three
  captions each: caption k = rows 42k..42k+40 then its rest at rows 128+42k..; palette: index 0 white ..
  13 dark, 14/15 see-through; in opt_a00d 14 is opaque black) and uen/opt_a00c.vrm texture 1 (216x52, Shima).
  Drawn by packets in dat/a00_04_h.dat and a00_05_h.dat at GS 0x3540 (0x35C0 for opt_a00c); one packet set
  per picture loaded there, same rows. vrm files end their entry list with 0x1A (no count; vrm.parse fixed).
- Other text pictures found: uen/area_*.vrm (place cards, Japanese + the game's own English line),
  uen/e_title.vrm (the game's English card, kept: decision 6).

## Menus, fleet screen and battle files (2026-12-04, overnight)
- Heap (corrected 2026-12-07): 0x40-byte headers [next, prev, 0x80000000|data size (bit 31 = in use), tag];
  with our extra program block the chain starts at 0x627D40; the last block has next = 0 and runs to the sbrk
  top ($5EE3CC, 0x1B22000 in battle; 0x1E1D000 seen during the ending movie). Hard limit 0x1F00000.
  tools/heapcheck.py reads a dump (run.py dump:NAME, or "heap" in tools/live.py).
- Milestone 12 memory, English build, in battle (captures/m12/stages.txt): stages 1-9 reached a battle:
  free inside the heap 8.1-9.3 MB (worst: stage 8, 12.85 MB used) + 3.87 MB never claimed; letter cache at
  most 47/144. Translated battle files are all 9.19-9.50 MB (spa01 the biggest), so stages 10-17 (spa10-13,
  spd00-03) can't need more than ~0.3 MB beyond stage 1. On stage-jump discs stages 10+ don't reach the
  battle: e.g. stage 16's fleet screen ignores "Use This Fleet" (the jump disc lacks the ships the stage wants).
- Battle route on a stage:N jump disc, by eye (timings drift with loading; tools/live.py + screenshots is
  reliable): let the opening movie end (Start sometimes ignored), Start (Skip All) at the prologue text,
  wait ~3 s, Circle (Next; a press right as a box appears is ignored), Cross at SAVE, Start at the stage's
  story card, Circle (Organize Fleet), Circle (Use This Fleet), Cross at SAVE -> battle (first Comm Report).
- Comm Report sender line: the game packs the pieces ("Unit {1}", "Flagship", the ship name in quotes) by
  letter widths and drops our space records, so spaces vanished ("Unit1Flagship"Yamato""). Fix (build.py
  HARD_SHORT): in battle files, labels of up to 24 characters get their spaces as blank glyph-0 records
  ({_} in the script forces one anywhere). Checked: 'Unit 1 Flagship "Yamato"' (captures/review/m12).
  In the training battle: the battle file (spa01) is one block at 0x71C680 (data at +0x40), loaded whole;
  original 6.7 MB -> 13.5 MB free; with English 9.73 MB -> 10.5 MB free (captures/bt/battle*.ee).
- Battle files spaNN/spdNN: same ~2,200 messages each; tables relative to block starts: 0x2490D0,
  0x1A3CE0, 0x3E94E0 (spa01), plus small tables right before their messages: options menu copy (6 words at
  0x233770, base 0x225420), a 186-word set (base 0x4860E0), the training tutorial (41 words at 0x4A0F2C,
  base 0x4A0990 = start of the tutorial script). Table entries can point at EMPTY messages (end mark only,
  16 bytes), which the catalogue doesn't list: runs pass over them (catalog.EMPTY). 7 lines per battle
  file still have no pointer. At runtime the help line shown is held at 0x201AD4 (absolute address).
- Fleet screen (dat/organize.dat): the class-name panel ignores record x and packs letters by width, so
  spaces need a record (glyph 0 is blank: entext.SPACES, build.PACKED). Stat values sit at fixed x after
  each label (labels get ~3-4 Japanese letters). Map info draws letters larger.
- Menus with one Japanese line per row: build.per_line puts each English line at its Japanese line's x/y;
  a tab splits a row into columns at the Japanese gaps (build.line_segments).
- Save states remember where DATA files are on the disc: after a rebuild that moves files, old states
  black-screen when loading new data. Replay from power-on.
- Route to the first battle from power-on (run.py): ff:on wait:12 ff:off, Start, Start, Circle (New Game),
  Start + Circle (skip all), Cross (leave save), Circle, Circle, Start + Circle (skip chapter 1) -> fleet
  preview "Next" -> Circle -> Circle (use this fleet) -> save screen -> Cross ... -> battle intro.

## Words in pictures (milestone 8, 2026-12-04) - tools/picwords.py, tools/banners.py, tools/vrmsheet.py
- Menu screens load one .vrm each (load list inside the screen's sub-file: entries (0x01000000|sectors,
  sector, name)): organize.dat -> menyuu01, result.dat -> menyuu02, factory.dat -> menyuu03,
  mload/msave.dat -> menyuu04, every battle file (spa01-13, spd00-03, spx00-01) + default.dat -> menyuu00
  (on the disc twice: DATA01 sector 806 for default.dat, DATA02 sector 0 for the battles; same bytes).
- A vrm entry with id N is loaded at GS address 0x1AC0 + N*0x80 (title, fleet, battle screens agree).
  Word sheets are the "32-bit 128x64" entries (4-bit 256x256 inside). Battle sheet = menyuu00 entry 3
  (0x1C40); 0x1B40 has 通信報告, 0x1CC0 the options window heading.
- Pieces are ready-made packets in the screen sub-files (tools/sprites.py). picwords.py draws the English
  into the same rectangle (nothing moves); pieces drawn side by side with gaps (修 理, 攻 撃 範 囲) are
  joined: English in free sheet space (no pixels, no packet uses it in any file of the group), first
  packet stretched over the span, the others made zero-width. The battle sheets are nearly full: joined
  words may be narrower than the span (centred).
- Mission banners vrm/seyoa01-13, seyod00-03: one 4-bit 256x110 picture each, plain (not swizzled); line
  cut in two (rows 2-19 up to x 254, rows 28-45 from x 2); the game drops ~7 px at the cut (a space
  vanished), so banners.py cuts the English at a word space with 5 blank columns each side. The first
  part's start varies with the line length; how the game knows is not found, so the English stays inside
  the Japanese width.
- Results screen special bonus ヤマト魂/ガミラス魂 = whole words + single letters (animated) + blurred glow
  copies (picwords option blur=R).
- Story narration cards uen/story00-19.vrm (tools/cards.py): two packed 4-bit halves drawn side by side
  (texels 1..255 each, x 65-573, y 109-363), white text on black (index 0 brightest, 14 black), drawn
  additively over the scene (black = see-through on screen). Border texels must repeat the neighbouring
  column or a dotted seam shows. In d01_00_s (jump 290) the scene's packets use GS 0x2940/0x29C0 for the
  halves, i.e. this vrm's slots differ from the 0x1AC0 + id*0x80 rule by one slot (not needed by the tool).
- picwords also handles plain 4-bit sheets (psm 0x14, stored line by line): omake00.vrm entry 0 (GS 0x1AC0).
- tools/jump.py "screen:NAME" points the boot script's title entry at dat/NAME.dat (test discs only): works
  for omake (extras); gameover closes at once (needs battle state).
- Recap pages vrm/arasua00-12.vrm (load screen "story so far", tools/recaps.py): 640x448 page of six 8-bit
  tiles, two of them 8-bit 256x256 stored as 32-bit 128x128 (vrm.swz8_index, the usual 8-bit swizzle).
  Palette alpha bytes 0x80 = opaque. The anchor emblem is identical on all pages (clean copy rebuilt).
- Training manual pages uen/tuto00-09.vrm (tools/tutopages.py), shown in dat/a01_*_f.dat: sheets id 55/56
  at GS 0x35C0/0x3640 (one slot below the 0x1AC0 + id*0x80 rule); 12 palettes, CBP low byte = palette id - 0xC0;
  text = the sprites with palette 0x4ED (grey, 14/15 see-through), drawn 1:1 in one run per page; frame and
  icons use other palettes. Two-page scenes list the runs in reverse load order (a01_12: tuto02 then tuto03;
  a01_36: tuto08 then tuto09). The tool re-aims two packets as two columns (left from the taller free band),
  others zero-wide; a blank border round written areas avoids filtering streaks.
- Shared button sheet GS 0x37C0 (次へ "Next"): a copy in 12 vrms (sukippu, menyuu00-04, taitoru, omake00,
  chizu00, memori01); picwords.apply_shared redraws every matching copy (script/pictures/shared.tsv).
- Crew captions (uen/opt_a00*) are done by tools/captions.py (repositioned pieces), not picwords: check
  tools/captions.py before adding specs for the prologue.
- Grey 4-bit palettes come in two orientations: menus 0 = see-through ... 15 white; captions / つづく /
  briefing 0 = white ... 13 black, 14 see-through. picwords.inker picks by the region's commonest index.
- Reinforcement cards uen/engu*.vrm (128, one per joining unit, shown by dat/r00_NNN.dat): layout in
  tools/engu.py. Page = 508 x 128 card cut into two 256 x 128 halves (rows 0..127 / 128..255 of a packed 4-bit
  sheet); every r00 scene uses the same packets except r00_201 (three units, extra headings in engu209's tall
  banner). Index 0 = white, 15 (or 14) see-through.
- Most r00 files sit at the same disc place as a dat/dummy.dat entry; the catalogue files their messages
  under "dat/dummy.dat@SECTOR" (keys dummy@SECTOR:off). Untranslated-message checks must include them.
- Untranslated check (all catalogue messages with Japanese, after number patterns): only the dialogue-log
  rows of the chapter files (aNN_m, filled from the scenes by logmap at build time) remain.

### Staff credits in the movies
- SCEN_OP: the Japanese crawl scrolls left at 4.367 px per frame (262 px per 60 frames) in picture rows ~345-415;
  stitched: work/frames/op_strip_*.png (x in the strip = screen x + 4.367 * (file index), file index = frame + 1).
- SCEN_F: the roll starts ~220 s, scrolls up at exactly 1.5 px per frame (45 px per second), stops at frame
  ~12676 (422.5 s) with 制作 BEC at picture row 144 and 製作 Bandai 52 rows below it (fading in); the movie
  ends at ~12790. Stitched: work/frames/froll_*.png (strip row r = picture row + 1.5 * (frame - 6600)).
- Record word 5 (was 0) = upward scroll (1/16 px per frame). A record that scrolls up has its text and
  boxes shifted and clipped to rows 60..419 (STATE 68 = shift, 72/76 = clip rows; the kick resets them to
  0/0/480 before the bar boxes). MAXG raised to 640 (the roll shows up to ~500 letters).
- A text piece must stay under ~384 px when it starts at x 640: letters past screen x 1023 wrap to the left
  (x is masked to 11 bits); credit_items splits longer pieces.

## Voice clips: who plays them (milestone 11, 2026-12-04)
- 25 voice files (file table numbers 25-49: F00 E00-E03 A00-A13 D00-D03 N00 R00), 5,166 clips (split with
  tools/voice_split.py into work/audio/vall). A clip starts on a sector boundary: start sector =
  ceil(split offset / 2048) (the splitter's offsets end at the previous clip's last frame).
- Script command 0x63 (handler $160A98): 63 00 file idx | table offset  -> starts clip table[idx] =
  (sector, sector count) of the file via $1609C8 (refuses when a voice is playing, DAT_005f8dc8 != 0, or the
  clip is under 4 sectors: the 3-sector entries are silent placeholders). 63 03 file idx j | 0 | offset = the
  same from a table of tables. Bytes < 0 are script variables.
- Story scenes: each scene has one clip table; variable 0x1C (the clip number) goes up by one per voiced line
  and 0x1D holds the file, so every story voice belongs to a dialogue line (text on screen). Checked by
  table: all story files' clips are listed in scene tables except a few dozen leftovers (mostly where a scene's
  table entries start inside a split clip). work/voicescan.py.
- Battle voices ("comm report voices", switchable in the battle Options): E00-E03, 2,215 clips, played by
  dat/sbattle.dat with 63 03: base = file +0xEA0, offsets at +0xFCC (74 events), each event a list of
  (sector, count), one per speaker slot (32 for most events). work/btable.py resolves every entry to a clip.
  Only ~1 in 10 has a matching battle message (damage reports, ship lost); the rest (formation orders,
  turns, "enemy sunk!", weapon use, development finished) have no text anywhere in the game.
- Help line in the training battle: a message object at $2019A0 whose message pointer is $201AD4 (+0x134).
  Pointing it at another message shows that message at once, but its letters must first be loaded into the
  144-cell letter cache ($148250 per record: refcount + upload packet into the frame's packet list;
  $1484F8 releases). Message objects come from a pool ($1481E8), so the address may differ in other battles.
- Main loops (frame end): $104440, $1045A4, $15B6FC are `jal FlushCache` right after the frame's END tag
  is written (delay slot) - a place to run per-frame code that may still append packets.
- Training battle: no comm report voices (only tutorial dialogue from A01, shown as text).

## Battle subtitles (tools/battlesubs.py, 2026-12-04)
- Message objects: pool of 128 x 0x140 bytes at $1FFBA0 ($1481E8 allocates; word 0 = flags, 0 = free).
  +8 = letter count ($148548), +0x20/+0x24 = x, y (1/16 px), +0x130 = owning script thread, +0x134 =
  message (80-byte records). Script command 0x22 ($148580): sub 0 new object, 1 free (releases letters),
  2 set message, 3 load its letters ($148250 per record with (flags & 3) == 0, then a DMA "call" tag to
  $191A00), 4 release letters and clear +0x134.
- Letter cache: 144 cells, table at $295BA0 (key = glyph * 180, refcount); $148250 (key, record+0x18)
  finds or loads a letter (upload packet into the frame's list) and writes the record's u, v; $1484F8
  (key) releases. All English text together uses 109 different letters: English alone can't fill it.
- Help line (bottom of the battle screen): flags 3 (bit 1 = shown?) at x 0x2E0, y 0x1840. Slot 1 is a
  system help line at the same place (owner in .data); the battle's own comes later in the pool (slot 24
  in the training, 28 / 34 in others). Both shown during dialogue (slot 1 behind the dialogue box).
- Our code: VOICE_HOOK on the voice-start calls $160B2C/$160C14, TICK in place of the packet-pointer load
  before the END tag of the main loops ($10442C, $104590, $15B6E8; the delay slot `por a1,zero,zero` is
  redone at TICK's end). Swapping the help line's message keeps the cache balanced (checked: same refcounts
  before and after two back-to-back test lines).
- Battle stage: global 0x0F ($2A745C) is read by the battle script (sbattle.dat) to pick the map; at the
  first chapter's menu it is 1. Setting 2-5 there loads other maps but still the training mission; 6 gave
  a black screen. A real (non-training) battle hasn't been reached on a test disc yet.

## Narration subtitles (tools/narrsubs.py, 2026-12-13)
- Voice clips with no text on screen: narration. Title screen: F00 clip 18 (file 25, sector 7778). New Game
  starfield (scene a00_00_s): N00 clips 3-6 (file 48, sectors 413, 540, 674, 762). Seen with run.py
  watch:5f8ee8 (value = start sector, next word = file number).
- Shown with a text object of the game's pool, made from a copy of the system help line object (flags 3,
  owner 0x1A1650): $1481E8 gives a free slot (not marked: the caller writes the flags), freed by zeroing it
  ($182B54, as script command 0x22 sub 1). The title screen has no text objects of its own, yet one made
  this way is drawn there too. Object y: 8 = very top (title), 80 = just under the Skip All bar.
- Clock: COP0 Count (294.912 MHz) read each tick, so cue times are real time.
- Name clash found the hard way: battlesubs' constant NKEYS vs a label: moviesubs now refuses a name used twice.
- 2026-12-13: all clips in script/narration.json come from tools/narr_make.py (English + segment times; keys
  from the split clips). Story cards cover the Memory-mission narration (no line there). Dialogue-log rows that
  no scene line covers: script/log_rows.json, {file: {row offset: English}}, one row each (tools/build.py).
- Narration clips the game can play: tools/narr_usage.py (every play command + the clip number set right
  before it). N00 played: 0, 1, 3-9, 32-39, 42-49, 51-62, 95-102, 107-136; the rest are unused leftovers.
