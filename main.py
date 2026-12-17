#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

One caption-free, text-free picture drawn from scratch in code: a giant red
twin-bell alarm clock rattles, sweats and rings itself hoarse while an
impossibly sleepy orange cat (faceless by design: blank head, striped
curled body, long striped tail) uses the clock as a pillow and lazily
presses one bell down with a front paw. A bent trumpet and a tipped-over
bucket on the floor show everything else already failed.

Deterministic, stdlib + PIL only, no network. Writes /output/entry.png
(or ./entry.png when /output is not writable). 1024x1024.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2  # supersample, final 1024x1024
W = H = 1024 * S


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


INK = (38, 24, 32)
TEAL_TOP = (13, 43, 58)
TEAL_BOT = (23, 74, 94)
FLOOR = (52, 34, 56)
RUG = (122, 46, 77)
RUG_RING = (160, 72, 102)
MOON = (250, 232, 180)
STAR = (210, 235, 245)
CLOCK_RED = (216, 44, 52)
CLOCK_DARK = (150, 24, 38)
FACE = (255, 243, 214)
GOLD = (245, 178, 49)
GOLD_DARK = (196, 128, 26)
CAT = (244, 133, 38)
CAT_LIGHT = (252, 176, 92)
CAT_STRIPE = (198, 88, 20)
CREAM = (255, 226, 188)
PINK = (245, 140, 160)
BLANKET = (32, 150, 150)
BLANKET_DARK = (22, 112, 118)
BLANKET_LINE = (140, 220, 210)
WATER = (86, 178, 235)
BUBBLE = (205, 238, 250)


def background(d, img):
    for y in range(1024):
        t = y / 1023
        d.line([0, sc(y), W, sc(y)], fill=lerp(TEAL_TOP, TEAL_BOT, t), width=S)
    # stars only: the ringing arcs own the top-left corner
    stars = [(300, 70), (430, 130), (620, 60), (760, 120), (900, 70),
             (960, 190), (850, 230), (540, 90), (700, 180), (250, 180)]
    for x, y in stars:
        r = 5
        d.polygon([(sc(x), sc(y - r * 2)), (sc(x + r), sc(y)), (sc(x), sc(y + r * 2)),
                   (sc(x - r), sc(y))], fill=STAR)
    # floor + rug
    d.rectangle(box(0, 812, 1024, 1024), fill=FLOOR)
    d.ellipse(box(30, 780, 994, 1006), fill=RUG)
    d.ellipse(box(90, 806, 934, 980), outline=RUG_RING, width=sc(10))


def draw_clock():
    """Clock on its own layer so the whole body can tilt while ringing."""
    size = 760
    layer = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = 380, 410, 252
    # legs
    for sx in (-1, 1):
        d.line([sc(cx + sx * 150), sc(cy + 205), sc(cx + sx * 205), sc(cy + 320)],
               fill=INK, width=sc(26))
        d.ellipse(box(cx + sx * 205 - 30, cy + 308, cx + sx * 205 + 30, cy + 344),
                  fill=GOLD, outline=INK, width=sc(7))
    # bells (twin domes) + stems
    for sx in (-1, 1):
        bx, by = cx + sx * 185, cy - 252
        d.line([sc(cx + sx * 120), sc(cy - 205), sc(bx), sc(by + 30)],
               fill=INK, width=sc(24))
        d.pieslice(box(bx - 118, by - 92, bx + 118, by + 92), start=180, end=360,
                   fill=GOLD, outline=INK, width=sc(9))
        d.line([sc(bx - 118), sc(by), sc(bx + 118), sc(by)], fill=INK, width=sc(10))
        d.ellipse(box(bx - 20, by - 112, bx + 20, by - 72), fill=CLOCK_RED,
                  outline=INK, width=sc(7))
    # hammer between bells, knocked sideways
    d.line([sc(cx), sc(cy - 238), sc(cx + 58), sc(cy - 318)], fill=INK, width=sc(18))
    d.ellipse(box(cx + 34, cy - 348, cx + 92, cy - 290), fill=CLOCK_RED,
              outline=INK, width=sc(7))
    # body + face
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=CLOCK_RED,
              outline=INK, width=sc(11))
    d.ellipse(box(cx - r + 34, cy - r + 34, cx + r - 34, cy + r - 34),
              fill=FACE, outline=CLOCK_DARK, width=sc(8))
    # tick marks only -- no numerals, no text
    for i in range(12):
        a = math.radians(i * 30)
        big = i % 3 == 0
        r1 = r - (86 if big else 70)
        r2 = r - 48
        d.line([sc(cx + r1 * math.sin(a)), sc(cy - r1 * math.cos(a)),
                sc(cx + r2 * math.sin(a)), sc(cy - r2 * math.cos(a))],
               fill=INK, width=sc(13 if big else 8))
    # hands: minute straight up, hour dragging toward seven
    d.line([sc(cx), sc(cy), sc(cx), sc(cy - 168)], fill=INK, width=sc(17))
    ha = math.radians(215)
    d.line([sc(cx), sc(cy), sc(cx + 118 * math.sin(ha)), sc(cy - 118 * math.cos(ha))],
           fill=CLOCK_RED, width=sc(24))
    d.ellipse(box(cx - 24, cy - 24, cx + 24, cy + 24), fill=GOLD,
              outline=INK, width=sc(7))
    return layer.rotate(7, resample=Image.BICUBIC, center=(sc(cx), sc(cy)))


def thick_curve(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width), joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse(box(x - width / 2, y - width / 2, x + width / 2, y + width / 2),
                  fill=fill)


def draw_props(d):
    # puddle from the failed bucket of water
    d.ellipse(box(28, 884, 330, 962), fill=WATER)
    d.ellipse(box(70, 902, 250, 940), fill=lerp(WATER, (255, 255, 255), 0.35))
    # tipped bucket
    d.polygon([(sc(96), sc(796)), (sc(212), sc(760)), (sc(238), sc(856)),
               (sc(128), sc(884))], fill=(120, 140, 160), outline=INK)
    d.line([sc(96), sc(796), sc(128), sc(884)], fill=INK, width=sc(8))
    d.arc(box(70, 730, 250, 850), start=200, end=330, fill=INK, width=sc(9))
    for x, y in [(262, 838), (300, 872), (238, 812)]:
        d.ellipse(box(x - 11, y - 16, x + 11, y + 16), fill=WATER)
    # bent trumpet dropped in the puddle, bell dented flat
    thick_curve(d, [(52, 948), (150, 924), (238, 940)], GOLD, 24)
    d.polygon([(sc(228), sc(900)), (sc(312), sc(874)), (sc(318), sc(962)),
               (sc(236), sc(968))], fill=GOLD, outline=INK)
    d.ellipse(box(296, 870, 332, 966), fill=GOLD_DARK, outline=INK, width=sc(7))
    for x in (108, 152, 196):
        d.ellipse(box(x - 16, 884, x + 16, 920), fill=GOLD, outline=INK, width=sc(6))


def draw_cat(d, img):
    # curled body, right and low, filling the frame
    d.ellipse(box(430, 452, 1010, 920), fill=CAT, outline=INK, width=sc(10))
    d.ellipse(box(560, 640, 950, 905), fill=CAT_LIGHT)
    # back stripes
    for x, y0, y1 in [(760, 470, 560), (850, 490, 585), (930, 540, 640)]:
        thick_curve(d, [(x, y0), (x + 26, (y0 + y1) / 2), (x + 6, y1)],
                    CAT_STRIPE, 30)
    # blanket draped over the top of the back only, checked, scalloped edge;
    # drawn on a masked layer so the checks never spill outside the cloth
    blanket = [(612, 486), (748, 436), (884, 470), (972, 566), (958, 652),
               (884, 612), (812, 664), (736, 612), (664, 658), (606, 588)]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.polygon([(sc(x), sc(y)) for x, y in blanket], fill=BLANKET + (255,))
    for x in range(640, 990, 68):
        ld.line([sc(x), sc(430), sc(x - 26), sc(680)],
                fill=BLANKET_LINE + (255,), width=sc(9))
    for y in range(486, 680, 60):
        ld.line([sc(596), sc(y), sc(980), sc(y - 20)],
                fill=BLANKET_DARK + (255,), width=sc(9))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(sc(x), sc(y)) for x, y in blanket], fill=255)
    layer.putalpha(mask)
    img.paste(layer, (0, 0), layer)
    d.line([(sc(x), sc(y)) for x, y in blanket + blanket[:1]], fill=INK,
           width=sc(9), joint="curve")
    # haunch stripes below the blanket so the orange body stays readable
    for x, y0, y1 in [(872, 690, 782), (940, 664, 762)]:
        thick_curve(d, [(x, y0), (x + 24, (y0 + y1) / 2), (x + 4, y1)],
                    CAT_STRIPE, 28)
    # blank head resting against the clock -- no face at all
    d.ellipse(box(408, 478, 692, 762), fill=CAT, outline=INK, width=sc(10))
    for x in (492, 550, 608):
        thick_curve(d, [(x, 496), (x + 8, 540), (x, 582)], CAT_STRIPE, 24)
    # fish pillow hugged under the chin, scale arcs, no face on it either
    d.ellipse(box(520, 742, 792, 862), fill=(90, 170, 220), outline=INK, width=sc(8))
    d.polygon([(sc(772), sc(802)), (sc(866), sc(736)), (sc(866), sc(868))],
               fill=(60, 140, 200), outline=INK)
    for x in (586, 646, 706):
        d.arc(box(x - 34, 762, x + 34, 844), start=300, end=60, fill=INK, width=sc(7))
    # second front paw draped over the fish pillow
    thick_curve(d, [(612, 700), (640, 776), (700, 812)], CAT, 62)
    d.ellipse(box(656, 778, 756, 852), fill=CAT, outline=INK, width=sc(8))
    for x in (686, 716):
        d.line([sc(x), sc(840), sc(x), sc(806)], fill=INK, width=sc(7))
    # hind paw with toe beans, bottom right
    d.ellipse(box(796, 806, 986, 946), fill=CAT, outline=INK, width=sc(9))
    d.ellipse(box(852, 856, 940, 928), fill=PINK)
    for x, y in [(838, 842), (892, 828), (946, 844)]:
        d.ellipse(box(x - 24, y - 20, x + 24, y + 20), fill=PINK)
    # long striped tail wrapping the front
    tail = [(980, 700), (990, 830), (900, 930), (720, 972), (520, 962),
            (392, 916), (330, 850)]
    thick_curve(d, tail, CAT, 74)
    for x, y, a in [(952, 800, 80), (872, 902, 55), (730, 952, 12),
                    (566, 948, -8), (428, 896, -38)]:
        rad = math.radians(a)
        dx, dy = 34 * math.sin(rad), 34 * math.cos(rad)
        d.line([sc(x - dx), sc(y - dy), sc(x + dx), sc(y + dy)],
               fill=CAT_STRIPE, width=sc(26))
    d.ellipse(box(292, 806, 372, 886), fill=CREAM, outline=INK, width=sc(7))


def draw_paw_on_bell(d):
    # one lazy front leg reaching up to press the right bell down
    thick_curve(d, [(620, 640), (640, 500), (612, 372), (566, 292)], CAT, 76)
    for x, y in [(636, 520), (620, 428)]:
        d.line([sc(x - 34), sc(y), sc(x + 34), sc(y - 14)], fill=CAT_STRIPE,
               width=sc(22))
    # paw squashed over the bell
    d.ellipse(box(478, 196, 648, 330), fill=CAT, outline=INK, width=sc(9))
    for x in (524, 566, 608):
        d.line([sc(x), sc(306), sc(x - 4), sc(262)], fill=INK, width=sc(8))
    d.ellipse(box(532, 222, 596, 272), fill=PINK)


def draw_noise(d):
    # ringing arcs around the free (left) bell, kept inside the frame
    for r in (132, 178, 224):
        d.arc(box(210 - r, 266 - r, 210 + r, 266 + r), start=150, end=315,
              fill=MOON, width=sc(14))
    # small arcs escaping the muffled right bell
    for r in (128, 172):
        d.arc(box(548 - r, 252 - r, 548 + r, 252 + r), start=250, end=350,
              fill=MOON, width=sc(11))
    # sweat flying off the clock
    for x, y, a in [(120, 420, -50), (88, 560, -80), (150, 690, -115),
                    (700, 150, 35), (420, 96, 8)]:
        rad = math.radians(a)
        tip = (x + 34 * math.sin(rad), y - 34 * math.cos(rad))
        d.polygon([(sc(tip[0]), sc(tip[1])), (sc(x - 17), sc(y + 14)),
                   (sc(x + 17), sc(y + 14))], fill=WATER)
        d.ellipse(box(x - 17, y - 4, x + 17, y + 30), fill=WATER)
    # slow breath bubbles from the blank head: asleep, no letters needed
    for x, y, r in [(668, 452, 20), (716, 398, 28), (776, 332, 38)]:
        d.ellipse(box(x - r, y - r, x + r, y + r), outline=BUBBLE, width=sc(8))
        d.ellipse(box(x - r // 2, y - r // 2, x - r // 2 + 12, y - r // 2 + 12),
                  fill=BUBBLE)


def main():
    img = Image.new("RGB", (W, H), TEAL_TOP)
    d = ImageDraw.Draw(img)
    background(d, img)
    draw_props(d)
    clock = draw_clock()
    img.paste(clock, (sc(-6), sc(96)), clock)
    d = ImageDraw.Draw(img)
    draw_cat(d, img)
    d = ImageDraw.Draw(img)
    draw_paw_on_bell(d)
    draw_noise(d)
    out = img.resize((1024, 1024), Image.LANCZOS)
    path = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        out.save(path, optimize=True)
    except OSError:
        out.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
