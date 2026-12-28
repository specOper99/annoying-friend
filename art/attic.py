"""The secret hideout under the roof, x 0 to 6. The roof is cut away above it."""
import math
from kit import *
import common as C

RIDGE, RIDGE_Z = 2.28, -0.8  # height above the attic floor
KNEE = 0.86  # height of the low wall at the back
END = 6.1


def _plan():
    """The master plan, in chalk on blue paper."""
    im, d = canvas(420, 300, "#2f4f6f")
    ink = "#dfe8ea"
    d.rectangle((60, 110, 340, 250), outline=ink, width=4)
    d.line((40, 112, 200, 40, 360, 112), fill=ink, width=4)
    d.line((60, 180, 340, 180), fill=ink, width=3)
    for x in (150, 250):
        d.line((x, 110, x, 250), fill=ink, width=3)
    d.line((265, 250, 320, 180), fill=ink, width=3)
    red = "#e8694f"
    d.line((95, 230, 95, 150, 200, 150, 200, 215), fill=red, width=5)
    d.polygon([(188, 208), (212, 208), (200, 232)], fill=red)
    for x, y in ((290, 145), (110, 145)):
        d.line((x - 10, y - 10, x + 10, y + 10), fill=red, width=5)
        d.line((x - 10, y + 10, x + 10, y - 10), fill=red, width=5)
    d.text((70, 262), "OPERATION: GO HOME", fill=ink, font_size=24)
    return im


def _banner():
    im, d = canvas(560, 200, "#e6dcc2")
    d.text((38, 0), "BAZ-FREE", fill="#8a1f12", font_size=98)
    d.text((190, 98), "ZONE", fill="#8a1f12", font_size=72)
    return im


def _crate(at, w, h, d, turn=0.0):
    pine = wood("#b98a55", "#7a5228")
    x, y, z = at
    box((w - 0.03, h - 0.02, d - 0.03), (x, y + h / 2, z), paint("#3a281a"), 0, (0, turn, 0))
    n = max(2, round(h / 0.13))
    for i in range(n):
        box((w, h / n - 0.018, d), (x, y + h / n * (i + 0.5), z), pine, 0.006, (0, turn, 0))


def build():
    y0 = 2 * C.H
    begin("attic", at=(0, y0, 0))
    boards = wood("#93653c", "#553419")
    lining = wood("#a77849", "#66421f")
    beam = wood("#6e4526", "#3b220f")
    brass = metal("#c0923f")

    # Floorboards, with the ladder hole left open
    rows, d = 14, (C.FRONT - C.BACK) / 14
    r = random.Random(77)
    for j in range(rows):
        z = C.BACK + d * (j + 0.5)
        for a, b in ([(0, END)] if z > C.LANE else C.back_spans(2, 0, END)):
            x = a - r.random()
            while x < b:
                e = x + 1.5 + r.random()
                lo, hi = max(a, x), min(b, e)
                if hi - lo > 0.05:
                    box((hi - lo - 0.006, 0.05, d - 0.008), ((lo + hi) / 2, -0.025, z), boards, 0)
                x = e
    for a, b in C.back_spans(2, 0, END):
        box((b - a, 0.04, C.LANE - C.BACK), ((a + b) / 2, -0.07, (C.LANE + C.BACK) / 2), paint("#2a1c12"), 0)
    box((END, 0.04, C.FRONT - C.LANE), (END / 2, -0.07, (C.FRONT + C.LANE) / 2), paint("#2a1c12"), 0)
    box((END + 0.1, C.SLAB + 0.04, 0.05), (END / 2 + 0.05, -C.SLAB / 2, C.FRONT + 0.02), wood("#5b3a22", "#352012"), 0.008)

    # Low back wall and the underside of the roof, boarded lengthways
    for i in range(6):
        h = KNEE / 6
        box((END, h - 0.008, 0.05), (END / 2, h * (i + 0.5), C.BACK - 0.02), lining, 0.004)
    rise, run = RIDGE - KNEE, RIDGE_Z - C.BACK
    length, lean = math.hypot(rise, run), math.atan2(run, rise)
    n = 13
    for i in range(n):
        k = (i + 0.5) / n
        box((END, length / n - 0.008, 0.04), (END / 2, KNEE + rise * k, C.BACK + run * k), lining, 0.004, (lean, 0, 0))
    for x in (1.45, 2.95, 4.45, 5.95):
        box((0.09, length, 0.13), (x, KNEE + rise / 2 - 0.05, C.BACK + run / 2 + 0.06), beam, 0.012, (lean, 0, 0))
        box((0.09, KNEE, 0.09), (x, KNEE / 2, C.BACK + 0.06), beam, 0.012)
    box((END + 0.3, 0.17, 0.12), (END / 2, RIDGE - 0.05, RIDGE_Z + 0.02), beam, 0.015)

    # Inner wall towards the rest of the loft
    side = [(C.FRONT, 0), (C.FRONT, 0.22), (RIDGE_Z, RIDGE), (C.BACK, KNEE), (C.BACK, 0)]
    pts = [(x, y, z) for x in (END, END + 0.1) for z, y in side]
    k = len(side)
    mesh(pts, [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], wood("#9a6c40", "#5c3a1c", "y"))

    # Skylight in the slope
    k = 0.52
    at = (3.72, KNEE + rise * k, C.BACK + run * k + 0.09)
    dusk, dr = canvas(200, 160, "#5a6c93")
    for i in range(160):
        dr.line((0, i, 200, i), fill=tuple(int(a + (b - a) * i / 160) for a, b in zip((58, 80, 122), (190, 150, 140))))
    dr.ellipse((132, 26, 162, 56), fill="#f6ecd0")
    for x, y in ((30, 30), (70, 54), (100, 22), (48, 84)):
        dr.ellipse((x, y, x + 4, y + 4), fill="#f6ecd0")
    panel(0.78, 0.6, at, flat("attic_sky", dusk, 0.2, 0.9), (lean, 0, 0))
    up = lambda h: (at[1] + math.cos(lean) * h, at[2] + math.sin(lean) * h)
    for h in (-0.32, 0.32):
        y, z = up(h)
        box((0.9, 0.06, 0.06), (at[0], y, z + 0.01), beam, 0.01, (lean, 0, 0))
    for dx in (-0.42, 0, 0.42):
        box((0.06 if dx else 0.03, 0.62, 0.06), (at[0] + dx, at[1], at[2] + 0.01), beam, 0.008, (lean, 0, 0))

    # Bedsheet banner, plan and photos on the slope
    k = 0.6
    panel(1.25, 0.46, (2.2, KNEE + rise * k, C.BACK + run * k + 0.06), flat("banner", _banner(), 0.9), (lean, 0, 0.03))
    k = 0.42
    panel(0.86, 0.62, (5.2, KNEE + rise * k, C.BACK + run * k + 0.06), flat("plan", _plan(), 0.9), (lean, 0, -0.04))

    # Fairy lights sagging along the ridge
    cord = paint("#2f3a2a", 0.6)
    pts = []
    for i in range(61):
        t = i / 60
        pts.append((0.15 + 5.85 * t, RIDGE - 0.2 - 0.17 * abs(math.sin(t * math.pi * 4)), RIDGE_Z + 0.16))
    pipe(pts, 0.007, cord, 6)
    for i in range(2, 60, 4):
        x, y, z = pts[i]
        pillow((0.055, 0.075, 0.055), (x, y - 0.045, z), glow(["#ffb648", "#ff7a48", "#ffd27a"][i // 4 % 3], 1.3), square=1, n=9)
    for x in (1.0, 3.0, 5.0):
        lamp((x, RIDGE - 0.45, RIDGE_Z + 0.45), 48, "#ffc27e", 0.25)

    # Old rug, beanbag and blanket
    rug = flat("attic_rug", rug_image(560, 200, "#35506a", "#7b3326", "#d2a04a", "#e3d3ad"), 0.95)
    panel(3.1, 1.0, (3.6, 0.008, -0.1), rug, (-math.pi / 2, 0, 0.03))
    pillow((0.98, 0.62, 0.86), (5.25, 0.27, -1.55), cloth("#4f6f86", "#38546a", 120), square=0.8, n=24, lump=0.16)
    pillow((0.66, 0.3, 0.42), (5.2, 0.6, -1.78), cloth("#587a92", "#3f5d74", 120), (0.5, 0, 0), 0.8, 18, 0.2)
    pillow((0.44, 0.13, 0.34), (5.46, 0.6, -1.5), printed("attic_plaid", plaid("#c9973f", "#a4702a", "#efe0b8"), (0.2, 0.2), 0.95), (0.35, 0.3, 0.2), 0.4, 14, 0.1)
    # Crate table: lantern, mug, biscuits
    _crate((4.42, 0, -1.95), 0.5, 0.42, 0.42, 0.08)
    lathe([(0.075, 0), (0.08, 0.03), (0.05, 0.05)], (4.34, 0.42, -1.95), gloss("#7e2a20", 0.3), 18)
    lathe([(0.05, 0.05), (0.066, 0.12), (0.045, 0.2)], (4.34, 0.42, -1.95), glow("#ffcb78", 4.0), 18)
    lathe([(0.055, 0.2), (0.05, 0.24), (0.02, 0.27)], (4.34, 0.42, -1.95), gloss("#7e2a20", 0.3), 18)
    lamp((4.34, 0.66, -1.72), 22, "#ffb765", 0.08)
    lathe([(0.036, 0), (0.04, 0.09), (0.034, 0.09)], (4.55, 0.42, -1.86), gloss("#3f6f78"), 16)
    # Boxes and forgotten things in the corner by the ladder
    card = paint("#b48a5a", 0.9, 0.3)
    box((0.5, 0.38, 0.42), (1.5 - 0.22, 0.19, -2.2), card, 0.008, (0, 0.1, 0))
    box((0.4, 0.28, 0.36), (1.26, 0.52, -2.22), paint("#a27a4c", 0.9, 0.3), 0.008, (0, -0.2, 0))
    box((0.07, 0.005, 0.37), (1.26, 0.662, -2.22), paint("#d8c69a"), 0, (0, -0.2, 0))
    for i, c in enumerate(("#7e2a20", "#2f5f6a", "#b98a35")):
        box((0.3, 0.05, 0.21), (3.35 + 0.01 * i, 0.027 + i * 0.052, -2.2), paint(c, 0.6, 0.3), 0.006, (0, 0.15 * i, 0))

    begin("attic", "trunk", (1.95, y0, -1.9))
    hide_ = paint("#7a4a2a", 0.55, 0.45)
    box((0.86, 0.36, 0.5), (0, 0.2, 0), hide_, 0.02)
    lid = [(0.25 * math.cos(a), 0.17 * math.sin(a)) for a in [math.pi * i / 14 for i in range(15)]]
    k = len(lid)
    pts = [(x, 0.39 + y, z) for x in (-0.43, 0.43) for z, y in lid]
    mesh(pts, [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [(k - 1, 0, k, 2 * k - 1)], hide_)
    for x in (-0.3, 0.3):
        box((0.06, 0.38, 0.52), (x, 0.2, 0), brass, 0.006)
        pipe([(x, 0.39 + y * 1.03, z * 1.03) for z, y in lid], 0.016, brass, 8)
    box((0.12, 0.13, 0.03), (0, 0.38, 0.26), brass, 0.008)
    for sx in (-0.42, 0.42):
        for y in (0.04, 0.35):
            box((0.05, 0.06, 0.53), (sx, y, 0), brass, 0.01)

    begin("attic", "pipe", (2.98, y0, -1.55))
    lead = metal("#8a8f8c", 0.42)
    pipe([(0, -0.05, -0.12), (0, 0.72, -0.12), (0, 0.9, -0.06), (0, 0.98, 0.05)], 0.038, lead, 16)
    lathe([(0.04, 0), (0.05, 0.04), (0.09, 0.1), (0.15, 0.14), (0.14, 0.145), (0.03, 0.05)], (0, 0.96, 0.03), brass, 26, (0.95, 0, 0))
    for y in (0.0, 0.36, 0.7):
        lathe([(0.055, 0), (0.055, 0.035)], (0, y, -0.12), brass, 18)

    begin("attic", "scope", (4.0, y0, -1.15))
    # A home-made periscope going down through the floorboards
    pipe([(0, -0.05, 0), (0, 1.02, 0)], 0.06, gloss("#46665a", 0.35, 0.4), 20)
    for y in (0.0, 0.5, 0.93):
        lathe([(0.075, 0), (0.075, 0.04)], (0, y, 0), brass, 22)
    box((0.17, 0.17, 0.17), (0, 1.1, 0), gloss("#46665a", 0.35, 0.4), 0.03)
    rod((0, 1.1, 0.08), (0, 1.1, 0.2), 0.045, brass, 20)
    rod((0, 1.1, 0.19), (0, 1.1, 0.215), 0.055, paint("#241c18"), 20)
    for s in (-1, 1):
        rod((s * 0.08, 0.9, 0), (s * 0.27, 0.86, 0), 0.018, brass, 12)
        rod((s * 0.17, 0.882, 0), (s * 0.29, 0.856, 0), 0.026, paint("#6b3a2a", 0.7), 12)
