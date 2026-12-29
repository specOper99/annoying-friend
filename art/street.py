"""The roof terrace of the gym (x 14 to 20, over the juice bar), the outside of
the building, the street, and the city behind."""
import math
from kit import *
import common as C
from cabin import _word
from gym import ASH, CREAM, MUSTARD, RED, TEAL, WALNUT, black, steel, tiled, bottle

FRONT_SIGN = "BRAWN & SONS"


def roof():
    begin("roof")
    y = C.H
    # Deck tiles laid over the bar's ceiling
    r = random.Random(3)
    turf = _turf()
    for a, b in C.back_spans(1, 14.0, 20.0):
        box((b - a, C.SLAB, C.LANE - C.BACK), ((a + b) / 2, y - C.SLAB / 2, (C.LANE + C.BACK) / 2), paint("#8d867a", 0.9, 0.3), 0)
        box((b - a, 0.02, C.LANE - C.BACK), ((a + b) / 2, y - 0.004, (C.LANE + C.BACK) / 2), turf, 0)
    box((6.0, C.SLAB, C.FRONT - C.LANE), (17.0, y - C.SLAB / 2, (C.FRONT + C.LANE) / 2), paint("#8d867a", 0.9, 0.3), 0)
    box((6.0, 0.02, C.FRONT - C.LANE), (17.0, y - 0.004, (C.FRONT + C.LANE) / 2), turf, 0)
    line = paint("#f0ece0", 0.7, 0.3)
    for w, d, x, z in ((5.0, 0.05, 17.4, 1.15), (0.05, 1.6, 14.9, 0.38), (0.05, 1.6, 19.7, 0.38), (0.05, 1.6, 17.3, 0.38)):
        box((w, 0.006, d), (x, y + 0.01, z), line, 0)
    # Low wall at the back with a rail on top, and lights on a wire
    import kit
    brick, stone = kit._mats["outerbrick"], paint("#d8ceb8", 0.6, 0.3)
    box((5.95, 0.52, 0.16), (17.03, y + 0.26, C.BACK), brick, 0)
    box((6.0, 0.08, 0.24), (17.03, y + 0.55, C.BACK), stone, 0.015)
    iron = gloss("#294f4a", 0.35, 0.3)
    for i in range(6):
        rod((15.25 + i * 0.93, y + 0.55, C.BACK), (15.25 + i * 0.93, y + 1.05, C.BACK), 0.018, iron, 8)
    rod((14.05, y + 1.05, C.BACK), (19.95, y + 1.05, C.BACK), 0.028, iron, 10)
    for x in (15.0, 19.9):
        rod((x, y, C.BACK + 0.08), (x, y + 2.45, C.BACK + 0.08), 0.03, iron, 10)
    at = lambda t: (14.1 + 5.8 * t, y + 2.45 - 0.28 * abs(math.sin(t * math.pi * 3)), C.BACK + 0.1)
    pipe([at(i / 60) for i in range(61)], 0.007, paint("#33291c"), 5)
    for i in range(1, 17):
        px, py, pz = at(i / 17)
        pillow((0.07, 0.09, 0.07), (px, py - 0.05, pz), glow(["#fff0c4", "#ffd27a"][i % 2], 1.4), square=1, n=8)
    # A planter and a deckchair nobody is allowed in
    box((0.95, 0.36, 0.3), (16.62, y + 0.18, -2.18), wood(*ASH), 0.015)
    green = leaf("#6f9a4a", "#3f6a34")
    for i in range(26):
        a = r.uniform(0, math.tau)
        pillow((0.17, 0.2, 0.14), (16.24 + r.uniform(0, 0.76), y + 0.4 + r.uniform(0, 0.17), -2.18 + 0.1 * math.sin(a)), green if i % 5 else paint(["#e2708a", "#f0c63c"][i % 2], 0.7), (r.uniform(0, 3), a, 0), 0.8, 8, 0.4)

    begin("roof", "gascart", (15.55, y, -1.95))
    box((0.62, 0.05, 0.4), (0, 0.16, 0), gloss(RED, 0.3, 0.2), 0.012)
    for s in (-1, 1):
        lathe([(0.1, -0.025), (0.11, 0), (0.1, 0.025)], (s * 0.24, 0.1, 0.22), black(), 18, (math.pi / 2, 0, 0))
    pipe([(-0.3, 0.16, -0.1), (-0.42, 0.75, -0.1), (-0.46, 0.86, -0.1)], 0.018, steel(), 8)
    lathe([(0.13, 0.19), (0.14, 0.24), (0.14, 0.86), (0.07, 0.99), (0.04, 1.03)], (0.12, 0, 0), gloss("#e88aa8", 0.25, 0.2), 24)
    lathe([(0.055, 1.03), (0.055, 1.08), (0.02, 1.13)], (0.12, 0, 0), metal("#d2a13f", 0.25), 14)
    panel(0.17, 0.12, (0.12, 0.6, 0.143), flat("gaslabel", _word("UP!", CREAM, "#8a2f52", (170, 120), 74), 0.5))
    for i, (dx, up, c) in enumerate(((-0.2, 1.86, RED), (0.08, 2.08, MUSTARD), (0.32, 1.84, "#3f9aa0"), (-0.02, 1.7, "#e2708a"))):
        pillow((0.29, 0.35, 0.27), (dx, up, -0.02 * i), gloss(c, 0.12, 0.03), square=1, n=16)
        lathe([(0.022, 0), (0.006, 0.03)], (dx, up - 0.2, -0.02 * i), gloss(c, 0.2), 8)
        pipe([(dx, up - 0.18, -0.02 * i), (dx * 0.5 + 0.05, 1.45, 0), (0.12, 1.12, 0)], 0.004, cloth(CREAM), 4)

    begin("roof", "gymball", (16.8, y, -1.3))
    pillow((0.78, 0.76, 0.78), (0, 0.38, 0), gloss("#8a5296", 0.3, 0.12), square=1, n=28)
    for h in (-0.16, -0.05, 0.06, 0.17):
        k = 0.385 * math.sqrt(1 - (h / 0.38) ** 2)
        pipe([(k * math.cos(a), 0.38 + h, k * math.sin(a)) for a in [math.tau * i / 40 for i in range(41)]], 0.008, gloss("#a873b4", 0.3), 5)

    begin("roof", "tank", (17.85, y, -2.0))
    # A water tank on stubby legs, just wide enough to stand behind
    for a in (0.6, 2.5, 3.8, 5.6):
        box((0.08, 0.3, 0.08), (0.34 * math.cos(a), 0.15, 0.3 * math.sin(a)), wood(*WALNUT, "y"), 0.01)
    stave = wood("#a8744a", "#6f4527", "y")
    for i in range(22):
        a = i * math.tau / 22
        box((0.133, 1.35, 0.04), (0.45 * math.sin(a), 0.97, 0.45 * math.cos(a)), stave, 0.008, (0, a, 0))
    for h in (0.45, 0.95, 1.5):
        pipe([(0.476 * math.cos(a), h, 0.476 * math.sin(a)) for a in [math.tau * i / 36 for i in range(37)]], 0.014, steel(), 7)
    lathe([(0.52, 1.64), (0.52, 1.68), (0.0, 2.02)], (0, 0, 0), metal("#8f9a97", 0.45), 28)
    pipe([(0.3, 0.42, 0.3), (0.3, 0.25, 0.44), (0.3, 0.12, 0.44)], 0.025, metal("#b8703a", 0.35), 8)

    begin("roof", "netcrate", (18.65, y, -1.8))
    pine = wood("#c49a66", "#8a6236")
    for i in range(3):
        for z in (-0.24, 0.24):
            box((0.72, 0.13, 0.025), (0, 0.09 + i * 0.16, z), pine, 0.006)
        for x in (-0.36, 0.36):
            box((0.025, 0.13, 0.48), (x, 0.09 + i * 0.16, 0), pine, 0.006)
    box((0.7, 0.03, 0.46), (0, 0.03, 0), pine, 0)
    netting = cloth("#e8e0cc", None, 60)
    for i in range(9):
        pipe([(-0.3 + 0.075 * i, 0.4, -0.18), (-0.25 + 0.07 * i, 0.58 + 0.03 * math.sin(i), 0), (-0.3 + 0.075 * i, 0.44, 0.2), (-0.32 + 0.08 * i, 0.26, 0.268)], 0.011, netting, 5)
    for j in range(3):
        pipe([(-0.33, 0.52 - j * 0.09, 0.05 + j * 0.1), (0, 0.6 - j * 0.09, 0.06 + j * 0.1), (0.33, 0.5 - j * 0.09, 0.05 + j * 0.1)], 0.011, netting, 5)
    for x, z in ((0.2, 0.1), (0.28, -0.02), (0.13, -0.08)):
        pillow((0.1,) * 3, (x, 0.6, z), gloss("#33506b", 0.5), square=1, n=10)

    begin("roof", "recordbell", (19.3, y, -2.0))
    rod((0, 0, 0), (0, 1.55, 0), 0.026, iron, 10)
    lathe([(0.17, 0), (0.17, 0.03), (0.04, 0.05)], (0, 0, 0), iron, 18)
    pipe([(0, 1.5, 0), (0.1, 1.58, 0.03), (0.2, 1.5, 0.05)], 0.014, iron, 8)
    lathe([(0.13, 0), (0.124, 0.025), (0.085, 0.1), (0.065, 0.18), (0.0, 0.21)], (0.2, 1.28, 0.05), metal("#d2a13f", 0.2), 24)
    rod((0.2, 1.3, 0.05), (0.22, 1.02, 0.08), 0.006, cloth(CREAM), 5)
    panel(0.44, 0.3, (0.0, 0.9, 0.04), flat("recordsign", _word("NEW RECORD!", RED, CREAM, (330, 220), 46), 0.6), (0, 0, 0.04))


def _turf():
    im, d = canvas(384, 384, "#6f9560")
    r = random.Random(1)
    for _ in range(9000):
        x, y = r.randint(0, 383), r.randint(0, 383)
        d.line((x, y, x + r.randint(-3, 3), y - r.randint(2, 6)), fill=r.choice(["#7ea56c", "#638856", "#88ad74", "#5b7f50"]), width=1)
    return printed("turf", im, (1.3, 1.3), 0.95, 0.2)


def _brick():
    im, d = canvas(512, 512, "#a59684")
    r = random.Random(21)
    for j in range(16):
        for i in range(8):
            x, y, k = i * 64 + (32 if j % 2 else 0), j * 32, r.randint(-15, 15)
            wrap_draw(im, lambda a, b: d.rounded_rectangle((a + 2, b + 2, a + 60, b + 28), 3, fill=(158 + k, 84 + k // 2, 62 + k // 3)), x, y)
    return im.filter(ImageFilter.GaussianBlur(0.6))


def _materials():
    printed_brick = printed("outerbrick", _brick(), (0.95, 0.95), 0.85, 0.3, 0.5)
    import kit
    kit._mats["outerbrick"] = printed_brick


def street():
    begin("street")
    import kit
    brick, stone, iron = kit._mats["outerbrick"], paint("#d8ceb8", 0.6, 0.3), gloss("#294f4a", 0.35, 0.3)
    mid, depth = (C.FRONT + C.BACK) / 2, C.FRONT - C.BACK
    high = C.H - C.SLAB
    trim = paint("#e2d3b4", 0.45, 0.25)
    # --- Left end wall, tiled inside
    box((0.3, 2 * C.H + 0.1, depth + 0.1), (-0.17, C.H - 0.05, mid - 0.05), brick, 0)
    for level, wall, low, h in ((0, paint("#d8dccb", 0.7, 0.25), tiled("teal", "#3f8083", 0.62, 4, "#c6cbbd"), 1.35),
                                (1, tiled("spa", "#a9cfc8", 0.5, 8, "#dfe8e0", "#bfdcd4", 0.2), tiled("spalow", "#4f9a98", 0.5, 8, "#d5e2da", "#3f8583", 0.2), 0.95)):
        yy = level * C.H
        box((0.02, high, depth), (0.004, yy + high / 2, mid), wall, 0)
        box((0.03, h, depth), (0.015, yy + h / 2, mid), low, 0)
        box((0.06, 0.05, depth), (0.03, yy + h + 0.02, mid), trim, 0.01)
        box((0.08, 0.07, depth), (0.04, yy + high - 0.045, mid), trim, 0.02)
    # --- Studio's end wall towards the terrace, with a doorway
    pink = paint("#e6b7a0", 0.75, 0.18)
    y = C.H
    for x, m in ((13.965, pink), (14.05, brick)):
        box((0.09, high, C.LANE - C.BACK), (x, y + high / 2, (C.LANE + C.BACK) / 2), m, 0)
        box((0.09, high - 2.25, C.FRONT - C.LANE), (x, y + (high + 2.25) / 2, mid + (C.LANE - C.BACK) / 2), m, 0)
    box((0.24, 2.25, 0.09), (14.0, y + 1.125, C.LANE + 0.03), trim, 0.015)
    box((0.24, 0.1, C.FRONT - C.LANE + 0.03), (14.0, y + 2.27, (C.FRONT + C.LANE) / 2 + 0.015), trim, 0.015)
    # --- Shop front at the right end: yellow inside, a wide doorway on the lane
    yellow, white = paint("#e2b04a", 0.6, 0.18), tiled("bar", "#f0ece0", 0.5, 4, "#b9b3a2")
    for x, m, low in ((19.985, yellow, white), (20.12, brick, None)):
        w = 0.03 if low else 0.24
        box((w, high, C.LANE - C.BACK - 0.05), (x, high / 2, (C.LANE - 0.05 + C.BACK) / 2), m, 0)
        box((w, high - 2.3, C.FRONT - C.LANE + 0.05), (x, (high + 2.3) / 2, (C.FRONT + C.LANE) / 2), m, 0)
    box((0.03, 1.1, C.LANE - C.BACK - 0.05), (19.965, 0.55, (C.LANE - 0.05 + C.BACK) / 2), white, 0)
    box((0.06, 0.05, C.LANE - C.BACK - 0.05), (19.95, 1.12, (C.LANE - 0.05 + C.BACK) / 2), trim, 0.01)
    box((0.34, 2.3, 0.1), (20.1, 1.15, C.LANE - 0.02), iron, 0.012)
    box((0.34, 0.12, C.FRONT - C.LANE + 0.1), (20.1, 2.32, (C.FRONT + C.LANE) / 2), iron, 0.012)
    # Door folded back against the wall outside, and a striped awning
    box((0.06, 2.2, 0.95), (20.3, 1.1, -1.3), iron, 0.01)
    box((0.07, 1.5, 0.7), (20.305, 1.3, -1.3), gloss("#a9c6cc", 0.05, 0.02), 0)
    for i in range(9):
        c = cloth(RED if i % 2 else CREAM, None, 60)
        z = C.BACK + 0.25 + i * 0.44
        mesh([(20.2, 2.95, z), (20.2, 2.95, z + 0.44), (21.5, 2.5, z + 0.44), (21.5, 2.5, z), (21.5, 2.3, z), (21.5, 2.3, z + 0.44)], [(0, 1, 2, 3), (3, 2, 5, 4)], c, closed=False)
    # Coping round the terrace
    box((0.14, 0.52, depth), (20.08, y + 0.26, mid), brick, 0)
    box((0.24, 0.08, depth + 0.1), (20.08, y + 0.55, mid), stone, 0.015)
    box((6.2, 0.22, 0.12), (17.1, y - 0.1, C.FRONT + 0.06), stone, 0.015)
    # --- Flat roof: cornice, parapet, sign, and the things roofs collect
    top = 2 * C.H - 0.02
    box((14.7, 0.22, 0.16), (6.98, top - 0.06, C.FRONT + 0.08), stone, 0.02)
    box((14.6, 0.5, 0.2), (6.98, top + 0.28, C.FRONT), brick, 0)
    box((14.8, 0.09, 0.34), (6.98, top + 0.56, C.FRONT), stone, 0.02)
    for x in (-0.22, 14.12):
        box((0.2, 0.5, depth), (x, top + 0.28, mid), brick, 0)
        box((0.32, 0.09, depth + 0.2), (x, top + 0.56, mid), stone, 0.02)
    box((14.3, 0.08, depth), (6.95, top + 0.02, mid), paint("#77736b", 0.95, 0.4), 0)
    # The sign: big letters on a frame, one of them slipping
    begin("street", "sign")
    for x in (3.0, 5.6, 8.2, 10.8):
        rod((x, top, 0.3), (x, top + 2.0, 0.3), 0.035, iron, 8)
        rod((x, top + 1.7, 0.3), (x, top + 0.1, -0.7), 0.025, iron, 8)
    for h in (0.85, 1.9):
        rod((2.6, top + h, 0.3), (11.2, top + h, 0.3), 0.03, iron, 8)
    from PIL import ImageFont
    n = len(FRONT_SIGN)
    for i, ch in enumerate(FRONT_SIGN):
        if ch == " ":
            continue
        im, d = canvas(256, 300, "#ffe2a6" if ch != "&" else "#6b5a4c")
        d.rectangle((8, 8, 247, 291), outline="#d8301c" if ch != "&" else "#4a2a22", width=14)
        d.text((128, 152), ch, fill="#d81e10" if ch != "&" else "#5a2018", font=ImageFont.load_default(230), anchor="mm")
        x = 2.95 + i * (7.9 / (n - 1))
        tilt = -0.22 if i == 10 else 0.0
        lit = ch != "&"
        box((0.62, 0.74, 0.09), (x, top + 1.38 - (0.1 if tilt else 0), 0.38), gloss(RED, 0.4, 0.3), 0.02, (0, 0, tilt))
        panel(0.55, 0.66, (x, top + 1.38 - (0.1 if tilt else 0), 0.43), flat("sign%d" % i, im, 0.5, 0.95 if lit else 0.0), (0, 0, tilt))
    # The lit letters colour the roof, the cornice and the wet street
    for x in (3.4, 5.4, 9.2, 10.6):
        lamp((x, top + 1.3, 0.95), 46, "#ff8a5c", 0.3)
    im, d = canvas(620, 110, "#294f4a")
    d.text((310, 56), "GYM * SPA * JUICE", fill="#f0dfb8", font_size=62, anchor="mm")
    box((3.4, 0.42, 0.06), (6.9, top + 0.29, C.FRONT + 0.13), iron, 0.012)
    panel(2.2, 0.36, (6.9, top + 0.29, C.FRONT + 0.165), flat("gymsub", im, 0.5, 0.8))
    begin("street")
    # Air box and a vent
    box((1.2, 0.8, 0.9), (12.7, top + 0.45, -0.8), metal("#a9ada8", 0.5), 0.03)
    lathe([(0.34, 0), (0.34, 0.06), (0.3, 0.06)], (12.7, top + 0.86, -0.8), black(), 24)
    pipe([(1.1, top, -0.6), (1.1, top + 0.8, -0.6), (1.3, top + 0.95, -0.6), (1.55, top + 0.95, -0.6)], 0.13, metal("#a9ada8", 0.45), 14)

    # --- Pavement, kerb and road
    begin("street", "ground")
    im, d = canvas(400, 400, "#8f8a80")
    r = random.Random(5)
    for i in range(4):
        for j in range(4):
            k = r.randint(-9, 9)
            d.rectangle((i * 100 + 2, j * 100 + 2, i * 100 + 97, j * 100 + 97), fill=(150 + k, 148 + k, 146 + k))
    paving = printed("paving", im, (2.4, 2.4), 0.24, 0.4, 0.12)
    box((60, 0.2, 5.0), (8, -0.16 - 0.1, 1.2), paving, 0)
    box((60, 0.2, 0.22), (8, -0.27 - 0.02, 3.8), stone, 0.03)
    n = Nodes("asphalt")
    fine = n.noise(60, 4, shift=False)
    c = n.mix(n.ramp(n.noise(0.5, 4, shift=False), [(0.3, lin("#2b2e35")), (0.7, lin("#3c4048"))]), n.ramp(fine, [(0.3, (0.7, 0.7, 0.7, 1)), (0.7, (1, 1, 1, 1))]), 1.0, "MULTIPLY")
    n.bump(n.noise(3.0, 5, shift=False), 0.35, 0.012)
    road = n.done(c, 0.13)
    sheet(lambda u, v: (-22 + 60 * u, -0.4, 14 - 10.2 * v), 50, 12, road)
    for i in range(12):
        box((1.9, 0.004, 0.13), (-16 + i * 4.2, -0.396, 6.4), paint("#e9e2d0", 0.8, 0.5), 0)
    box((30, 0.1, 4.0), (28, -0.22, -3.3), paving, 0)
    box((26, 0.1, 4.0), (-13.2, -0.22, -3.3), paving, 0)
    # --- Street furniture
    begin("street")
    for x in (-3.4, 24.6):
        lathe([(0.12, 0), (0.12, 0.1), (0.06, 0.3), (0.045, 3.4)], (x, -0.16, -0.9), iron, 14)
        pipe([(x, 3.2, -0.9), (x, 3.6, -0.9), (x + 0.25, 3.75, -0.9), (x + 0.5, 3.6, -0.9)], 0.03, iron, 8)
        lathe([(0.03, 0.2), (0.16, 0.08), (0.17, 0.0)], (x + 0.5, 3.38, -0.9), iron, 18)
        pillow((0.18,) * 3, (x + 0.5, 3.36, -0.9), glow("#ffdf9e", 5.0), square=1, n=10)
        lamp((x + 0.5, 3.1, -0.5), 260, "#ffb866", 0.14)
    # Light falling out of the shop onto the pavement
    lamp((21.2, 2.2, 0.8), 120, "#ffc070", 0.2)
    # A bicycle against the wall
    for x in (-1.95, -0.85):
        pipe([(x + 0.33 * math.cos(a), 0.2 + 0.33 * math.sin(a), 0.4) for a in [math.tau * i / 28 for i in range(29)]], 0.02, black(), 7)
        for i in range(8):
            a = i * math.tau / 8
            rod((x, 0.2, 0.4), (x + 0.32 * math.cos(a), 0.2 + 0.32 * math.sin(a), 0.4), 0.004, steel(), 4)
    frame = gloss(TEAL, 0.25, 0.2)
    for a, b in (((-1.95, 0.2), (-1.6, 0.72)), ((-1.6, 0.72), (-1.42, 0.2)), ((-1.42, 0.2), (-1.95, 0.2)), ((-1.6, 0.72), (-1.0, 0.76)), ((-1.42, 0.2), (-1.0, 0.76)), ((-1.04, 0.9), (-0.85, 0.2)), ((-1.6, 0.72), (-1.64, 0.86))):
        rod((a[0], a[1], 0.4), (b[0], b[1], 0.4), 0.02, frame, 8)
    pillow((0.26, 0.07, 0.13), (-1.65, 0.89, 0.4), paint("#5a3a24", 0.6), square=0.6, n=10)
    pipe([(-1.14, 0.96, 0.6), (-1.04, 0.92, 0.4), (-1.14, 0.96, 0.2)], 0.014, steel(), 7)
    # Trees in iron rings, a hydrant, a bin
    for x, z, s in ((-5.6, -1.3, 1.0), (22.7, -2.0, 0.85), (27.4, -1.5, 1.05)):
        lathe([(0.5, 0), (0.5, 0.05), (0.42, 0.05)], (x, -0.17, z), iron, 20)
    red = gloss("#c23a26", 0.35, 0.3)
    lathe([(0.15, 0), (0.15, 0.05), (0.11, 0.07), (0.11, 0.42), (0.13, 0.44), (0.11, 0.55), (0.03, 0.62)], (21.9, -0.16, 2.5), red, 18)
    rod((21.72, 0.2, 2.5), (22.08, 0.2, 2.5), 0.045, red, 12)
    lathe([(0.2, 0), (0.22, 0.6), (0.24, 0.62), (0.2, 0.62)], (-3.0, -0.16, 1.2), iron, 20)
    # Sandwich board by the door
    for s in (-1, 1):
        im, d = canvas(260, 360, "#27322e")
        for i, (t, c) in enumerate((("FREE", "#f0c63c"), ("TRIAL!", "#f0c63c"), ("(not you,", "#ece8dc"), ("Baz)", "#ece8dc"))):
            d.text((130, 62 + i * 78), t, fill=c, font_size=58, anchor="mm")
        box((0.56, 0.78, 0.03), (21.35, 0.24, 1.95 + s * 0.13), wood(*WALNUT), 0.01, (-s * 0.22, 0, 0))
        if s > 0:
            panel(0.48, 0.68, (21.35, 0.243, 1.95 + 0.147), flat("board", im, 0.8), (-0.22, 0, 0))


# --- The city (see vista.py) ------------------------------------------------

BRICKS = ("#8a5648", "#9c6a54", "#7a4c50", "#a87a62", "#6e4a58", "#8c6a6c", "#b08a74")
EYE = (10, 4.2, 19.5)


def _evening(k=1.0, across=-0.2, cool=1.0):
    """The sun rakes across the fronts; the sky lights them softly."""
    import vista
    vista.sun((-1.0, -0.3, across), 10.0 * k, "#ff9a5c", 0.03)
    vista.sun((0.4, -0.6, -1.0), 1.5 * cool, "#9088ec", 0.7)


def _far_city(px, samples):
    """What the backdrop shows on the horizon, in its own measure."""
    import kit
    import vista
    kit.reset()
    kit.begin("vista")
    r = random.Random(3)
    for z, low, tall, gap in ((-64, 9, 36, 37.0), (-48, 4.5, 17, 31.5)):
        reach = 52 * (20 - z) / 36.0
        x = 10 - reach
        while x < 10 + reach:
            w = r.uniform(3.6, 8.0)
            c = x + w / 2
            mid = math.exp(-((c + 12) / 20) ** 2) + 0.75 * math.exp(-((c - 62) / 15) ** 2) + 0.35 * math.exp(-((c + 58) / 14) ** 2)
            h = low + (tall - low) * (0.16 * r.random() + 0.84 * min(1, mid) * r.uniform(0.35, 1.0))
            if abs(c - gap) < 8.5:  # a gap for the sun to go down in
                h = min(h, low * r.uniform(0.55, 0.8))
            vista.block(c, z, w, h + 14, 6.0, r, r.choice(BRICKS), -14.0, 1.2, floor_h=1.5, bay=1.15, lit=0.24, px=12, style=2 if h > 24 else r.randint(0, 1))
            x += w + r.uniform(-0.3, 1.0)
    _evening(1.2, 0.25, 1.0)
    return vista.shoot(-32, 52, -6.15, 25.35, px, samples, ("#a07ab8", 0.7), (10, 4.2, 36), -16)


def rooftops(scale, samples):
    """The houses across the yard and down the street."""
    import vista
    r = random.Random(29)
    for z, spots in ((-19, ((-29, 9, 12), (-19.4, 8, 15.5), (-10.8, 7, 11.5), (-3, 7.4, 14.6), (5, 6.6, 12), (12, 6, 9.6), (18.5, 5.4, 5.6), (27.2, 6, 7.4), (34.4, 7.4, 11.4), (42.6, 8, 11.2), (51, 7, 15))),
                     (-10.5, ((-21, 7.6, 9.6), (-12.8, 6.4, 12.8), (-5.6, 5.8, 8.2), (27.6, 5.2, 5.6), (34.2, 6.4, 9.4), (41.5, 6.6, 7.6)))):
        for x, w, h in spots:
            vista.block(x, z, w, h, 6.5, r, r.choice(BRICKS), -1.0, 1.5, floor_h=2.5, bay=1.7, lit=0.42, px=36, style=r.randint(0, 1))
    _evening(0.9, 0.12, 1.3)
    a = vista.shoot(-18, 38, -1.0, 15.0, 54 * scale, samples, ("#9a7cc0", 0.75), (EYE[0], EYE[1], EYE[2] + 7), -7)
    return vista.haze(a, "#a8709c", np.linspace(0.1, 0.3, len(a)))


def tree(scale, samples):
    """A plane tree in full leaf, for the pavement."""
    import vista
    tips = vista.limb([(0, -0.2, 0), (0.05, 0.9, 0), (0, 1.8, 0), (0.05, 2.4, 0)], [0.11, 0.085, 0.07, 0.03], 5, 4, 1)
    r = random.Random(6)
    blobs = [(x, y + 0.1, z, 0.32, 0.24, 0.3) for x, y, z in tips if y < 3.3 and abs(x) < 1.1]
    for _ in range(80):
        a, k = r.uniform(0, math.tau), r.random() ** 0.5
        q = r.uniform(0.2, 0.42)
        blobs.append((math.cos(a) * k * 1.05, 2.75 + math.sin(a) * k * 0.95, r.uniform(-0.6, 0.6), q * 1.15, q * 0.8, q))
    vista.place(vista.leaves("plane", blobs, 5200, 0.037, ("#6a8f40", "#93ad4e", "#557a38", "#b8a850"), 8))
    _evening(1.0, 0.1, 1.6)
    return vista.shoot(-1.75, 1.75, -0.2, 4.6, 130 * scale, samples, ("#a088c8", 1.8))


VISTAS = {"rooftops": rooftops, "tree": tree}


def backdrop(path):
    """The sun goes down in a gap between the towers."""
    import skies as S
    at = (2610, 868)
    g = np.random.default_rng(17)
    img = S.blend([(0, (48, 44, 110)), (330, (104, 70, 142)), (600, (198, 92, 132)), (800, (246, 130, 104)), (960, (255, 184, 112)), (1536, (255, 196, 130))])
    img, veil = S.clouds(img, g, at, (255, 176, 118), (120, 66, 124), -0.05, (60, 860), 3, 13, 0.9, 9, 60, 6)
    img, veil = S.clouds(img, g, at, (255, 206, 140), (176, 80, 116), -0.45, (420, 940), 4, 24, 0.8, 6, 30, 6)
    img = S.orb(img, at, 66, (255, 244, 208), (255, 214, 140), 270, 0.85, veil * 0.5)
    img = S.rays(img, at, (255, 220, 160), 9, 0.1, 1200, (-3.1, -0.05))
    city = _far_city(4096 / 84.0, 24)
    city = np.asarray(Image.fromarray((np.clip(city, 0, 1) * 255).astype(np.uint8), "RGBA").resize((S.W, S.H), Image.LANCZOS), float)
    X, Y = S.grid()
    # Air, thicker lower down and all aglow round the sun
    k = np.clip(0.3 + (Y - 620) / 1100, 0.26, 0.8)
    near = np.exp(-np.hypot(X - at[0], Y - at[1]) / 520)
    air = np.array((176, 100, 148)) * (1 - near[..., None]) + np.array((255, 200, 138)) * near[..., None]
    k = np.clip(k + near * 0.42, 0, 0.9)[..., None]
    rgb = city[..., :3] * (1 - k) + air * k
    c = city[..., 3:] / 255
    img = img * (1 - c) + rgb * c
    img = S.orb(img, at, 0, (255, 255, 255), (255, 214, 150), 190, 0.34)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for x, y, s in ((1040, 520, 11), (1090, 545, 9), (1010, 562, 9), (2300, 430, 12), (2352, 456, 9), (2260, 470, 8)):
        d.arc((x - 2 * s, y, x, y + s * 1.4), 200, 340, fill="#4a3058", width=3)
        d.arc((x, y, x + 2 * s, y + s * 1.4), 200, 340, fill="#4a3058", width=3)
    S.save(np.asarray(im, float), path)


def build():
    _materials()
    roof()
    street()
