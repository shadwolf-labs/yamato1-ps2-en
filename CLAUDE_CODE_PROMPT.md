# Uchuu Senkan Yamato: Iscandar e no Tsuioku (PS2) English fan translation

I'm not a programmer. I want an English fan translation of the Japanese PlayStation 2 game **Uchuu Senkan Yamato: Iscandar e no Tsuioku** (Bandai/BEC, October 2004, SLPS-25080), the first game of the PS2 Yamato trilogy. Handle it exactly the way we did my PS1 Yamato translations (Haruka naru Hoshi Iscandar, then Saraba and Eiyuu no Kiseki) and the PC Engine Yamato before them. It is a translation only, not a port: the result stays a PS2 game, distributed as a patch, with no gameplay changes or other modifications beyond what the translation needs. Games 2 and 3 of the trilogy come later, so build tools that can be reused for them.

## Where things are
- Disc image: `<projects folder>\Yamato PS2\Game 1\Uchuu Senkan Yamato Iscandar he no Tsuioku.iso` (3,612,278,784 bytes, plain 2048-byte-sector DVD ISO, 1,763,808 sectors). **Read-only. Never modify, move or rename it.** Work on copies. Check whether it matches the Redump dump of this game (the release patch must apply to the Redump image), and tell me if it doesn't.
- Put this game's project in `<projects folder>\Yamato PS2\Game 1\`, with the same folder layout and conventions as the PS1 Iscandar project. Games 2 and 3 are in `..\Game 2\` and `..\Game 3\`. Don't touch them yet.
- **PS1 Yamato project** (`<projects folder>\Yamato PSX\`): read its CLAUDE.md, NOTES.md, README.md, REVIEW_LOG.md, docs\ (PLAN, DECISIONS, GLOSSARY, progress, scenes) and tools\ first. Reuse its workflow, script format, review process, glossary, subtitle timing approach, captions/moviesubs tools, title-credit and release tools wherever they fit. PS1-specific parts (MIPS R3000 EXE patching, BIOS kanji font, PCSX-Redux) won't carry over directly. Copy what you need, don't edit that project.
- **PS2 tools from my Headhunter port** (`<projects folder>\Headhunter\headhunter-enhanced\`): read its CLAUDE.md and docs\CAPTURE.md. Reuse:
  - `tools\ps2\`: ps2disc.py (reads the ISO), disc_inventory.py, ps2elf.py, pss.py (PSS movies), vag2wav.c, pine.py (PCSX2 memory/save states over PINE), pcsx2_setup.py and pcsx2_ctl.py (PCSX2 running on a hidden desktop, keys sent to its window, window-only screenshots), gsmem.py, dmachain.py
  - `tools\capture\hidden_desktop.py`, `tools\re\` (Ghidra scripts), and `devtools\` (Ghidra 12.1.4 and JDK 21)
  - its private PCSX2 copy setup in `captures\pcsx2` (PCSX2 2.8.2, portable, SCPH-70004 BIOS, PINE on port 28123). Make a separate copy for this project, with its own PINE port, so the two never clash. My own PCSX2 (`D:\pcsx2-v2.0.2-windows-x64-Qt`) and its settings in Documents must never be touched.
  Copy these into this project and don't modify the Headhunter repo.
- Voice transcripts: Subtitle Edit with Faster-Whisper-XXL (large-v2, `--vad_filter False`) in `<projects folder>\SubtitleEdit-Windows-x64`, as in the PS1 projects.

## What we already found (a first pass, so verify it)
- Volume ID `PS2_YAMATO_A`, boot program `SLPS_250.80` (5.25 MB ELF), SYSTEM.CNF VER 1.05, NTSC. 68 files. Sound modules EZADPCM/EZMIDI/MODHSYN etc. plus IOPRP24.IMG.
- `\MOVIE\`: 20 PSS movies (MPEG-2 video with PS2 ADPCM audio). REM_00-09, REM_15, REM_16 (probably "reminiscence" flashbacks), SCEN_A-F, SCEN_OP, SCEN_Y01. SCEN_F alone is 520 MB. These are probably voiced cutscenes that need subtitles.
- `\VOICE\`: 27 .STR streams (A00-A13, D00-D03, E00-E03, F00, N00, R00; 4-106 MB each), probably in-game spoken dialogue. They need subtitles too, if the game shows no text for them.
- `\DATA\`: DATA00 (25 MB), DATA01 (129 MB, starts with an "IECSsreV" header, a Sony sound bank), DATA02 (25 MB, starts with "VM01"), DATA11 (758 MB), DATA20 (174 MB).
- **No plain Shift-JIS dialogue** was found in the ELF or in the first 24 MB of any DATA file (only graphics noise). So the script is compressed, packed, or uses its own character codes, like the PS1 games. Find where the game draws a dialogue character (PCSX2 debugger/PINE plus Ghidra) and work out the real text format and font from there. Don't assume the PS1 games' format: those games were made by the same studio (BEC), but this is a new engine.
- The disc is 3.6 GB on a 4.7 GB DVD, so there's roughly 1 GB of room if files have to grow (e.g. re-encoded movies). Find out whether the game reads files through the ISO directory or by hard-coded sector numbers before moving anything.

## How I want it done (same preferences as my earlier Yamato translations)
- Translate all text: dialogue, menus, battle and status text, tutorials, save names and graphics containing Japanese text. Subtitle every voiced cutscene and any other spoken dialogue. No subtitles or title card for theme songs.
- Story: this game adapts the New Voyage (Aratanaru Tabidachi) film. Follow the Star Blazers dub's wording where a scene matches it. Keep the villain's name as Dessler. Use "Cosmo DNA" for the radiation remover. Countdown captions read "Only N days remain". Start from the PS1 Iscandar glossary (`Yamato PSX\docs\GLOSSARY.md`) and keep names and terms consistent with it, adding this game's new characters and terms.
- Don't move subtitles to a different spot on screen. If ours overlap the game's own captions, put a black box behind our text.
- Add "Translation by shadwolf-labs" on the title screen, as before. The English title for the title screen is something I'll decide: propose options (e.g. "Reminiscences of Iscandar").
- It must work on a real PS2 (a burned disc and the usual disc-loading methods), not just in PCSX2. Keep original-hardware timing, memory and disc-reading limits in mind.
- PCSX2 automation must stay invisible: hidden desktop, screenshots of the emulator window only, never take focus or bring a window to the front (as in Headhunter).
- Testing and review: give me on-demand jumps to each cutscene (debug menu, memory pokes or save states) so I review the cinematics first, then gameplay dialogue. No more than two scenes per review viewing. Batch fixes so I review all pending changes for a group of scenes at once.
- Release: when I say the game is done, package it like the earlier Yamato releases: a public GitHub repo under shadwolf-labs (I'll confirm the name), xdelta patches against the Redump image, a README and title-screen screenshots, released as v1.0. Never commit game data or extracted assets.

## How to work with me
- Plain English, no jargon unless you explain it. Short reports, and say clearly what you need from me.
- For decisions: the options, what each means for the game, and your recommendation with reasons.
- When I have to do something myself, one step at a time, waiting for me to confirm.
- Never claim something works without proof (screenshots or a test run). Say when something is a guess.
- Commit to git after each working step. Ask before anything that can't be undone, including pushing to GitHub.

## First steps
1. Read the PS1 Yamato project and the Headhunter PS2 tools. Summarize what carries over directly and what needs new work.
2. Set up the project folder, git (game data ignored), this project's own PCSX2 copy, and confirm the game boots and can be screenshotted invisibly.
3. Find the text: confirm the encoding, compression and container format, the font, and where the program draws text. Dump the full script with file and offset references and estimate its size (lines and characters).
4. Check the movies and VOICE streams for speech, and give me the realistic options for subtitling PSS movies (e.g. re-encoding with burned-in subtitles vs. drawing them in-game) with your recommendation.
5. Write docs/PLAN.md (small numbered milestones, each giving me something I can see in the emulator, plus a numbered list of decisions you need from me with recommendations), CLAUDE.md (under one page: what this is, that I'm not a programmer and how to talk to me, ground rules, folder layout), and docs/progress.md (finished, learned, didn't work, next step; update it at the end of every task without being asked, and put that rule in CLAUDE.md).
6. Add to CLAUDE.md: when working unattended, don't stop to ask. Take the option most consistent with PLAN.md and my decisions, log it in docs/DECISIONS.md with how to reverse it, note anything only I can decide in progress.md, and move on.

Don't translate or patch anything yet. Commit, then give me a short summary and the decisions you need from me.
