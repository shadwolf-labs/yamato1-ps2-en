#!/usr/bin/env python3
"""
Story narration cards (milestone 8): uen/story00-19.vrm, white text on black, shown full page in the story.

Each card is two "32-bit 128x64" entries that hold 4-bit 256x256 pictures (vrm.decode_packed4); the scene
files draw them side by side, texels 1..255 of each (e.g. dat/d01_00_s.dat: x 65-319 and 319-573, y 109-363),
so a card is 508 x 254 on screen. story04b holds two cards (entries 0+1, 2+3). Palette: index 0 = brightest
(247), 14 = black (the background), 15 see-through (unused).

  python -X utf8 tools/cards.py [--preview OUT.png]       (Pillow + numpy: no -I)
  from cards import apply; apply(archives)                in tools/build.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import picwords  # noqa: E402
import vrm  # noqa: E402

TTF = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-BoldOblique.ttf")
CARD_W, CARD_H = 508, 254
PX = 15                 # letter size
LINE = 23               # line spacing
GAP = 12                # extra space for a blank line (paragraph)
MAX_W = 496

# one entry per card, in the order of the file's picture pairs; lines as on the card ("" = paragraph break)
TEXT = {
    "uen/story00.vrm": ["Diving into the sea of organic aqua regia:\n"
                        "a desperate plan to fire the Wave-Motion Gun into the magma...\n\n"
                        "The Wave-Motion Gun's tremendous blast shakes the planet\n"
                        "and stirs the magma to life..."],
    "uen/story01.vrm": ["Countless volcanoes sleeping underground erupt,\n"
                        "and magma floods the inner shell of planet Gamilas...\n\n"
                        "The spewing magma swirls and spreads,\n"
                        "swallowing up the cities..."],
    "uen/story02.vrm": ["There, the cities were no more...\n"
                        "There, civilization no longer existed...\n"
                        "There was nothing but ruins\n"
                        "and a raging sea of magma...\n\n"
                        "A victory won by taking every life...\n\n"
                        "\"It was a sad victory,\"\n"
                        "reads the ship's log of the time."],
    "uen/story03.vrm": ["After a long voyage of 148,000 light-years,\n"
                        "the Yamato reached a place where,\n"
                        "beneath a divinely shining star,\n"
                        "two planets awaited them...\n\n"
                        "Iscandar, the planet they were bound for,\n"
                        "and its twin, the enemy's home world:\n"
                        "the planet Gamilas..."],
    "uen/story04b.vrm": ["In time, the Gamilas Empire,\n"
                         "ready to fight for its homeland,\n"
                         "caught the Yamato in a cloud of ferromagnetic ferrite\n"
                         "and drew it deep into the planet...\n\n"
                         "Down into a hell of drifting sulfur gas\n"
                         "and raging seas of acid...",
                         "The date: May 1, 2200...\n\n"
                         "A battle that would go down in the records\n"
                         "as \"the Battle for the Gamilas Homeland\"..."],
    "uen/story06.vrm": ["The year: 2199...\n\n"
                        "Gamilas planet bombs had exposed the Earth\n"
                        "to deadly radioactive contamination,\n"
                        "and mankind faced extinction..."],
    "uen/story07.vrm": ["To obtain the radiation remover \"Cosmo DNA,\"\n"
                        "the Space Battleship Yamato set out\n"
                        "onto the great ocean of space...\n\n"
                        "To shorten its 148,000-light-year voyage,\n"
                        "it was about to make its first warp test\n"
                        "in Earth orbit..."],
    "uen/story08.vrm": ["And so, the Yamato made\n"
                        "the first warp in human history...\n\n"
                        "It was the starting point\n"
                        "of a voyage of 148,000 light-years...\n"
                        "and the beginning of the many trials\n"
                        "that fate held for the ship called Yamato..."],
    "uen/story09.vrm": ["The date: October 10, 2199..."],
    "uen/story10.vrm": ["To obtain the radiation remover \"Cosmo DNA,\"\n"
                        "the Space Battleship Yamato sailed on\n"
                        "toward Iscandar, 148,000 light-years away...\n\n"
                        "But with the Magellanic Cloud before them,\n"
                        "they were about to face their strongest enemy yet..."],
    "uen/story11.vrm": ["His name was General Domel...\n\n"
                        "Victor of countless battlefields,\n"
                        "a Gamilas hero who had never lost a battle,\n"
                        "and supreme commander of the invasion of the galaxy..."],
    "uen/story12.vrm": ["The date: March 16, 2200...\n\n"
                        "The battle remembered as\n"
                        "\"the Battle of the Rainbow Star Cluster\"..."],
    "uen/story13.vrm": ["The Yamato survived Domel's lightning tactics\n"
                        "with the instant matter transporter...\n\n"
                        "But Domel, his carriers lost and his defeat certain,\n"
                        "latched onto the third bridge under the Yamato\n"
                        "and resolved to blow himself up..."],
    "uen/story14.vrm": ["In this battle,\n"
                        "the Yamato lost many of its crew.\n\n"
                        "The words spoken at the space funeral\n"
                        "by the Yamato's captain, Juzo Okita,\n"
                        "remain in the Yamato's log to this day..."],
    "uen/story15.vrm": ["\"To all the brave men who gave their lives for Earth...\n"
                        "Your hearts will live again in ours\n"
                        "and become the strength of Earth's tomorrow.\n"
                        "We will never forget you...\"\n"
                        "he said..."],
    "uen/story16.vrm": ["What did the stars of the Rainbow Star Cluster think,\n"
                        "watching the Yamato and Gamilas fight to the death...?\n"
                        "The beautiful stars shone on\n"
                        "as if nothing had happened...\n\n"
                        "The date: March 16, 2200..."],
    "uen/story17.vrm": ["The date: December 3, 2199...\n\n"
                        "Having left the solar system, the Yamato\n"
                        "was crossing the region of Alpha Orionis\n"
                        "to escape the Orion Arm and leave the galaxy..."],
    "uen/story18.vrm": ["And so, the Yamato and its crew\n"
                        "slipped through the fearsome trap of Alpha Orionis...\n\n"
                        "But even so..."],
    "uen/story19.vrm": ["But... the hard voyage that beset the Yamato\n"
                        "was wearing down, moment by moment,\n"
                        "the body of Juzo Okita, its captain\n"
                        "and the father of the Yamato family...\n\n"
                        "The date was December 3, 2199..."],
}


def render_card(text):
    """-> float array (CARD_H, CARD_W) 0..1: the lines centred, the block centred top to bottom."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(TTF, PX * 8)
    lines = text.split("\n")
    height = sum(GAP if not l else LINE for l in lines)
    y = (CARD_H - height) // 2
    out = np.zeros((CARD_H, CARD_W), dtype=np.float32)
    cap = font.getbbox("H")
    for l in lines:
        if not l:
            y += GAP
            continue
        box = font.getbbox(l)
        big = Image.new("L", (box[2] - box[0] + 16, LINE * 8), 0)
        ImageDraw.Draw(big).text((8 - box[0], (LINE * 8 - (cap[3] - cap[1])) // 2 - cap[1]), l, font=font, fill=255)
        w = big.width / 8
        sq = min(1.0, MAX_W / w)
        small = np.asarray(big.resize((max(1, int(w * sq)), LINE), Image.LANCZOS), dtype=np.float32) / 255
        x = (CARD_W - small.shape[1]) // 2
        out[y:y + LINE, x:x + small.shape[1]] = np.maximum(out[y:y + LINE, x:x + small.shape[1]], small)
        y += LINE
    return out


def apply(a, preview=None):
    shots = []
    for name, pages in TEXT.items():
        d = bytearray(a.read(name))
        tex, pals = vrm.parse(bytes(d))
        pal = [p for p in pals if p["w"] * p["h"] == 16][0]
        bright = np.array([c[0] for c in vrm.colours(bytes(d), pal["off"], 16)[:15]], dtype=np.float32)
        sh = picwords.sheets(bytes(d))
        halves = sorted(sh)
        assert len(halves) == 2 * len(pages), name
        for k, text in enumerate(pages):
            card = render_card(text)
            idx = np.abs(card[..., None] * 247 - bright[None, None, :]).argmin(axis=2).astype(np.uint8)
            # each half shows texels 1..255; the game's filtering also reads the border texels, so they
            # repeat the neighbouring card column / row (a dotted seam otherwise: captures/m8/ssheet.png)
            pad = np.pad(idx, 1, mode="edge")                       # (256, 510)
            for h in range(2):
                img = sh[halves[2 * k + h]][1]
                img[:, :] = pad[:, h * 254:h * 254 + 256]
            shots.append(idx)
        for tbp, (t, img) in sh.items():
            packed = vrm.swizzle4(img.flatten().tolist(), 256, 256)
            d[t["off"]:t["off"] + len(packed)] = packed
        a.replace(name, bytes(d))
    if preview:
        from PIL import Image
        lv = np.array([247, 243, 238, 229, 220, 207, 194, 174, 157, 137, 114, 84, 58, 30, 0, 0], dtype=np.uint8)
        Image.fromarray(np.vstack([lv[s] for s in shots])).save(preview)
    return sum(len(p) for p in TEXT.values())


def main(argv):
    from archive import Archives
    prev = argv[argv.index("--preview") + 1] if "--preview" in argv else None
    print(apply(Archives(), prev), "story cards")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
