#!/usr/bin/env python3
"""
Writes script/narration.json from the English below: for each clip, its Japanese segments (times from the
machine transcript work/audio/ps3bug/all/*.srt, large-v2) with one or more English lines each. A segment with
several lines is shared out by line length. Clip keys (voice file, start sector) come from the split clips
(work/audio/vall/N00.tsv, work/audio/ps3bug/f00/F00.tsv).

  python -X utf8 -I tools/narr_make.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "script", "narration.json")
FILES = {"F00": (25, "work/audio/ps3bug/f00/F00.tsv"), "N00": (48, "work/audio/vall/N00.tsv")}
GAP = 0.15          # seconds between two lines of one segment
TAIL = 0.4          # a segment's last line stays this much longer

TOP, BAR = 8, 80    # y: very top (title screen, extras) / just under the Skip All bar (story scenes)

# clip: (where, y, [(start, end, [English lines])])
EN = {
    "F00_018": ("title screen", TOP, [
        (0.0, 8.3, ["The vast universe, stretching on forever...",
                    "Amid the glitter of its countless stars, all manner of life goes on."]),
        (9.1, 18.5, ["Love, hope, healing, war...",
                     "None of it is any different from the life of humankind on Earth."]),
        (19.4, 24.2, ["And now, in one corner of this vast universe, a war has ended."]),
        (25.3, 28.7, ["The year is 2201."])]),
    "N00_002": ("story (ending?)", BAR, [
        (0.0, 7.1, ["Once, there were two planets there.",
                    "Born together, and flourishing together."])]),
    "N00_003": ("New Game, starfield (a00_00_s)", BAR, [
        (0.0, 7.6, ["The vast universe, stretching on forever...",
                    "Amid the glitter of its countless stars, all manner of life goes on."])]),
    "N00_004": ("New Game, starfield (a00_00_s)", BAR, [
        (0.0, 8.1, ["Love, hope, healing, war...",
                    "None of it is any different from the life of humankind on Earth."])]),
    "N00_005": ("New Game, starfield (a00_00_s)", BAR, [
        (0.0, 4.7, ["And now, in one corner of this vast universe, a war has ended."])]),
    "N00_006": ("New Game, starfield (a00_00_s)", BAR, [
        (0.0, 2.9, ["The year is 2201."])]),
    "N00_007": ("prologue (a00_03_h)", BAR, [
        (0.0, 8.4, ["Meanwhile, having barely won its fierce battle",
                    "with the White Comet Empire,",
                    "the Yamato returned to Earth, battered and scarred."])]),
    "N00_008": ("prologue (a00_03_h)", BAR, [
        (0.0, 5.3, ["This story begins one month after",
                    "the war with the White Comet Empire ended."])]),
    "N00_009": ("prologue (a00_04_h)", BAR, [
        (0.0, 4.8, ["On Earth, the cities had been rebuilt at a furious pace that month."]),
        (6.1, 9.1, ["Humankind was rising to its feet, ready to walk again."])]),
    "N00_010": ("prologue", BAR, [
        (0.0, 8.1, ["Meanwhile, as the Defense Force rebuilt its fleet,",
                    "the Yamato too was healing its wounds and regaining its strength."])]),
    "N00_011": ("story", BAR, [
        (0.0, 8.3, ["That is why we Gamilas, and Iscandar too,",
                    "have not mined it for thousands of years."])]),
    "N00_012": ("story (ending?)", BAR, [
        (0.0, 2.1, ["Once, there were two planets there."]),
        (3.0, 9.6, ["One was shattered. The other, thanks to the fight of brave warriors,",
                    "came through an unprecedented crisis."])]),
    "N00_013": ("story (ending?)", BAR, [
        (0.0, 5.7, ["In time, the fragments of the shattered planet drew together,",
                    "gathered, melted and cooled once more..."]),
        (6.4, 9.4, ["and were caught by the gravity of their sister planet."])]),
    "N00_014": ("story (ending?)", BAR, [
        (0.0, 4.4, ["One day, those who live on Iscandar may call it their moon."]),
        (5.2, 8.1, ["Or perhaps, by its old name: Gamilas."])]),
    "N00_015": ("story (ending?)", BAR, [
        (0.0, 4.3, ["But that is another story, to be told another time."])]),
    "N00_016": ("story (ending?)", BAR, [
        (0.0, 6.5, ["Once, there were two planets there.",
                    "And there are two planets there still."])]),
    "N00_017": ("ending: next time", BAR, [
        (0.0, 7.8, ["Something neither Dessler's Gamilas",
                    "nor even the White Comet Empire ever achieved:",
                    "a landing on Earth itself."]),
        (9.0, 11.7, ["At last, the wedge has been pulled free."]),
        (13.3, 18.0, ["The mighty enemy that seized Earth in a single night:",
                      "the Dark Nebula Empire."]),
        (19.4, 27.4, ["Seeking a way to disarm the heavy-lattice bomb",
                      "that holds all humankind hostage,",
                      "the Yamato sets out once again into the jet-black void."])]),
    "N00_018": ("ending: next time", BAR, [
        (0.0, 3.5, ["Next time: the Dark Nebula Empire saga, part two."]),
        (4.0, 5.2, ["Don't miss it!"])]),
    "N00_032": ("Memory mission 1 (d00_00_s)", BAR, [
        (0.0, 3.0, ["The year is 2199."])]),
    "N00_033": ("Memory mission 1 (d00_00_s)", BAR, [
        (0.0, 7.7, ["Bombarded by Gamilas planet bombs,",
                    "Earth lay exposed to deadly radiation,",
                    "and humankind stood on the brink of extinction."])]),
    "N00_034": ("Memory mission 1 (d00_00_s)", BAR, [
        (0.0, 6.8, ["To obtain the Cosmo DNA, a device to remove the radiation,",
                    "the Space Battleship Yamato set out into the great ocean of space."])]),
    "N00_035": ("Memory mission 1 (d00_00_s)", BAR, [
        (0.0, 7.1, ["To shorten its 148,000 light-year journey,",
                    "it was about to make its first warp test in Earth orbit."])]),
    "N00_036": ("Memory mission 1 (d00_16_s)", BAR, [
        (0.4, 4.2, ["And so the Yamato made the first warp in human history."]),
        (5.2, 9.4, ["It was the start of a long journey of 148,000 light-years..."])]),
    "N00_037": ("Memory mission 1 (d00_16_s)", BAR, [
        (0.0, 5.6, ["and the beginning of the many trials of fate",
                    "that awaited the ship called Yamato."])]),
    "N00_038": ("Memory mission 1 (d00_16_s)", BAR, [
        (0.0, 5.4, ["It was October 10th, 2199."])]),
    "N00_039": ("Memory mission 2 (d01_00_s)", BAR, [
        (0.0, 4.2, ["December 3rd, 2199."]),
        (5.5, 13.3, ["Having left the solar system, the Yamato was nearing Alpha Orionis,",
                     "on its way out of the Orion Arm to leave our galaxy."])]),
    "N00_040": ("Memory mission 2", BAR, [
        (0.0, 6.9, ["But there, Dessler had unleashed a terrifying gas creature",
                    "that devoured every kind of energy."])]),
    "N00_041": ("Memory mission 2", BAR, [
        (0.0, 8.2, ["And what awaited the cornered Yamato was a trap:",
                    "the blazing hell of Alpha Orionis, behind a mighty barrier."])]),
    "N00_042": ("Memory mission 2 (d01_07_s)", BAR, [
        (0.0, 4.0, ["And so the Yamato's crew slipped through",
                    "the deadly trap of Alpha Orionis."]),
        (4.6, 6.0, ["But..."])]),
    "N00_043": ("Memory mission 2 (d01_07_s)", BAR, [
        (0.0, 9.3, ["the hardships of the voyage were eating away, moment by moment,",
                    "at the body of Captain Okita, the father of the Yamato's family."]),
        (10.4, 15.4, ["It was December 3rd, 2199."])]),
    "N00_044": ("Memory mission 3 (d02_00_s)", BAR, [
        (0.0, 3.2, ["To obtain the Cosmo DNA,"]),
        (3.7, 9.8, ["the Space Battleship Yamato sailed on toward Iscandar,",
                    "148,000 light-years away."]),
        (10.6, 16.9, ["But with the Large Magellanic Cloud in sight,",
                      "they were about to face their mightiest enemy yet."])]),
    "N00_045": ("Memory mission 3 (d02_00_s)", BAR, [
        (0.0, 10.2, ["His name: General Domel.",
                     "A Gamilas hero, undefeated on every battlefield,",
                     "and supreme commander of the invasion of our galaxy."])]),
    "N00_046": ("Memory mission 3 (d02_00_s)", BAR, [
        (0.0, 4.0, ["It was March 16th, 2200."])]),
    "N00_047": ("Memory mission 3 (d02_00_s)", BAR, [
        (0.0, 3.9, ["It would go down in history as the Battle of the Rainbow Star Cluster."])]),
    "N00_048": ("Memory mission 3 (d02_17_s)", BAR, [
        (0.0, 5.2, ["The Yamato survived Domel's lightning tactics",
                    "with the instant matter transporter."])]),
    "N00_049": ("Memory mission 3 (d02_17_s)", BAR, [
        (0.0, 7.9, ["But Domel, his carriers lost and his defeat certain,",
                    "latched onto the Yamato's third bridge and chose to blow himself up."])]),
    "N00_050": ("Memory mission 3", BAR, [
        (0.0, 5.4, ["Though it lost its third bridge to General Domel's self-destruction,",
                    "the Yamato survived."])]),
    "N00_051": ("Memory mission 3 (d02_19_s)", BAR, [
        (0.0, 4.9, ["In this battle, the Yamato lost many of its crew."])]),
    "N00_052": ("Memory mission 3 (d02_19_s)", BAR, [
        (0.0, 7.4, ["The words Captain Okita spoke at the space funeral",
                    "are still kept in the Yamato's log:"])]),
    "N00_053": ("Memory mission 3 (d02_19_s)", BAR, [
        (0.0, 3.1, ["To every hero who gave their life for Earth:"]),
        (4.0, 8.9, ["your hearts will live again in ours",
                    "and become the strength of Earth's tomorrow."]),
        (10.1, 12.4, ["We will never forget you."])]),
    "N00_054": ("Memory mission 3 (d02_19_s)", BAR, [
        (0.0, 6.0, ["What did the stars of the Rainbow Cluster think,",
                    "watching the Yamato and Gamilas fight to the death so close by?"]),
        (7.3, 11.7, ["The beautiful stars simply shone on, as if nothing had happened."]),
        (12.7, 17.1, ["It was March 16th, 2200."])]),
    "N00_055": ("Memory mission 4 (d03_01_s)", BAR, [
        (0.0, 4.7, ["After its long journey of 148,000 light-years,",
                    "the Yamato reached its destination."]),
        (5.4, 10.0, ["There, beneath a gloriously shining sun,",
                     "two planets awaited them."])]),
    "N00_056": ("Memory mission 4 (d03_01_s)", BAR, [
        (0.0, 7.7, ["Iscandar, the planet they had come for,",
                    "and its twin Gamilas, the enemy's home world..."])]),
    "N00_057": ("Memory mission 4 (d03_01_s)", BAR, [
        (0.0, 8.0, ["Ready now for a last stand on its home world,",
                    "the Gamilas Empire caught the Yamato in a cloud of magnetic ferrite",
                    "and drew it into the planet,"]),
        (8.9, 12.7, ["into a hell of sulfurous gas and raging acid seas."]),
        (14.1, 21.9, ["May 1st, 2200.",
                      "History would record it as the Battle for the Gamilas Homeland."])]),
    "N00_058": ("Memory mission 4 (d03_10_s)", BAR, [
        (0.0, 3.3, ["Don't miss the next episode!"])]),
    "N00_059": ("Memory mission 4 (d03_15_h)", BAR, [
        (0.0, 4.3, ["A desperate plan: dive into the sea of organic sludge",
                    "and fire the Wave-Motion Gun into the magma."]),
        (5.4, 10.5, ["The blast of the Wave-Motion Gun shook the planet",
                     "and stirred its magma to life."])]),
    "N00_060": ("Memory mission 4 (d03_15_h)", BAR, [
        (0.0, 6.0, ["Countless volcanoes asleep underground erupted,",
                    "and magma flooded the inside of Gamilas."]),
        (6.5, 10.2, ["The erupting magma swirled outward and swallowed the cities."])]),
    "N00_061": ("Memory mission 4 (d03_17_h)", BAR, [
        (0.0, 2.0, ["No cities remained."]),
        (3.4, 5.6, ["Civilization no longer existed there."]),
        (6.6, 10.5, ["There was nothing but ruins and a raging sea of magma."])]),
    "N00_062": ("Memory mission 4 (d03_17_h)", BAR, [
        (0.0, 2.5, ["A victory won by taking every life."]),
        (3.9, 7.7, ["\"A sad victory,\" the ship's log of the time records."])]),
    "N00_093": ("story (REM_00's narration)", BAR, [
        (0.4, 7.4, ["In the war against the evil invaders from space,",
                    "the White Comet Empire,",
                    "Dessler, who had fought the Yamato..."])]),
    "N00_094": ("story (REM_00's narration)", BAR, [
        (0.0, 4.5, ["thought of the strange bond formed between him and Susumu Kodai."]),
        (5.0, 10.1, ["Seeking a new planet on which to build a new nation,",
                     "he had set out on a great voyage."])]),
    # voice cast messages (Extras)
    "F00_013": ("Extras: cast message (Dessler)", TOP, [
        (0.0, 9.3, ["This is Masato Ibu, the voice of Leader Dessler.",
                    "It has been a while, everyone.",
                    "The future rests on your shoulders."]),
        (10.3, 13.9, ["Do your very best. Farewell."])]),
    "F00_014": ("Extras: cast message (Talan)", TOP, [
        (0.0, 4.2, ["I played Talan. So, now that you're done, how was it?"]),
        (4.7, 9.4, ["What? After all that, it's not enough? You want more?",
                    "Then I'm out of here!"])]),
    "F00_015": ("Extras: cast message (Starsha)", TOP, [
        (0.0, 7.4, ["I am Starsha of Iscandar.",
                    "This is Miyuki Ueda, the voice of Starsha."]),
        (8.3, 18.4, ["Even now, speaking Starsha's lines makes my heart ache.",
                     "I am very proud to have taken part in Space Battleship Yamato."]),
        (19.0, 19.9, ["Thank you."])]),
    "F00_016": ("Extras: cast message (Aihara)", TOP, [
        (0.5, 23.0, ["This is Shinji Nomura, the voice of Yoshikazu Aihara.",
                     "Lately I've been voicing games every year.",
                     "Many famous works, including Leiji Matsumoto's others,",
                     "are sure to keep coming out,",
                     "and I hope to take part in as many as I can as an actor.",
                     "Please keep supporting us. Thank you very much."])]),
    "F00_017": ("Extras: cast message (Tasuke Tokugawa)", TOP, [
        (0.0, 5.9, ["I played Tasuke Tokugawa: Toshio Furukawa here.",
                    "Yamato: The New Voyage, and Be Forever Yamato."]),
        (8.0, 15.7, ["I watched about four hours of video, then spent another eight hours",
                     "reading the 1,700-page script from cover to cover."]),
        (16.5, 27.6, ["Yamato has always been a grand spectacle",
                      "full of dreams and romance,",
                      "but this time it adds a logical, consistent realism:",
                      "a high-quality work that even science fiction fans will have to accept."]),
        (27.6, 36.5, ["Do your best to clear it all, and even get a game over",
                      "again and again, and enjoy the even more beautiful"]),
        (36.5, 41.9, ["graphics and story, and every great line by these fine actors."])]),
}


# Memory missions: the scene shows this narration as a full-page story card (tools/cards.py, already in
# English), so the clip needs no line of its own (checked in d00_00_s, 2026-12-13)
ON_CARD = {"N00_%03d" % i for i in list(range(32, 40)) + list(range(42, 50)) + list(range(51, 58)) +
           list(range(59, 63))}


def starts(name):
    tag, path = FILES[name[:3]][0], os.path.join(ROOT, FILES[name[:3]][1])
    rows = list(csv.DictReader(open(path), delimiter="\t"))
    return tag, {int(r["clip"]): -(-int(r["offset"], 16) // 2048) for r in rows}


def main():
    out = {"_note": ("Narration subtitles (tools/narrsubs.py), written by tools/narr_make.py (edit there): "
                     "voice clips the game plays with no text on screen. clip -> {keys: [[voice file, start "
                     "sector]], y, cues: [[start s, end s, English (one line)]]}, times from the clip's start.")}
    for clip, (where, y, segs) in EN.items():
        if clip in ON_CARD:
            continue
        f, st = starts(clip)
        cues = []
        for s0, s1, lines in segs:
            total = sum(len(l) for l in lines)
            span = s1 + TAIL - s0 - GAP * (len(lines) - 1)
            t = s0
            for i, line in enumerate(lines):
                d = span * len(line) / total
                cues.append([round(t, 2), round(t + d, 2), line])
                t += d + GAP
        out[clip] = {"where": where, "keys": [[f, st[int(clip[4:])]]], "y": y, "cues": cues}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out) - 1, "clips,", sum(len(v["cues"]) for k, v in out.items() if k != "_note"), "lines")


if __name__ == "__main__":
    main()
