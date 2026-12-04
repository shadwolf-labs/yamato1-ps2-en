#!/usr/bin/env python3
"""
"Story so far" pages on the load screen (milestone 8): vrm/arasua00-12.vrm, one per save point, loaded by
dat/mload.dat. Each page is a full-screen 640 x 448 picture: white text (dark rim) over an anchor emblem.

Layout (dat/mload.dat sprites at +0x4DBC0): six 8-bit tiles, one 256-colour palette (entry 0):
  entry id 0: 256x256 (stored as 32-bit 128x128, see vrm.swz8_index)  texels 2..252 x 2..252  -> x 2, y 2
  id 2: same kind, texels 4..252 x 2..252 -> x 252, y 2      id 4: 144x256 plain, 4..142 x 2..252 -> x 500, y 2
  id 6: 256x200 plain, 2..252 x 4..198 -> x 2, y 252          id 8: 4..252 x 4..198 -> x 252, y 252
  id 10: 144x200 plain, 4..142 x 4..198 -> x 500, y 252
The emblem is the same on every page, so a clean copy is rebuilt from all 13 pages (each pixel averaged
over the pages where no text covers it). The English page gets a new palette (colours 1..255; 0 = see-through).

  python -X utf8 tools/recaps.py [--preview DIR]      (Pillow + numpy: no -I)
  from recaps import apply; apply(archives)          in tools/build.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import vrm  # noqa: E402

TTF = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-BoldOblique.ttf")
W, H = 640, 448
LAYOUT = [(0, (2, 2, 252, 252), (2, 2)), (2, (4, 2, 252, 252), (252, 2)), (4, (4, 2, 142, 252), (500, 2)),
          (6, (2, 4, 252, 198), (2, 252)), (8, (4, 4, 252, 198), (252, 252)), (10, (4, 4, 142, 198), (500, 252))]
NAMES = ["vrm/arasua%02d.vrm" % i for i in range(13)]
PX, LINE, GAP, MAX_W, TOP = 14, 21, 9, 604, 60      # letter size, line step, paragraph gap, width, block top

TEXT = [
    # 00
    "About a month after the war with the White Comet Empire...\n"
    "the Gamilas forces led by Dessler were crossing the jet-black void,\n"
    "bound for their home world, planet Gamilas...\n\n"
    "Meanwhile, in the solar system, still recovering from the last war,\n"
    "the fight against the Comet Empire remnants on the eleventh planet\n"
    "went quietly on...\n"
    "Then the Yamato, joined by a new crew, set out straight for Jupiter\n"
    "to take part in the operation against the Comet Empire remnants:\n"
    "Operation Thunder King...\n\n"
    "The year: 2201...\n"
    "The new voyage of the Yamato and Gamilas begins...",
    # 01
    "On its way to Jupiter, the Yamato stopped at the asteroid belt\n"
    "beyond the orbit of Mars to train its new crew...\n\n"
    "After hard training, carrying a new crew torn between fear and hope,\n"
    "the Yamato set out again for Jupiter to prepare Operation Thunder King...\n"
    "But they had no way of knowing yet\n"
    "that far across the stars,\n"
    "the planet of their friends was facing a crisis...",
    # 02
    "What Dessler found on reaching planet Gamilas\n"
    "was his home world, ravaged and stripped\n"
    "of its energy resource, Gamilasium,\n"
    "and a mysterious fleet surrounding it...\n\n"
    "Burning with rage, Dessler scattered the enemy fleet, but a giant\n"
    "enemy ship loaded with condensed Gamilasium ran out of control\n"
    "and blew planet Gamilas to pieces...\n\n"
    "And so, with the balance of the twin planets lost,\n"
    "Iscandar left its orbit\n"
    "and began to fall\n"
    "toward its sun, Sanzar...!!",
    # 03
    "Joining up with the fleet from Ganymede Base,\n"
    "the Yamato set out to destroy the Comet Empire remnants\n"
    "based around Saturn.\n"
    "But the enemy suddenly invaded Jupiter's space and struck Ganymede Base.\n"
    "Far from where it had planned, the Yamato\n"
    "was forced to launch Operation Thunder King early...\n"
    "In the end the Yamato won a narrow victory,\n"
    "but the crew could not help being troubled\n"
    "by the reckless actions of the new recruit Kitano...",
    # 04
    "Dessler's fleet, chasing the falling Iscandar,\n"
    "was attacked by a mysterious black fleet!!\n"
    "Planning to wipe them out at one stroke with the Dessler Gun,\n"
    "Dessler hid in the wreckage of his mother planet Gamilas and fought on...\n\n"
    "But at this rate Iscandar would fall into its sun,\n"
    "and Starsha and Mamoru Kodai, left in Mother Town,\n"
    "would burn up with it...\n"
    "To stop Iscandar's fall and obtain supermassive matter,\n"
    "Dessler sent his trusted General Taran\n"
    "on a journey to the ruins of the Sapphire Front...",
    # 05
    "From 148,000 light-years away came an urgent message\n"
    "from their friend Dessler: Iscandar was in danger...\n"
    "Holding back their impatience, the Yamato pressed on to Saturn...\n"
    "There they found the wrecks of the Defense Force fleet,\n"
    "left unburied since the all-out war\n"
    "against the Comet Empire...\n\n"
    "Then, picking up a signal sent from the moon Titan,\n"
    "the Yamato beat off the attacking enemy\n"
    "and rescued Earth Defense Force engineer Toshiro Oyama...\n\n"
    "With the Yukikaze, repaired and rebuilt by Oyama, back from the past,\n"
    "the Yamato took on its new mission: to save Iscandar...!!",
    # 06
    "The edge of the Magellanic Cloud... the ruins of the Sapphire Front...\n"
    "To make the micro black hole\n"
    "that would stop Iscandar,\n"
    "General Taran began collecting supermassive matter...\n"
    "Enduring the long years of humiliation,\n"
    "and fighting off the enemy alongside the allies who rushed to join him,\n"
    "Taran went on collecting supermassive matter...\n\n"
    "Meanwhile, in the solar system, the Yamato, now able to super-warp\n"
    "thanks to technology brought by Dessler, was about to set out\n"
    "for the Sanzar system, 148,000 light-years away...!!",
    # 07
    "What the Yamato found on reaching Alpha Orionis\n"
    "was a mysterious black fleet clinging like parasites to Betelgeuse,\n"
    "devouring its energy.\n"
    "At this rate the star would go hypernova, and the shock\n"
    "would put even the solar system in danger of destruction...!!\n\n"
    "Sensing that this fleet was the same enemy that had attacked Iscandar,\n"
    "the Yamato beat it\n"
    "and saved Alpha Orionis from collapse...\n"
    "And the one who made it possible, to everyone's surprise,\n"
    "was the engineer they had written off: Tasuke Tokugawa...",
    # 08
    "General Taran returned to the Sanzar system with the supermassive matter...\n\n"
    "But Iscandar had moved into an even closer orbit,\n"
    "and was about to collide with Astal, the fifth planet...!!\n\n"
    "To save Iscandar from being destroyed in a collision of planets,\n"
    "Dessler resolved, in tears, to destroy Astal...\n"
    "And now, through the micro black hole control\n"
    "that is the pride of Gamilas,\n"
    "Iscandar's fall was stopped...!!",
    # 09
    "The Rainbow Star Cluster, where they once fought General Domel to the death...\n"
    "Waiting for the Yamato and its crew when they arrived there was a\n"
    "surprise attack by a fleet of huge carriers and swarms of carrier planes...!!\n\n"
    "Endless enemy planes, dark gas that blinded them...\n"
    "Hardship after hardship struck the new crew.\n"
    "And when the battle was over,\n"
    "there they stood, grown a size larger\n"
    "as space warriors, and as people...!!",
    # 10
    "Iscandar had stopped falling into its sun, Sanzar...\n"
    "But the enemy kept up the pursuit and attacked again!!\n"
    "To protect Mother Town, Dessler staked his own life\n"
    "and began a descent into Iscandar's atmosphere...\n"
    "The Gamilas ships struggled against the enemy attacking from behind.\n"
    "But at the critical moment...\n"
    "there appeared the Cosmo Zero, flown by Susumu Kodai!!\n"
    "The Yamato... the long-awaited Yamato had crossed 148,000 light-years\n"
    "and arrived at Iscandar!!",
    # 11
    "Faced with the Yamato's arrival, the enemy halted its attack on Iscandar\n"
    "and gathered its fleet...\n"
    "Leaving Mother Town's defense to Yamamoto and the others,\n"
    "the Yamato's crew fought on without the Cosmo Tigers, and after a hard\n"
    "battle, at last sank the giant battleship Pleiades!!\n\n"
    "But... a huge black shadow blew even that victory away...\n"
    "Golba, the dreaded automated fortress led by Meldarz,\n"
    "supreme commander of the Magellanic Front,\n"
    "appeared before them...!!",
    # 12
    "With the giant enemy Golba before them, the time had come\n"
    "for the two forces of Earth and Gamilas to fight side by side!!\n"
    "The allied force slipped past the mighty Golba's main gun\n"
    "and the relentless attacks of its attack craft.\n"
    "Seeing that their attacks had no effect, Dessler rammed his own ship\n"
    "into Golba's main gun and told the Yamato to fire on them both...\n"
    "But just as the Wave-Motion Gun was about to fire...\n"
    "it was stopped by none other than Starsha herself.\n\n"
    "...Can Iscandar really be saved...!?\n"
    "...Is there any way to stand against Golba itself,\n"
    "which no attack can harm...!?\n\n"
    "Now, the last battle begins!!",
]


def tiles(d):
    tex, pals = vrm.parse(d)
    T = {t["id"]: t for t in tex}
    out = {}
    for i, _, _ in LAYOUT:
        t = T[i]
        if t["psm"] == 0:
            raw = vrm.unswizzle8(d[t["off"]:t["off"] + t["w"] * t["h"] * 4], 256, 256)
            out[i] = (t, np.frombuffer(raw, np.uint8).reshape(256, 256))
        else:
            out[i] = (t, np.frombuffer(d[t["off"]:t["off"] + t["w"] * t["h"]], np.uint8).reshape(t["h"], t["w"]))
    return out, pals[0]


def page(d):
    """-> RGBA array (H, W, 4)."""
    ts, pal = tiles(d)
    colours = np.array(vrm.unswizzle(vrm.colours(d, pal["off"], 256)), dtype=np.uint8)
    img = np.zeros((H, W), np.uint8)
    for i, (u0, v0, u1, v1), (x0, y0) in LAYOUT:
        img[y0:y0 + v1 - v0, x0:x0 + u1 - u0] = ts[i][1][v0:v1, u0:u1]
    return colours[img]


def clean_background(pages):
    """The emblem without text: each pixel averaged over the pages where no text is near it."""
    from PIL import Image, ImageFilter
    st = np.stack(pages).astype(np.float32)
    rgb = st[..., :3]
    white = (rgb.min(-1) > 150) & ((rgb.max(-1) - rgb.min(-1)) < 60) & (st[..., 3] > 0)
    masks = np.stack([np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
                      for m in white])
    w = (~masks).astype(np.float32)[..., None]
    cnt = w.sum(0)[..., 0]
    bg = (st * w).sum(0) / np.maximum(cnt, 1)[..., None]
    known = cnt > 0
    for _ in range(200):                    # the few pixels covered on every page: from their neighbours
        if known.all():
            break
        acc, n = np.zeros_like(bg), np.zeros(bg.shape[:2], np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(bg, (dy, dx), (0, 1)) * k[..., None]
            n += k
        new = ~known & (n > 0)
        bg[new] = acc[new] / n[new][..., None]
        known |= new
    bg[..., 3] = np.where(bg[..., 3] > 127, 255, 0)
    return bg


def render(text):
    """-> (text, rim) float arrays (H, W) 0..1."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    font = ImageFont.truetype(TTF, PX * 4)
    lines = text.split("\n")
    height = sum(GAP if not l else LINE for l in lines)
    y = max(8, TOP + (H - 2 * TOP - height) // 2)
    out = np.zeros((H, W), np.float32)
    cap = font.getbbox("H")
    for l in lines:
        if not l:
            y += GAP
            continue
        box = font.getbbox(l)
        big = Image.new("L", (box[2] - box[0] + 8, LINE * 4), 0)
        ImageDraw.Draw(big).text((4 - box[0], (LINE * 4 - (cap[3] - cap[1])) // 2 - cap[1]), l, font=font, fill=255)
        w = big.width / 4
        sq = min(1.0, MAX_W / w)
        small = np.asarray(big.resize((max(1, int(w * sq)), LINE), Image.LANCZOS), np.float32) / 255
        x = (W - small.shape[1]) // 2
        out[y:y + LINE, x:x + small.shape[1]] = np.maximum(out[y:y + LINE, x:x + small.shape[1]], small)
        y += LINE
    assert y <= H - 4, "recap text too long: %r" % text[:40]
    rim = np.asarray(Image.fromarray((out * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
                     .filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
    return out, np.clip(rim * 1.6, 0, 1)


def compose(bg, text):
    t, rim = render(text)
    rgb = bg[..., :3] * (bg[..., 3:] > 0)
    rgb = rgb * (1 - rim[..., None])                        # dark rim
    rgb = rgb * (1 - t[..., None]) + 250 * t[..., None]      # white text
    alpha = np.where((bg[..., 3] > 0) | (rim > 0.3) | (t > 0.1), 255, 0)
    return np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)


def quantize(rgba):
    """-> (index image, 256 RGBA colours): index 0 see-through, the rest from the picture."""
    from PIL import Image
    opaque = rgba[..., 3] > 0
    im = Image.fromarray(rgba[..., :3]).quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    idx = np.asarray(im, np.uint8).astype(np.uint16) + 1
    idx[~opaque] = 0
    pal = np.array(im.getpalette()[:255 * 3], np.uint8).reshape(-1, 3)
    pal = np.vstack([pal, np.zeros((255 - len(pal), 3), np.uint8)]) if len(pal) < 255 else pal
    colours = [(0, 0, 0, 0)] + [(int(r), int(g), int(b), 255) for r, g, b in pal]
    return idx.astype(np.uint8), colours


def write(d, idx, colours):
    d = bytearray(d)
    ts, pal = tiles(bytes(d))
    for i, (u0, v0, u1, v1), (x0, y0) in LAYOUT:
        t, cur = ts[i]
        h, w = cur.shape
        ys = np.clip(np.arange(h) - v0 + y0, 0, H - 1)      # whole tile, edges repeat the page's neighbours
        xs = np.clip(np.arange(w) - u0 + x0, 0, W - 1)
        tile = idx[ys[:, None], xs[None, :]]
        if t["psm"] == 0:
            raw = vrm.swizzle8(tile.reshape(-1).tolist(), 256, 256)
        else:
            raw = tile.tobytes()
        d[t["off"]:t["off"] + len(raw)] = raw
    clut = vrm.unswizzle(colours)            # the same swap both ways
    for k, (r, g, b, a) in enumerate(clut):
        d[pal["off"] + 4 * k:pal["off"] + 4 * k + 4] = bytes((r, g, b, (a + 1) // 2))
    return bytes(d)


def apply(a, preview=None):
    datas = [a.read(n) for n in NAMES]
    bg = clean_background([page(d) for d in datas])
    for k, (name, d) in enumerate(zip(NAMES, datas)):
        rgba = compose(bg, TEXT[k])
        idx, colours = quantize(rgba)
        new = write(d, idx, colours)
        a.replace(name, new)
        if preview:
            from PIL import Image
            im = Image.new("RGBA", (W, H), (20, 20, 40, 255))
            im.alpha_composite(Image.fromarray(page(new)))
            im.convert("RGB").save(os.path.join(preview, "recap_%02d.png" % k))
    return len(NAMES)


def main(argv):
    from archive import Archives
    prev = argv[argv.index("--preview") + 1] if "--preview" in argv else None
    print(apply(Archives(), prev), "recap pages")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
