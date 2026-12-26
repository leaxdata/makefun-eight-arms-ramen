#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot - a bold flat poster drawn with PIL only.

Draws at 2048x2048 and downscales to a 1024x1024 PNG so edges stay clean
and outlines stay thick enough to read at thumbnail size.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

S = 2  # supersample factor; all coordinates below are in 1024-space
W = H = 1024

# Limited palette
TEAL_BG = (16, 59, 62)        # #103B3E
TEAL_DARK = (10, 42, 46)
TEAL_MID = (27, 92, 94)
AMBER = (242, 169, 59)
AMBER_LIGHT = (255, 201, 102)
CREAM = (255, 243, 214)
CORAL = (255, 122, 92)
CORAL_DARK = (217, 79, 61)
BRICK = (179, 58, 43)
PLUM = (43, 21, 48)
GREEN = (127, 176, 105)
BROTH = (247, 183, 73)


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def line(d, pts, fill, width):
    d.line([p(x, y) for x, y in pts], fill=fill, width=int(width * S),
           joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width * S / 2
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=fill)


def blob(d, cx, cy, rx, ry, fill, outline=None, ow=12):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
              outline=outline, width=int(ow * S) if outline else 1)


def poly(d, pts, fill, outline=None, ow=12):
    d.polygon([p(x, y) for x, y in pts], fill=fill)
    if outline:
        line(d, pts + [pts[0]], outline, ow)


def arm(d, pts, width=44):
    """One octopus arm: plum outline pass, coral pass, dark shade, suckers."""
    line(d, pts, PLUM, width + 24)
    line(d, pts, CORAL, width)
    # single darker-coral shade along the underside (offset polyline)
    shade = [(x, y + width * 0.26) for x, y in pts]
    line(d, shade, CORAL_DARK, width * 0.34)
    # a few cream suckers near the tip only
    for (x, y) in pts[-2:]:
        blob(d, x, y, 9, 9, CREAM)


def wavy(d, x, y0, y1, amp, fill, width, phase=0.0, waves=2.2):
    pts = []
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        pts.append((x + math.sin(phase + t * waves * 2 * math.pi) * amp,
                    y0 + (y1 - y0) * t))
    line(d, pts, fill, width)


def ticket(img, cx, cy, angle):
    """A flying order ticket: cream card, punched hole, no letters."""
    t = Image.new("RGBA", (150 * S, 200 * S), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.rounded_rectangle(box(8, 8, 142, 192), radius=16 * S, fill=CREAM,
                         outline=PLUM, width=11 * S)
    td.ellipse(box(58, 22, 92, 56), fill=AMBER, outline=PLUM, width=8 * S)
    for i, yy in enumerate((92, 126, 160)):
        td.line([p(34, yy), p(116 - i * 18, yy)], fill=TEAL_MID,
                width=13 * S)
    t = t.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(t, (int(cx * S - t.width / 2), int(cy * S - t.height / 2)), t)


def draw():
    img = Image.new("RGB", (W * S, H * S), TEAL_BG)
    d = ImageDraw.Draw(img)

    # --- backdrop: big amber glow behind the octopus ---------------------
    blob(d, 470, 410, 400, 400, AMBER)
    blob(d, 470, 410, 330, 330, AMBER_LIGHT)

    # one hanging lantern, top left (busy counter feel, no text)
    for cx in (92,):
        line(d, [(cx, 0), (cx, 58)], PLUM, 10)
        blob(d, cx, 118, 58, 66, BRICK, PLUM, 11)
        blob(d, cx, 118, 34, 66, AMBER)
        line(d, [(cx - 20, 184), (cx - 20, 226)], AMBER, 9)
        line(d, [(cx + 20, 184), (cx + 20, 226)], AMBER, 9)

    # --- back arms (origins hidden behind the head) ----------------------
    # arm 1: wiping sweat with a towel pressed to the left temple
    arm(d, [(300, 500), (195, 455), (170, 360), (232, 292)], 42)
    # arm 2: lifting noodles high out of the pot
    arm(d, [(285, 540), (150, 520), (120, 420), (185, 345)], 44)
    # arm 4: reaching for the flying order tickets, top right
    arm(d, [(620, 430), (760, 360), (835, 285), (862, 215)], 44)

    # --- octopus head and body -------------------------------------------
    # body mass behind the counter
    blob(d, 455, 635, 210, 175, CORAL, PLUM, 13)
    # round head dome
    blob(d, 455, 425, 205, 240, CORAL, PLUM, 13)
    # spots on the dome
    for (x, y, r) in ((335, 245, 16), (580, 238, 13), (518, 205, 10)):
        blob(d, x, y, r, r, CORAL_DARK)

    # cream apron (straps tucked at the neck, below the cheeks)
    poly(d, [(345, 605), (565, 605), (600, 770), (310, 770)], CREAM, PLUM, 12)
    blob(d, 455, 685, 44, 38, AMBER, PLUM, 10)  # apron pocket badge

    # --- headband (hachimaki), brick red ---------------------------------
    poly(d, [(248, 318), (662, 318), (662, 392), (248, 392)], BRICK, PLUM, 12)
    blob(d, 455, 355, 40, 40, CREAM, PLUM, 10)
    blob(d, 455, 355, 19, 19, BRICK)
    # knot + tails on the right
    blob(d, 672, 330, 30, 30, BRICK, PLUM, 11)
    poly(d, [(685, 350), (745, 320), (738, 405), (688, 395)], BRICK, PLUM, 11)
    poly(d, [(680, 372), (730, 395), (700, 462), (668, 420)], BRICK, PLUM, 11)

    # --- face: big eyes looking two ways, tense open mouth ---------------
    # raised worried brows
    line(d, [(318, 428), (398, 408)], PLUM, 15)
    line(d, [(512, 408), (592, 428)], PLUM, 15)
    # eyes
    blob(d, 360, 478, 56, 62, (255, 255, 255), PLUM, 12)
    blob(d, 552, 478, 56, 62, (255, 255, 255), PLUM, 12)
    blob(d, 338, 500, 24, 27, PLUM)   # left pupil: down-left, at the pot
    blob(d, 578, 456, 24, 27, PLUM)   # right pupil: up-right, at tickets
    blob(d, 330, 490, 8, 8, (255, 255, 255))
    blob(d, 570, 446, 8, 8, (255, 255, 255))
    # cheeks
    blob(d, 305, 545, 30, 18, CORAL_DARK)
    blob(d, 607, 545, 30, 18, CORAL_DARK)
    # open tense mouth with tongue
    blob(d, 456, 565, 50, 46, PLUM)
    blob(d, 456, 590, 33, 21, CORAL_DARK)
    # big sweat drops flying off
    for (x, y, r) in ((205, 300, 20), (160, 385, 15), (705, 270, 17)):
        poly(d, [(x, y - r * 1.7), (x - r, y + r * 0.6), (x + r, y + r * 0.6)],
             CREAM, PLUM, 9)
        blob(d, x, y + r * 0.35, r, r * 0.85, CREAM)

    # --- counter ----------------------------------------------------------
    d.rectangle(box(0, 700, 1024, 1024), fill=TEAL_DARK)
    d.rectangle(box(0, 688, 1024, 742), fill=CREAM)
    line(d, [(0, 688), (1024, 688)], PLUM, 12)
    line(d, [(0, 742), (1024, 742)], PLUM, 12)
    for x in range(90, 1024, 150):  # counter front panels
        line(d, [(x, 770), (x, 1010)], TEAL_MID, 12)

    # --- pot on the left --------------------------------------------------
    poly(d, [(92, 640), (318, 640), (292, 800), (118, 800)], TEAL_MID,
         PLUM, 13)
    blob(d, 205, 640, 118, 34, PLUM)
    blob(d, 205, 638, 102, 27, BROTH)
    for (x, y) in ((160, 632), (215, 646), (258, 630)):  # bubbles
        blob(d, x, y, 13, 9, AMBER_LIGHT)
    line(d, [(92, 690), (52, 668)], PLUM, 16)   # pot handles
    line(d, [(318, 690), (356, 668)], PLUM, 16)
    line(d, [(125, 725), (285, 725)], AMBER, 16)  # pot stripe

    # noodles lifted high by arm 2 (chopsticks + hanging strands)
    line(d, [(185, 345), (150, 250)], PLUM, 13)
    line(d, [(205, 352), (205, 252)], PLUM, 13)
    for i, x in enumerate((150, 172, 194, 216, 238)):
        wavy(d, x, 300, 632, 13, CREAM, 15, phase=i * 1.3, waves=3.0)
    blob(d, 194, 300, 62, 30, CREAM, PLUM, 10)  # noodle bundle at sticks

    # towel in arm 1's grip, pressed to the left temple (in front of noodles)
    poly(d, [(192, 232), (288, 248), (276, 348), (238, 372), (206, 344),
             (178, 292)], CREAM, PLUM, 11)
    line(d, [(204, 268), (280, 282)], TEAL_MID, 13)
    line(d, [(210, 330), (268, 320)], TEAL_MID, 13)

    # --- hero bowl, foreground right, served toward the viewer ----------
    bx, by = 735, 695  # rim centre; bowl body hangs in front of the counter
    d.pieslice(box(bx - 195, by - 150, bx + 195, by + 150), start=0, end=180,
               fill=CREAM)
    d.arc(box(bx - 195, by - 150, bx + 195, by + 150), start=0, end=180,
          fill=PLUM, width=13 * S)
    d.arc(box(bx - 178, by - 128, bx + 178, by + 138), start=18, end=162,
          fill=BRICK, width=26 * S)
    poly(d, [(bx - 72, by + 138), (bx + 72, by + 138), (bx + 54, by + 172),
             (bx - 54, by + 172)], BRICK, PLUM, 11)  # foot
    # broth surface + toppings
    blob(d, bx, by, 195, 54, PLUM)
    blob(d, bx, by - 2, 178, 46, BROTH)
    for (x, y, r) in ((bx - 92, by - 8, 48), (bx + 28, by + 6, 56),
                      (bx + 120, by - 10, 40)):  # noodle mounds
        blob(d, x, y, r, r * 0.42, CREAM, PLUM, 9)
    blob(d, bx + 142, by - 30, 26, 26, (255, 255, 255), PLUM, 9)  # naruto
    d.arc(box(bx + 128, by - 44, bx + 156, by - 16), start=0, end=300,
          fill=CORAL_DARK, width=9 * S)
    for (x, y) in ((bx - 42, by - 26), (bx + 64, by - 22), (bx + 98, by),
                   (bx - 6, by + 14), (bx - 152, by + 2)):  # scallions
        blob(d, x, y, 11, 11, GREEN, PLUM, 6)

    # --- front arms; arm 5 passes behind the steam -----------------------
    # arm 3: stirring the pot with a big spoon, tip curled at the pot rim
    arm(d, [(325, 615), (398, 652), (352, 705)], 40)
    line(d, [(352, 705), (278, 640)], PLUM, 15)
    blob(d, 268, 628, 27, 20, AMBER, PLUM, 10)

    # arm 5: pouring broth - reaches over from behind, ladle left of steam
    arm(d, [(648, 455), (712, 420), (688, 505), (632, 542)], 40)
    line(d, [(632, 542), (600, 562)], PLUM, 14)          # ladle handle
    blob(d, 586, 580, 44, 31, TEAL_MID, PLUM, 11)        # ladle cup
    blob(d, 586, 572, 34, 18, BROTH)
    line(d, [(604, 606), (620, 686)], BROTH, 17)         # broth stream
    line(d, [(604, 606), (620, 686)], AMBER_LIGHT, 8)

    # exactly three thick cream steam ribbons off the hero bowl,
    # gentle S-curves kept clear of the face
    for i, x in enumerate((bx - 80, bx, bx + 80)):
        wavy(d, x, by - 48, by - 240, 15, PLUM, 54, phase=i * 2.1, waves=1.1)
        wavy(d, x, by - 48, by - 240, 15, CREAM, 38, phase=i * 2.1,
             waves=1.1)

    # arm 6: sprinkling scallions from the far right, clear of the steam
    arm(d, [(938, 780), (942, 625), (908, 512), (874, 458)], 40)
    for (x, y) in ((852, 525), (886, 562), (846, 600), (874, 636)):
        blob(d, x, y, 12, 12, GREEN, PLUM, 6)

    # arm 7: placing an egg into the bowl with tongs, from lower left
    arm(d, [(520, 705), (452, 788), (478, 872), (562, 862)], 40)
    line(d, [(562, 862), (588, 728)], PLUM, 12)          # tongs
    line(d, [(588, 852), (614, 726)], PLUM, 12)
    blob(d, 601, 702, 31, 25, CREAM, PLUM, 10)           # egg in tongs
    blob(d, 601, 702, 15, 12, AMBER)

    # arm 8: serving - swept under the hero bowl, tip curling up its right
    arm(d, [(645, 820), (768, 922), (872, 885), (888, 802)], 44)

    # --- flying tickets + thick motion lines (the gag) --------------------
    for pts in ([(700, 150), (760, 120), (825, 118)],
                [(715, 235), (780, 215), (840, 218)],
                [(745, 320), (805, 305), (855, 300)]):
        line(d, pts, CREAM, 14)
    ticket(img, 905, 150, -14)
    ticket(img, 800, 108, 10)
    ticket(img, 948, 300, 18)
    d = ImageDraw.Draw(img)

    # --- customer silhouettes, cropped at the bottom corners --------------
    for cx, flip in ((58, 1), (966, -1)):
        blob(d, cx, 952, 92, 105, PLUM)                  # shoulders
        blob(d, cx + 18 * flip, 838, 56, 62, PLUM)       # head
        blob(d, cx + 18 * flip, 792, 58, 30, PLUM)       # hair cap

    return img.resize((W, H), Image.LANCZOS)


def main():
    out = None
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("OUTPUT_PATH"):
        out = os.environ["OUTPUT_PATH"]
    else:
        out = "/output/entry.png"
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    draw().save(out, "PNG")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
